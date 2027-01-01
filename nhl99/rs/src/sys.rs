//! What the console's system did for the game: threads, messages, the screen's beat, discs of data, controllers, saves.
//! Only one of the game's threads runs at a time and hands over at fixed points, so a match always plays out the same.
use crate::{code, sys};
use cpu::*;
use std::sync::{Condvar, Mutex};
use std::collections::VecDeque;

pub const PADS: usize = 4;
#[derive(Clone, Copy, Default, PartialEq, Debug)] pub struct Pad { pub on: bool, pub b: u16, pub x: i8, pub y: i8 }
#[derive(Clone, Copy, PartialEq, Debug)] enum St { Ready, Recv(u32), Send(u32), Stopped, Idle }
struct Th { addr: u32, pri: i32, st: St, seq: u64 }
/// everything the machine holds besides the memory
pub struct Sys {
    pub rom: Vec<u8>, pub m: *mut u8, th: Vec<Th>, cur: usize, seq: u64, due: VecDeque<(u32, u32)>, ev: [(u32, u32); 16],
    vi: (u32, u32, u32), vin: u32, pub fb: u32, pub fbn: u32, pub black: bool, pub mode: u32, pub features: u32, pub yscale: f32,
    pub pad: [Pad; PADS], pub rumble: [bool; PADS], pub paks: [Vec<u8>; PADS], pub sram: Vec<u8>, pub saved: bool,
    task: u32, pub ai_rate: u32, ai: VecDeque<u32>, pub sound: Vec<[i16; 2]>, pub frame: u64, pub log: bool,
    pub gfx: Option<Box<dyn FnMut(&mut Sys, u32)>>, pub snd: Option<Box<dyn FnMut(&mut Sys, u32)>>, pub tasks: [u64; 2], pub broke: u32, pub rate: u32, timers: Vec<Timer>, lag: u32, looks: u32, /** even steps in the match and a picture between every two: sixty a second instead of thirty */ pub brisk: bool, /** the arena of the remix instead of the game's */ pub remix: bool,
}
/// the first words of the menus and of the match
const HALF: [[u32; 4]; 2] = [[0x9082000c, 0x90a3000c, 0x38420004, 0x2c470001], [0x808200b4, 0x00821021, 0xa04500b5, 0x908200c3]];
static mut S: *mut Sys = std::ptr::null_mut();
static TURN: Mutex<usize> = Mutex::new(0);
/// every thread has a bell of its own, so that a hand-over wakes one and not all
static BELL: [Condvar; 64] = [const { Condvar::new() }; 64];
static HANDS: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
pub fn hands() -> u64 { HANDS.load(std::sync::atomic::Ordering::Relaxed) }
#[allow(static_mut_refs)] pub fn sys() -> &'static mut Sys { unsafe { &mut *S } }
pub fn half() -> u8 { unsafe { PART } }
/// hand over to thread n (0 = the world outside) and wait for the turn to come back
fn hand(me: usize, to: usize) {
    if me == to { return }
    let mut t = TURN.lock().unwrap(); *t = to; HANDS.fetch_add(1, std::sync::atomic::Ordering::Relaxed); BELL[to & 63].notify_all();
    while *t != me { t = BELL[me & 63].wait(t).unwrap() }
}
impl Sys {
    fn next(&self) -> usize {
        let mut b = 0; for i in 1..self.th.len() { if self.th[i].st == St::Ready && (b == 0 || (self.th[i].pri, std::cmp::Reverse(self.th[i].seq)) > (self.th[b].pri, std::cmp::Reverse(self.th[b].seq))) { b = i } } b
    }
    fn w(&self, a: u32) -> u32 { unsafe { *(self.m.add((a & 0x7ffffc) as usize) as *const u32) } }
    fn pw(&mut self, a: u32, v: u32) { unsafe { *(self.m.add((a & 0x7ffffc) as usize) as *mut u32) = v } }
    pub fn lw(&self, a: u32) -> u32 { self.w(a) }
    pub fn lh(&self, a: u32) -> i16 { unsafe { *(self.m.add(((a & 0x7ffffe) ^ 2) as usize) as *const i16) } }
    pub fn lb(&self, a: u32) -> u8 { unsafe { *self.m.add(((a & 0x7fffff) ^ 3) as usize) } }
    pub fn sw(&mut self, a: u32, v: u32) { self.pw(a, v) }
    pub fn sh(&mut self, a: u32, v: i16) { unsafe { *(self.m.add(((a & 0x7ffffe) ^ 2) as usize) as *mut i16) = v } }
    pub fn sb(&mut self, a: u32, v: u8) { unsafe { *self.m.add(((a & 0x7fffff) ^ 3) as usize) = v } }
    /// put a message in a queue from outside the threads; false when it is full
    fn post(&mut self, q: u32, v: u32) -> bool {
        if q == 0 { return true }
        let (n, f, max, buf) = (self.w(q + 8), self.w(q + 12), self.w(q + 16), self.w(q + 20)); if n >= max { return false }
        self.pw(buf + (f + n) % max * 4, v); self.pw(q + 8, n + 1); self.wake(St::Recv(q)); true
    }
    /// the highest thread waiting for this becomes ready
    fn wake(&mut self, s: St) {
        let mut b = 0; for i in 1..self.th.len() { if self.th[i].st == s && (b == 0 || (self.th[i].pri, std::cmp::Reverse(self.th[i].seq)) > (self.th[b].pri, std::cmp::Reverse(self.th[b].seq))) { b = i } }
        if b > 0 { self.seq += 1; self.th[b].st = St::Ready; self.th[b].seq = self.seq }
    }
    fn event(&mut self, e: usize) { let (q, v) = self.ev[e]; if q != 0 { self.due.push_back((q, v)) } }
}
/// the running thread gives way when it must (st) or when a higher one is ready
fn resched(c: &mut C, st: St) {
    let s = sys(); let me = c.id; s.seq += 1;
    if st != St::Ready { s.th[me].st = st; s.th[me].seq = s.seq }
    let n = s.next(); if st == St::Ready && s.th[n].pri <= s.th[me].pri { return }
    s.cur = n; hand(me, n)
}
/// start the machine
pub fn boot(rom: Vec<u8>) {
    let m = Box::leak(vec![0u64; RAM / 8 + 8].into_boxed_slice()).as_mut_ptr() as *mut u8;
    let s = Box::new(Sys { rom, m, th: vec![Th { addr: 0, pri: -1, st: St::Stopped, seq: 0 }], cur: 0, seq: 0, due: VecDeque::new(), ev: [(0, 0); 16], vi: (0, 0, 1), vin: 0, fb: 0, fbn: 0, black: true, mode: 0, features: 0, yscale: 1.0,
        pad: [Pad::default(); PADS], rumble: [false; PADS], paks: [vec![], vec![], vec![], vec![]], sram: vec![0; 0x8000], saved: false, task: 0, ai_rate: 22050, ai: VecDeque::new(), sound: vec![], frame: 0, log: std::env::var("SYSLOG").is_ok(), gfx: None, snd: None, tasks: [0; 2], broke: 0, rate: 0, timers: vec![], lag: 0, looks: 0, remix: std::env::var("OLDHALL").is_err(), brisk: std::env::var("THIRTY").is_err() });
    unsafe { S = Box::leak(s); HOOKS = include!("../game/src/gen/hooks.rs"); BROKE = broke }
    let s = sys(); copy(s, 0x1000, 0x400, 0x4dd0); let main = unref(&s.rom[0x5de0..]).expect("the cartridge's main part");
    for (i, v) in main.iter().enumerate() { s.sb(0x8000_53d0 + i as u32, *v) }
    s.pw(0x300, 1); s.pw(0x308, 0xb000_0000); s.pw(0x318, 0x80_0000); s.pw(0x30c, 0);
    spawn(0x8000_0300, 0x8004_1b30, 0, 0x8000_53d0, 255, true);
    let n = s.next(); s.cur = n; hand(0, n);
}
/// the cartridge's packing (RefPack)
pub fn unref(b: &[u8]) -> Option<Vec<u8>> {
    if b.len() < 5 || b[1] != 0xfb { return None } let mut p = if b[0] & 1 != 0 { 8 } else { 5 }; let n = (b[p - 3] as usize) << 16 | (b[p - 2] as usize) << 8 | b[p - 1] as usize; let mut o = Vec::with_capacity(n);
    loop {
        let c = *b.get(p)? as usize; let g = |i: usize| b.get(p + i).copied().unwrap_or(0) as usize;
        let (used, lit, len, back) = if c < 0x80 { (2, c & 3, (c >> 2 & 7) + 3, ((c & 0x60) << 3 | g(1)) + 1) } else if c < 0xc0 { (3, g(1) >> 6, (c & 63) + 4, ((g(1) & 63) << 8 | g(2)) + 1) }
            else if c < 0xe0 { (4, c & 3, ((c & 12) << 6 | g(3)) + 5, ((c & 16) << 12 | g(1) << 8 | g(2)) + 1) } else if c < 0xfc { (1, (c & 31) * 4 + 4, 0, 0) } else { (1, c & 3, 0, 0) };
        p += used; o.extend_from_slice(b.get(p..p + lit)?); p += lit; if back > o.len() { return None } for _ in 0..len { let v = o[o.len() - back]; o.push(v) } if c >= 0xfc { return Some(o) }
    }
}
fn spawn(addr: u32, entry: u32, arg: u32, sp: u32, pri: i32, ready: bool) {
    let s = sys(); let id = s.th.len(); s.seq += 1; s.th.push(Th { addr, pri, st: if ready { St::Ready } else { St::Stopped }, seq: s.seq }); let m = s.m as usize;
    std::thread::Builder::new().stack_size(4 << 20).name(format!("game{id}")).spawn(move || {
        { let mut t = TURN.lock().unwrap(); while *t != id { t = BELL[id & 63].wait(t).unwrap() } }
        let mut c = C::new(m as *mut u8); c.id = id; c.r[4] = arg; c.r[29] = sp - 16; c.fcr = 0x0100_0800; code::at(&mut c, entry); loop { resched(&mut c, St::Stopped) }
    }).unwrap();
}
/// one beat of the screen (60 a second): the game runs until everything waits again
pub fn beat() {
    let s = sys(); s.frame += 1; s.sound.clear(); unsafe { cpu::BEATS = s.frame; cpu::EVEN = s.brisk }
    // the sound that was played since the last beat
    let mut left = s.ai_rate / 60 * 4; while let Some(b) = s.ai.front_mut() { if *b > left { *b -= left; break } left -= *b; s.ai.pop_front(); s.event(6) }
    s.lag = 0; s.looks = 0; let mut all = vec![]; for t in &mut s.timers { t.left -= 781250; while t.left <= 0 { all.push((t.left, t.q, t.v)); if t.every <= 0 { t.q = 0; t.left = i64::MAX; break } t.left += t.every } } s.timers.retain(|t| t.q != 0 || t.every > 0); all.sort_by_key(|e| e.0); for e in all { s.due.push_back((e.1, e.2)) }
    s.fb = s.fbn; s.vin += 1; if s.vin >= s.vi.2 { s.vin = 0; let v = s.vi; s.due.push_back((v.0, v.1)) }
    let mut again = 3;
    for _ in 0..200000 {
        let n = s.next(); if n > 0 { s.cur = n; hand(0, n); continue }
        match s.due.pop_front() { Some((q, v)) => { s.post(q, v); } None => { if again == 0 { return } again -= 1; for t in s.th.iter_mut() { if t.st == St::Idle { t.st = St::Ready } } } }
    }
    eprintln!("a beat that never ends")
}
/// what every thread waits for (for looking into trouble)
pub fn threads() -> String { sys().th.iter().skip(1).map(|t| format!("{:08x} pri {} {:x?}\n", t.addr, t.pri, t.st)).collect() }
pub fn broke(c: &mut C, a: u32, why: u32) {
    let s = sys(); s.broke += 1; if s.broke < 60 { eprintln!("frame {} thread {} part {}: stop {why} at {a:08x} ra {:08x} a0 {:08x}", s.frame, c.id, half(), c.r[31], c.r[4]) }
    c.r[2] = 0
}
/// cartridge to memory
fn copy(s: &mut Sys, from: usize, to: usize, n: usize) { for i in 0..n { let v = s.rom.get(from + i).copied().unwrap_or(0); unsafe { *s.m.add((to + i) & (RAM - 1) ^ 3) = v } } }

// ---- the calls the game makes; arguments in r4..r7 and on the stack, the answer in r2
pub fn nothing(_: &mut C) {}
pub fn dcache(_: &mut C) {} pub fn icache(_: &mut C) {} pub fn dcache_all(_: &mut C) {}
pub fn zero(c: &mut C) { c.r[2] = 0 }
/// the clock of the processor; it moves a little with every look at it
pub fn count(c: &mut C) { let s = sys(); s.lag = (s.lag + 120).min(780000); c.r[2] = (s.frame as u32).wrapping_mul(781250).wrapping_add(s.lag) }
pub fn count2(c: &mut C) { count(c); c.r[2] <<= 1 }
pub fn get_time(c: &mut C) { let t = sys().frame * 781250; c.r[2] = (t >> 32) as u32; c.r[3] = t as u32 }
/// waiting for something another thread does
pub fn spin(c: &mut C) { resched(c, St::Idle) }
/// who looks at the clock again and again is waiting
pub fn watch(c: &mut C) { let s = sys(); s.looks += 1; if s.looks > 400 { s.looks = 0; resched(c, St::Idle) } }
pub fn dp_next(_: &mut C) { eprintln!("drawing commands past the lists") }
/// one of the two halves of the game has been put in its place: which?
pub fn part(c: &mut C) { let w = [0, 4, 8, 12].map(|i| c.lw(0x8009_6400 + i)); let n = HALF.iter().position(|h| *h == w).map_or(0, |i| i as u8 + 1); unsafe { PART = n } if sys().log { eprintln!("part {n}") } }

pub fn set_int_mask(c: &mut C) { c.r[2] = 1 }
pub fn os_init(_: &mut C) {}
pub fn pi_manager(_: &mut C) {} pub fn vi_manager(_: &mut C) {}
struct Timer { t: u32, left: i64, every: i64, q: u32, v: u32 }
pub fn set_timer(c: &mut C) {
    let sp = c.r[29]; let t = c.r[4]; let (first, every) = ((c.r[6] as i64) << 32 | c.r[7] as i64, (c.lw(sp + 16) as i64) << 32 | c.lw(sp + 20) as i64); let (q, v) = (c.lw(sp + 24), c.lw(sp + 28));
    let s = sys(); s.timers.retain(|x| x.t != t); s.timers.push(Timer { t, left: if first == 0 { every } else { first }, every, q, v }); if s.log { eprintln!("timer {t:08x} first {first} every {every} queue {q:08x}") } c.r[2] = 0
}
pub fn stop_timer(c: &mut C) { let t = c.r[4]; let s = sys(); let n = s.timers.len(); s.timers.retain(|x| x.t != t); c.r[2] = if s.timers.len() < n { 0 } else { !0 } }
pub fn destroy_thread(c: &mut C) { let i = thread(c.r[4]); let s = sys(); if s.log { eprintln!("thread {:08x} ends", s.th[i].addr) } s.th[i].addr = 0; s.th[i].st = St::Stopped; if i == c.id { resched(c, St::Stopped) } }
pub fn stop_thread(c: &mut C) { let i = thread(c.r[4]); if i == c.id { resched(c, St::Stopped) } else { sys().th[i].st = St::Stopped } }
pub fn yield_thread(c: &mut C) { let s = sys(); s.seq += 1; s.th[c.id].seq = s.seq; let n = s.next(); if n == c.id { resched(c, St::Idle) } else { s.cur = n; hand(c.id, n) } }
pub fn thread_id(c: &mut C) { c.r[2] = if c.r[4] == 0 { let a = sys().th[c.id].addr; c.lw(a + 0x14) } else { c.lw(c.r[4] + 0x14) } }
pub fn thread_pri(c: &mut C) { c.r[2] = sys().th[thread(c.r[4])].pri as u32 }
pub fn create_thread(c: &mut C) {
    let (t, id, e, a, sp, pri) = (c.r[4], c.r[5], c.r[6], c.r[7], c.lw(c.r[29] + 16), c.lw(c.r[29] + 20) as i32);
    c.sw(t + 4, pri as u32); c.sw(t + 0x14, id); if sys().log { eprintln!("thread {id} at {t:08x} entry {e:08x} pri {pri}") } spawn(t, e, a, sp, pri, false)
}
fn thread(t: u32) -> usize { let s = sys(); if t == 0 { s.cur } else { s.th.iter().rposition(|h| h.addr == t).unwrap_or(0) } }
pub fn start_thread(c: &mut C) { let s = sys(); let i = thread(c.r[4]); if i > 0 && s.th[i].st == St::Stopped { s.seq += 1; s.th[i].st = St::Ready; s.th[i].seq = s.seq } resched(c, St::Ready) }
pub fn set_thread_pri(c: &mut C) { let i = thread(c.r[4]); let p = c.r[5] as i32; if i > 0 { sys().th[i].pri = p } resched(c, St::Ready) }
pub fn recv_mesg(c: &mut C) {
    let (q, m, wait) = (c.r[4], c.r[5], c.r[6]);
    while c.lw(q + 8) == 0 { if wait == 0 { c.r[2] = !0; return } resched(c, St::Recv(q)) }
    let (n, f, max, buf) = (c.lw(q + 8), c.lw(q + 12), c.lw(q + 16), c.lw(q + 20)); if m != 0 { let v = c.lw(buf + f * 4); c.sw(m, v) }
    c.sw(q + 12, (f + 1) % max); c.sw(q + 8, n - 1); sys().wake(St::Send(q)); resched(c, St::Ready); c.r[2] = 0
}
pub fn send_mesg(c: &mut C) {
    let (q, v, wait) = (c.r[4], c.r[5], c.r[6]);
    while c.lw(q + 8) >= c.lw(q + 16) { if wait == 0 { c.r[2] = !0; return } resched(c, St::Send(q)) }
    sys().post(q, v); resched(c, St::Ready); c.r[2] = 0
}
/// like sending, but to the head of the queue
pub fn jam_mesg(c: &mut C) {
    let (q, v, wait) = (c.r[4], c.r[5], c.r[6]);
    while c.lw(q + 8) >= c.lw(q + 16) { if wait == 0 { c.r[2] = !0; return } resched(c, St::Send(q)) }
    let (n, f, max, buf) = (c.lw(q + 8), c.lw(q + 12), c.lw(q + 16), c.lw(q + 20)); let f = (f + max - 1) % max; c.sw(buf + f * 4, v); c.sw(q + 12, f); c.sw(q + 8, n + 1); sys().wake(St::Recv(q)); resched(c, St::Ready); c.r[2] = 0
}
pub fn set_event_mesg(c: &mut C) { sys().ev[c.r[4] as usize & 15] = (c.r[5], c.r[6]) }
pub fn virt_to_phys(c: &mut C) { c.r[2] = c.r[4] & 0x1fff_ffff }
pub fn bcopy(c: &mut C) {
    let (a, b, n) = (c.r[4], c.r[5], c.r[6]); if n as i32 <= 0 || a == b { return }
    if (a | b | n) & 3 == 0 { if a < b { for i in (0..n / 4).rev() { let v = c.lw(a + i * 4); c.sw(b + i * 4, v) } } else { for i in 0..n / 4 { let v = c.lw(a + i * 4); c.sw(b + i * 4, v) } } }
    else if a < b { for i in (0..n).rev() { let v = c.lbu(a + i); c.sb(b + i, v) } } else { for i in 0..n { let v = c.lbu(a + i); c.sb(b + i, v) } }
}
pub fn bzero(c: &mut C) { let (a, n) = (c.r[4], c.r[5]); if (n as i32) < 0 { return } if (a | n) & 3 == 0 { for i in 0..n / 4 { c.sw(a + i * 4, 0) } } else { for i in 0..n { c.sb(a + i, 0) } } }
/// data from the cartridge; done at once, the message follows
pub fn pi_dma(c: &mut C) {
    let (mb, dir, dev, sp) = (c.r[4], c.r[6], c.r[7], c.r[29]); let (to, n, q) = (c.lw(sp + 16), c.lw(sp + 20), c.lw(sp + 24)); let s = sys();
    c.sh(mb, 11); c.sw(mb + 4, q); c.sw(mb + 8, to); c.sw(mb + 12, dev); c.sw(mb + 16, n);
    if s.log && n > 512 { eprintln!("dma {dev:x} -> {to:08x} {n:x}") } if dir == 0 { copy(s, dev as usize & 0xfff_ffff, to as usize & (RAM - 1), n as usize) } s.post(q, mb); resched(c, St::Ready); c.r[2] = 0
}
pub fn pi_read(c: &mut C) { let a = c.r[4] as usize & 0xfff_fffc; let to = c.r[5]; let v = sys().rom.get(a..a + 4).map_or(0, |v| u32::from_be_bytes(v.try_into().unwrap())); c.sw(to, v); c.r[2] = 0 }
// screen
pub fn vi_event(c: &mut C) { let s = sys(); s.vi = (c.r[4], c.r[5], c.r[6].max(1)); if s.log { eprintln!("vi event every {}", s.vi.2) } }
pub fn vi_mode(c: &mut C) { sys().mode = c.r[4] }
pub fn vi_features(c: &mut C) { sys().features = c.r[4] }
pub fn vi_black(c: &mut C) { sys().black = c.r[4] & 255 != 0 }
pub fn vi_swap(c: &mut C) { sys().fbn = c.r[4] }
pub fn vi_cur(c: &mut C) { c.r[2] = sys().fb }
pub fn vi_next(c: &mut C) { c.r[2] = sys().fbn }
// picture and sound tasks
pub fn sp_load(c: &mut C) { sys().task = c.r[4] }
pub fn sp_start(_: &mut C) {
    let s = sys(); let t = s.task; let kind = s.w(t);
    if kind == 1 { s.tasks[0] += 1; if let Some(mut g) = s.gfx.take() { g(s, t); s.gfx = Some(g) } s.event(4); s.event(9) }
    else { s.tasks[1] += 1; if let Some(mut g) = s.snd.take() { g(s, t); s.snd = Some(g) } s.event(4) }
}
pub fn sp_yield(_: &mut C) {}
pub fn sp_yielded(c: &mut C) { c.r[2] = 0 }
pub fn ai_len(c: &mut C) { c.r[2] = sys().ai.front().copied().unwrap_or(0) }
pub fn ai_status(c: &mut C) { c.r[2] = if sys().ai.len() >= 2 { 0x8000_0001 } else { 0 } }
pub fn ai_next(c: &mut C) {
    let s = sys(); if s.ai.len() >= 2 { c.r[2] = !0; return } let (a, n) = (c.r[4], c.r[5]); s.ai.push_back(n); if s.log { eprintln!("{} sound {a:08x} {n} rate {}", s.frame, s.ai_rate) }
    for i in 0..n / 4 { let v = [s.lh(a + i * 4), s.lh(a + i * 4 + 2)]; s.sound.push(v) } c.r[2] = 0
}
pub fn ai_freq(c: &mut C) { let f = c.r[4]; let d = (48681812.0 / f as f64 + 0.5) as u32; let r = 48681812 / d; sys().ai_rate = r; c.r[2] = r }
// controllers
pub fn cont_init(c: &mut C) { let mut b = 0; for i in 0..PADS { if sys().pad[i].on { b |= 1 << i } } let (p, st) = (c.r[5], c.r[6]); c.sb(p, b); status(c, st); c.sb(0x8008_9b38, 4); c.r[2] = 0 }
fn status(c: &mut C, st: u32) { for i in 0..PADS as u32 { let on = sys().pad[i as usize].on; c.sh(st + i * 4, if on { 5 } else { 0 }); c.sb(st + i * 4 + 2, on as u32); c.sb(st + i * 4 + 3, if on { 0 } else { 8 }) } }
pub fn cont_start_query(c: &mut C) { let s = sys(); let (q, v) = s.ev[5]; s.post(q, v); c.r[2] = 0; resched(c, St::Ready); c.r[2] = 0 }
pub fn cont_get_query(c: &mut C) { let st = c.r[4]; status(c, st) }
pub fn cont_start_read(c: &mut C) { cont_start_query(c) }
pub fn cont_get_read(c: &mut C) {
    let p = c.r[4]; let n = c.lbu(0x8008_9b38).min(4);
    for i in 0..n { let d = sys().pad[i as usize]; let a = p + i * 6; c.sb(a + 4, if d.on { 0 } else { 8 }); if d.on { c.sh(a, d.b as u32); c.sb(a + 2, d.x as u8 as u32); c.sb(a + 3, d.y as u8 as u32) } }
}
// memory paks and shaking
pub fn pfs_plug(c: &mut C) { let mut b = 0; for i in 0..PADS { if sys().pad[i].on { b |= 1 << i } } let p = c.r[5]; c.sb(p, b); c.r[2] = 0 }
/// is there a pak in the slot?
pub fn pfs_status(c: &mut C) { c.r[2] = !sys().pad[c.r[5] as usize & 3].on as u32 }
pub fn motor(c: &mut C) { let (p, on) = (c.r[4], c.r[5]); let ch = c.lw(p + 8) as usize & 3; sys().rumble[ch] = on != 0; c.r[2] = 0 }
/// a memory pak holds 32 KB; a fresh one is set up as from the factory
fn pak(i: usize) -> &'static mut Vec<u8> { let p = &mut sys().paks[i]; if p.len() != 0x8000 { *p = fresh() } p }
pub fn fresh() -> Vec<u8> {
    let mut p = vec![0u8; 0x8000]; let mut id = [0u8; 32]; for i in 0..24 { id[i] = (i as u8).wrapping_mul(37).wrapping_add(11) } id[24] = 0; id[25] = 1; id[26] = 1; id[27] = 0;
    let mut s = 0u16; for i in (0..28).step_by(2) { s = s.wrapping_add(u16::from_be_bytes([id[i], id[i + 1]])) } id[28..30].copy_from_slice(&s.to_be_bytes()); id[30..32].copy_from_slice(&0xfff2u16.wrapping_sub(s).to_be_bytes());
    for o in [0x20, 0x60, 0x80, 0xc0] { p[o..o + 32].copy_from_slice(&id) }
    for b in [0x100, 0x200] { for i in 5..128 { p[b + i * 2 + 1] = 3 } let k = p[b + 10..b + 256].iter().fold(0u8, |a, v| a.wrapping_add(*v)); p[b + 1] = k }
    p
}
fn pak_at(c: &C) -> (usize, usize) { (c.r[5] as usize & 3, (c.r[6] as usize & 0xffff) * 32) }
/// the slot of a controller holds a memory pak and a motor at once: what was last written past the memory comes back, as the motor does it
static mut ASK: [u8; PADS] = [0; PADS];
pub fn ram_read(c: &mut C) {
    let ((ch, a), to) = (pak_at(c), c.r[7]); if !sys().pad[ch].on { c.r[2] = 1; return }
    for i in 0..32 { let v = if a < 0x8000 { pak(ch)[a + i] } else if unsafe { ASK[ch] } == 0x80 { 0x80 } else { 0 }; c.sb(to + i as u32, v as u32) } c.r[2] = 0
}
pub fn ram_write(c: &mut C) {
    let ((ch, a), from) = (pak_at(c), c.r[7]); if !sys().pad[ch].on { c.r[2] = 1; return }
    if a < 0x8000 { for i in 0..32 { pak(ch)[a + i] = c.lbu(from + i as u32) as u8 } sys().saved = true } else if a < 0xc000 { let v = c.lbu(from + 31) as u8; unsafe { ASK[ch] = v } } c.r[2] = 0
}

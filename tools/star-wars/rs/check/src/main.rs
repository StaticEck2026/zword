//! The original in the console model beside the Rust game, picture by picture.
//! check SEED SECONDS [stage]   compares; prints the first difference of each start
use nes::Nes;
use sw_game::{Game, Host, Input, Screen, Sound};
use std::{cell::RefCell, collections::BTreeMap, rc::Rc, time::Instant};
const SEQ: std::ops::Range<usize> = 0x9dbe..0x9e0e;
struct Rng(u64);
impl Rng { fn n(&mut self, m: u32) -> u32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 20) as u32 % m } }
struct Run { nes: Nes, r: Rng, f: u32, end: u32, stage: usize, phase: u8, held: u8, more: u32, god: bool, wild: bool, bad: Option<String>, last: Vec<u8>, snds: usize, pics: u64, stages: BTreeMap<u8, u32> }
struct H(Rc<RefCell<Run>>);
const PLAY: [u8; 17] = [128, 128, 129, 129, 64, 65, 130, 2, 1, 1, 32, 16, 18, 34, 0, 144, 96];
impl Run {
    fn differs(&self, s: &Screen, ram: &[u8; 0x800], card: &[u8; 0x2000], snd: &[(u8, u8)]) -> Option<String> {
        let n = &self.nes;
        for i in 0..0x800 { if (i < 0x100 || i > 0x1ff) && ram[i] != n.ram[i] { return Some(format!("ram {:04x}: {:02x} not {:02x}", i, ram[i], n.ram[i])) } }
        for i in 0..0x2000 { if card[i] != n.wram[i] { return Some(format!("card {:04x}: {:02x} not {:02x}", 0x6000 + i, card[i], n.wram[i])) } }
        if s.settings != n.ctrl || s.place != n.v || s.second != n.w { return Some(format!("place {:x} {:x} {} not {:x} {:x} {}", s.settings, s.place, s.second, n.ctrl, n.v, n.w)) }
        for i in 0..0x800 { if s.map[i] != n.nt[i] { return Some(format!("map {:04x}: {:02x} not {:02x}", i, s.map[i], n.nt[i])) } }
        if s.colours != n.pal { return Some("colours".into()) }
        if s.figures != n.oam { return Some("figures".into()) }
        if (s.settings, s.shown, s.scroll, s.fine, s.place, s.second) != (n.ctrl, n.mask, n.t, n.fx, n.v, n.w) || s.tiles != n.bank[..6] { return Some(format!("screen settings {:x?} {:x?}", (s.settings, s.shown, s.scroll, s.fine, s.place, s.second), (n.ctrl, n.mask, n.t, n.fx, n.v, n.w))) }
        let m: Vec<(u8, u8)> = n.snd.iter().map(|x| (x.1, x.2)).collect();
        if m != snd { return Some(format!("sound {:?} not {:?}", &snd[..snd.len().min(12)], &m[..m.len().min(12)])) }
        if let Some(o) = &s.old { if self.f > 0 && o[..] != n.pic[..] { let i = (0..o.len()).find(|&i| o[i] != n.pic[i]).unwrap(); return Some(format!("picture at {},{}", i % 256, i / 256)) } }
        None
    }
}
impl Host for H {
    fn look(&mut self, ram: &mut [u8; 0x800], card: &mut [u8; 0x2000]) {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        // the original up to the same point
        r.nes.snd.clear();
        if r.f > 0 && !r.nes.tick() || !r.nes.ideal() { r.bad = Some(format!("the original stops at {:04x}", r.nes.jam)); }
        r.last = ram[..].to_vec(); r.last.extend_from_slice(&card[..]);
    }
    fn show(&mut self, s: &mut Screen, snd: &mut Sound) -> Input {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        let (ram, card): (&[u8; 0x800], &[u8; 0x2000]) = (r.last[..0x800].try_into().unwrap(), r.last[0x800..].try_into().unwrap());
        if r.bad.is_none() { r.bad = r.differs(s, ram, card, &snd.orders) }
        if r.bad.is_some() { let m = format!("stage {} picture {} pc {:04x}: {}", r.nes.ram[0x300], r.f, r.nes.pc, r.bad.take().unwrap()); r.bad = Some(m); std::panic::panic_any(0u8) }
        snd.orders.clear();
        r.f += 1; r.pics += 1;
        if r.f > r.end { std::panic::panic_any(1u8) }
        *r.stages.entry(r.nes.ram[0x300]).or_insert(0) += 1;
        let p = if r.phase < 3 { if r.f % 40 < 3 && r.f > 60 { 8 } else { 0 } } else {
            if r.more == 0 { r.held = PLAY[r.r.n(17) as usize]; r.more = [4, 8, 16, 24, 40][r.r.n(5) as usize]; if r.r.n(60) == 0 { r.held = [8, 4, 0][r.r.n(3) as usize]; r.more = 2 } }
            r.more -= 1; r.held };
        r.nes.pad[0] = p;
        Input { a: p & 1 != 0, b: p & 2 != 0, select: p & 4 != 0, start: p & 8 != 0, up: p & 16 != 0, down: p & 32 != 0, left: p & 64 != 0, right: p & 128 != 0 }
    }
}
/// changes the memory of both at the same moment
struct Poke(Rc<RefCell<Run>>, H);
impl Host for Poke {
    fn look(&mut self, ram: &mut [u8; 0x800], card: &mut [u8; 0x2000]) {
        self.1.look(ram, card);
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        if r.bad.is_some() { return }
        let mut put = |n: &mut Nes, a: usize, v: u8| { if ram[a] == n.ram[a] { ram[a] = v; n.ram[a] = v; r.last[a] = v } };
        if r.stage > 0 {
            if r.phase == 0 && r.nes.ram[0x31c] == 1 && r.nes.ram[0x1a] > 30 { put(&mut r.nes, 0x494, 0x43); r.phase = 1 }
            else if r.phase == 1 && r.nes.ram[0x300] == 6 { put(&mut r.nes, 0x300, r.stage as u8); r.phase = 3 }
        } else if r.f > 1500 { r.phase = 3 }
        if r.phase == 3 && r.god { for a in 0x729..0x72c { put(&mut r.nes, a, 0x40) } }
    }
    fn show(&mut self, s: &mut Screen, snd: &mut Sound) -> Input { self.1.show(s, snd) }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let seed: u64 = a[1].parse().unwrap();
    let secs: f32 = a[2].parse().unwrap();
    let only: Option<usize> = a.get(3).and_then(|x| x.parse().ok());
    let rom = std::fs::read("sw.nes").unwrap();
    let seq: Vec<usize> = (1..0x4d).filter(|&k| rom[16 + SEQ.start + k] != 0).collect();
    std::panic::set_hook(Box::new(|i| if i.payload().downcast_ref::<u8>().is_none() { eprintln!("{i}") }));
    let t = Instant::now();
    let mut r = Rng(seed * 7919 + 12345); for _ in 0..9 { r.n(5); }
    let (mut n, mut pics, mut bad) = (0, 0, 0);
    let mut stages: BTreeMap<u8, u32> = BTreeMap::new();
    let mut cov = vec![0u8; 0];
    while t.elapsed().as_secs_f32() < secs {
        let stage = only.unwrap_or_else(|| if n % 25 == 24 { 0 } else { seq[(seed as usize * 13 + n) % seq.len()] });
        let mut nes = Nes::new(&rom); nes.ideal = true;
        let run = Rc::new(RefCell::new(Run { nes, r: Rng((seed << 20) + n as u64 * 104729 + 77), f: 0, end: [2500, 4000, 7000][r.n(3) as usize], stage, phase: 0, held: 0, more: 0, god: r.n(3) > 0, wild: false, bad: None, last: vec![], snds: 0, pics: 0, stages: BTreeMap::new() }));
        let h = Poke(run.clone(), H(run.clone()));
        let e = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut g = Box::new(Game::new(Box::new(h)));
            if n % 4 == 0 { g.screen.keep_old() }
            if n % 4 != 3 { sw_game::inside::new_look(&mut g) }
            sw_game::inside::reset(&mut g);
        }));
        let q = run.borrow();
        if e.err().and_then(|x| x.downcast_ref::<u8>().copied()) != Some(1) { bad += 1; if bad < 12 { println!("start {n} at {stage}: {}", q.bad.clone().unwrap_or("Rust stopped".into())) } }
        for (k, v) in &q.stages { *stages.entry(*k).or_insert(0) += v }
        if cov.is_empty() { cov = q.nes.cov.clone() } else { for i in 0..cov.len() { cov[i] |= q.nes.cov[i] } }
        pics += q.pics; n += 1;
    }
    std::fs::write(format!("cov/check{seed}.bin"), &cov).ok();
    println!("seed {seed}: starts {n}, pictures {pics}, different {bad}, stages {:?}", stages.keys().collect::<Vec<_>>());
}

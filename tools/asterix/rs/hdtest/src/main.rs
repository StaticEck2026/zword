//! Plays the first level and gives the pictures: hdtest ROOM X Y PLAYER PICTURES OUT(raw 320x192 grey numbers, - for none) SCRIPT|seed:N [wait N] [key]
/// the tablet's own memory manager, so that this bench finds out when it is too small
#[path = "../../android/src/memory.rs"]
mod memory;
use asterix_game::{inside, Game, Host, Input, Screen, Sound, MOST};
use std::io::Write;
static mut LOOKED: Option<std::time::Instant> = None;
static SLOWEST: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
struct T { hash: u64, via: u8, vias: u8, data: *mut [u8; 0x80000], y: u8, state: u32, wait: u32, script: Vec<(u8, u32)>, at: (usize, u32), left: u32, out: Option<std::io::BufWriter<std::fs::File>>, room: u8, player: u8, x: u16, luck: u32, seed: u32, held: u8, n: u32, sizes: (usize, usize), log: bool, key: bool, god: bool, classic: bool, mem: Vec<u8>, stat: std::collections::BTreeMap<String, u32>, map: Vec<u8> }
unsafe impl Send for T {}
impl Host for T {
    fn look(&mut self, m: &mut [u8; 0x2000]) {
        match self.state {
            0 if m[0x60] == 3 && self.via > 0 => { m[0x90] = 0; m[0x91] = 0; m[0x92] = self.via; m[0x71] = 0; m[0x72] = 0; m[0x87] = self.player; m[0x8e] = 0; m[0x240..0x680].fill(0); m[0x60] = 2; self.via = 0; self.state = 9; self.n = 0; self.table(self.vias) }
            9 => { self.n += 1; if m[0x60] == 3 && self.n > 21 { self.state = 0; self.table(self.room) } }
            0 if m[0x60] == 3 => {
                let sc = self.x.saturating_sub(128);
                m[0x90] = 0; m[0x91] = 0; m[0x92] = self.room; m[0x71] = sc as u8; m[0x72] = (sc >> 8) as u8; m[0x87] = self.player; m[0x8e] = 0;
                m[0x240..0x680].fill(0); m[0x60] = 2; self.state = 1; self.n = 0;
            }
            1 => { self.n += 1; if m[0x60] == 3 && m[0x92] == self.room && self.n > 21 { self.state = 2; self.n = 0; } if self.n > 900 { println!("never got in"); std::process::exit(1) } }
            2 => { self.n += 1; if self.n >= self.wait { self.state = 3; self.n = 0; if self.key { m[0x8c] = 1 } } }
            _ => { if self.god { m[0x9a] = m[0x9a].max(3); if m[0xa3] == 0 { m[0xa3] = 4 } }
                if m[0x90]==0 && m[0x92]<6 && m[0x60]==3 {
                    if self.map.first() != Some(&m[0x92]) { self.map = m[0x92..0x93].to_vec(); self.map.extend_from_slice(&m[0xa00..0xa00+1440]); }
                    for i in 0..1440 { if self.map[i+1] != m[0xa00+i] && self.log { println!("picture {} room {} column {} row {}: {} -> {}", self.n, m[0x92], i/10, i%10, self.map[i+1] & 127, m[0xa00+i] & 127); } self.map[i+1] = m[0xa00+i]; } } }
        }
        if self.state == 3 { for c in m.chunks(8) { self.hash = (self.hash ^ u64::from_le_bytes(c.try_into().unwrap())).wrapping_mul(0x100000001b3).rotate_left(23) } }
        self.mem = m.to_vec();
    }
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        // everything the game does for one picture, drawing it included
let t = std::time::Instant::now();
        if let Some(l) = unsafe { LOOKED } { SLOWEST.fetch_max((t - l).as_micros() as u32, std::sync::atomic::Ordering::Relaxed); }
        unsafe { LOOKED = Some(t) }
        sound.orders.clear();
        let mut p = Box::new([0u8; MOST]);
        if self.state < 3 { self.n0(); let on = self.state == 0 && self.via == self.vias; self.held = if on && { self.seed = self.seed.wrapping_add(1); self.seed % 60 < 4 } { 16 } else { 0 }; return self.input() }
        let size = if self.classic { screen.draw((&mut p[..256 * 192]).try_into().unwrap()); (256, 192) } else { screen.paint(&mut p) };
        let m = &self.mem;
        *self.stat.entry(format!("state {:02x} world {} room {} -> {}x{}", m[0x60], m[0x90], m[0x92], size.0, size.1)).or_default() += 1;
        if size != self.sizes && self.log { println!("picture {}: {}x{} state {:02x} room {} energy {} x {}", self.n, size.0, size.1, m[0x60], m[0x92], m[0x9a], m[0x20d] as u32 + m[0x71] as u32 + 256 * m[0x72] as u32) }
        self.sizes = size;
        if let Some(o) = &mut self.out {
            let mut f = vec![0u8; 320 * 180];
            if size.0 == 320 { f.copy_from_slice(&p[..320 * 180]) } else { for y in 0..180 { f[y * 320 + 32..y * 320 + 288].copy_from_slice(&p[(y + 6) * 256..(y + 7) * 256]) } }
            o.write_all(&f).unwrap();
        }
        self.n += 1; self.left -= 1;
        if self.left == 0 {
            if let Some(o) = &mut self.out { o.flush().unwrap() }
            println!("hash {:016x}", self.hash); println!("  slowest picture {} us", SLOWEST.load(std::sync::atomic::Ordering::Relaxed)); println!("  memory {:.1} MB", memory::used() as f64 / 1048576.0); println!("end: x {} room {} energy {} lives {} state {:02x} score {:?}", m[0x20d] as u32 + m[0x71] as u32 + 256 * m[0x72] as u32, m[0x92], m[0x9a], m[0x9d], m[0x60], &m[0xc0..0xc7]);
            for (k, v) in &self.stat { println!("  {k}: {v}") }
            std::process::exit(0)
        }
        if self.script.is_empty() {
            if self.n % 12 == 0 { const C: [u8; 19] = [8, 4, 24, 20, 16, 32, 32, 36, 40, 2, 1, 18, 48, 0, 33, 34, 8, 40, 17]; self.held = C[(self.dice2() as usize) % 19] }
        } else if self.at.0 < self.script.len() {
            let (b, n) = self.script[self.at.0];
            self.held = if self.at.1 + 3 < n || b == 0 { b } else { b & !32 };
            self.at.1 += 1; if self.at.1 >= n { self.at = (self.at.0 + 1, 0) }
        } else { self.held = 0 }
        self.input()
    }
    fn dice(&mut self) -> u8 { self.luck ^= self.luck << 13; self.luck ^= self.luck >> 17; self.luck ^= self.luck << 5; (self.luck >> 8) as u8 & 0x7f }
}
impl T {
    /// where one arrives in a room
    fn table(&mut self, room: u8) {
        let (x, y) = if room == self.room { (self.x, self.y) } else { (48, 100) };
        let sc = x.saturating_sub(128);
        for r in 0..104 { for (i, b) in [0, sc as u8, (sc >> 8) as u8, [6, 8, 6, 8, 0, 0][room as usize], 0, y, (x - sc) as u8, room].into_iter().enumerate() { unsafe { (*self.data)[0x2c579 + 8 * r + i] = b } } }
    }
    fn n0(&mut self) {}
    fn dice2(&mut self) -> u32 { self.seed ^= self.seed << 13; self.seed ^= self.seed >> 17; self.seed ^= self.seed << 5; self.seed >> 7 }
    fn input(&self) -> Input { let on = |i: u8| self.held >> i & 1 != 0; Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: false, restart: false } }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let v = |i: usize| a[i].parse::<u32>().unwrap();
    let (room, x, y, player, n) = (v(1) as u8, v(2) as u16, v(3) as u8, v(4) as u8, v(5));
    let out = (a[6] != "-").then(|| std::io::BufWriter::new(std::fs::File::create(&a[6]).unwrap()));
    let (script, seed) = if let Some(s) = a[7].strip_prefix("seed:") { (vec![], s.parse::<u32>().unwrap() * 7919 + 1) } else { (a[7].split(',').map(|q| { let (b, n) = q.split_once('x').unwrap(); (b.parse().unwrap(), n.parse().unwrap()) }).collect(), 1) };
    let has = |s: &str| a.iter().position(|q| q == s);
    let data = Box::new(*inside::DATA);
    let data: *mut [u8; 0x80000] = Box::leak(data);
    let via = if room == 2 || room == 5 { 3 } else if room == 0 || room == 4 { 1 } else { 0 };
    let mut t = T { hash: 7, via, vias: via, data, y, state: 0, wait: has("wait").map_or(30, |i| v(i + 1)), script, at: (0, 0), left: n, out, room, player, x, luck: 77, seed, held: 0, n: 0, sizes: (0, 0), log: has("log").is_some(), key: has("key").is_some(), god: has("god").is_some(), classic: has("classic").is_some(), mem: vec![0; 0x2000], stat: Default::default(), map: vec![] };
    if via == 0 { t.table(room) }
    let plain = has("plain").is_some();
    let at = data as usize;
    std::thread::Builder::new().stack_size(64 << 20).spawn(move || {
        let mut g = Game::new(Box::new(t));
        g.data = unsafe { &*(at as *const [u8; 0x80000]) };
        g.fixes = true; g.screen.all_figures = true; if !plain { g.wide = Some(Box::new(inside::Wide::new())) }
        inside::reset(&mut g);
    }).unwrap().join().unwrap();
}

//! Plays a part of the game and gives the pictures: hdtest WHAT PICTURES OUT(raw 320x192 numbers, - for none) SCRIPT|seed:N|- [wait:N] [plain] [god] [deep] [log] [full] [trace:FILE] [orders:FILE]
//! WHAT: LEVEL.ROOM@X@Y a room, boss:LEVEL, scene:N a scene in the castle, start from switching on
/// the tablet's own memory manager, so that this bench finds out when it is too small
#[path = "../../android/src/memory.rs"]
mod memory;
use castle_game::{inside, Game, Host, Input, Screen, Sound, MOST};
use std::io::Write;
static mut LOOKED: Option<std::time::Instant> = None;
static SLOWEST: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
#[derive(Clone, Copy, PartialEq)]
enum What { Start, Room(u8, u8, u16, u8), Boss(u8), Scene(u8) }
/// where the doors to the bosses are: room, camera, what the door says
const DOORS: [(u8, u16, u8); 6] = [(0, 0x400, 0x81), (1, 0x400, 0x87), (1, 0, 0x80), (2, 0x450, 0x81), (2, 0x4a0, 0x80), (0, 0, 0x82)];
struct T { orders: Option<std::io::BufWriter<std::fs::File>>, trace: Option<std::io::BufWriter<std::fs::File>>, cap: Option<(std::io::BufWriter<std::fs::File>, u32)>, what: What, step: u32, n: u32, wait: u32, left: u32, script: Vec<(u8, u32)>, at: (usize, u32), seed: u32, luck: u32, held: u8, out: Option<std::io::BufWriter<std::fs::File>>, plain: bool, god: bool, deep: bool, log: bool, full: bool, hash: u64, data: *mut [u8; 0x40000], mem: Vec<u8>, last: String, stat: std::collections::BTreeMap<String, u32>, pokes: Vec<(u32, usize, u8)> }
unsafe impl Send for T {}
impl T {
    /// everywhere one can start is this room
    fn table(&mut self, l: u8, a: u8, x: u16, y: u8) {
        let d = unsafe { &mut *self.data };
        let w = |d: &[u8; 0x40000], p: usize| d[p] as usize | (d[p + 1] as usize) << 8;
        // how wide the room is: the map is packed in 12 rows
        let bank = d[0x16ad + 10 * l as usize + 9] as usize;
        let at = w(d, w(d, 0x1d01 + 2 * l as usize) + 2 * a as usize);
        let mut p = if at < 0x8000 { at } else { bank * 0x4000 + at - 0x8000 };
        let mut cols = 0;
        loop { let n = d[p]; p += 1; if n == 0 { break } cols += (n & 0x7f) as u16; p += if n & 0x80 != 0 { n as usize & 0x7f } else { 1 } }
        let lim = (cols / 16).max(1) - 1;
        let sc = x.saturating_sub(128).min(lim * 256);
        for i in 0..32 { let r = w(d, 0x20bc + 2 * i); for (k, b) in [0, sc as u8, (sc >> 8) as u8, lim as u8, 0, 1, y, (x - sc) as u8, a].into_iter().enumerate() { d[r + k] = b } }
    }
    fn input(&self) -> Input { let on = |i: u8| self.held >> i & 1 != 0; Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: on(6), restart: on(7) } }
    fn next(&mut self) -> Input {
        if self.seed > 0 {
            if self.n % 12 == 0 { const C: [u8; 19] = [8, 4, 24, 20, 16, 32, 32, 36, 40, 2, 1, 18, 48, 0, 33, 34, 8, 40, 17]; self.seed ^= self.seed << 13; self.seed ^= self.seed >> 17; self.seed ^= self.seed << 5; self.held = C[(self.seed >> 7) as usize % 19] }
        } else if self.at.0 < self.script.len() {
            let (b, n) = self.script[self.at.0];
            self.held = if b & 64 != 0 && self.at.1 > 0 { b & !64 } else { b };
            self.at.1 += 1; if self.at.1 >= n { self.at = (self.at.0 + 1, 0) }
        } else { self.held = 0 }
        self.input()
    }
}
impl Host for T {
    fn look(&mut self, m: &mut [u8; 0x2000]) {
        self.n += 1;
        let playing = m[0x60] == 3;
        match (self.what, self.step) {
            (What::Start, 0) => self.step = 9,
            (_, 0) if m[0x60] == 23 && self.mem.get(0x60) == Some(&23) && self.n > 100 => {
                m[0xab] = 0; m[0xac] = 0;
                match self.what {
                    What::Room(l, a, x, y) => { self.table(l, a, x, y); m[0x6d] = l; m[0x60] = 2 }
                    What::Boss(l) if l > 5 => { m[0x6d] = l; m[0x60] = 2 }
                    What::Boss(l) => { let (a, cam, _) = DOORS[l as usize]; self.table(l, a, cam + 128, 0x30); m[0x6d] = l; m[0x60] = 2 }
                    What::Scene(k) => { m[0xb9] = k; m[0x60] = 14 }
                    _ => {}
                }
                self.step = 1; self.n = 0;
            }
            (What::Room(_, a, ..), 1) if playing => { m[0x90] = a; m[0x60] = 13; self.step = 2; self.n = 0 }
            (What::Boss(l), 1) if playing => { if l > 5 { m[0xab] = 1; m[0x60] = 16; self.step = 3; self.n = 0 } else { m[0x90] = DOORS[l as usize].0; m[0x60] = 13; self.step = 2; self.n = 0 } }
            (What::Room(..), 2) if playing && self.n > 3 => { unsafe { *self.data = *inside::DATA } self.step = 4; self.n = 0 }
            (What::Boss(l), 2) if playing && self.n > 3 => { unsafe { *self.data = *inside::DATA } m[0x23f] = DOORS[l as usize].2; self.step = 3; self.n = 0 }
            (What::Boss(_), 3) if !playing => self.step = 5,
            (What::Boss(_), 5) if playing => { self.step = 4; self.n = 0 }
            (What::Scene(_), 1) if m[0x60] == 15 => { self.step = 4; self.n = 0 }
            (_, 4) if self.n >= self.wait => { self.step = 9; self.n = 0 }
            (_, 9) => for &(at, place, v) in &self.pokes { if at == self.n || at == 0 { m[place] = v } },
            _ => {}
        }
        if self.step > 0 && self.step < 9 { for &(at, place, v) in &self.pokes { if at == 0 { m[place] = v } } }
        if self.step >= 4 && self.god { m[0x222] = 0; m[0xc8] = m[0xc8].max(5) }
        if self.step < 9 && self.n > 3000 { println!("never got in: state {} step {}", m[0x60], self.step); std::process::exit(1) }
        if self.step == 9 { for c in m.chunks(8) { self.hash = (self.hash ^ u64::from_le_bytes(c.try_into().unwrap())).wrapping_mul(0x100000001b3).rotate_left(23) } }
        self.mem = m.to_vec();
    }
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        let t = std::time::Instant::now();
        if let Some(l) = unsafe { LOOKED } { SLOWEST.fetch_max((t - l).as_micros() as u32, std::sync::atomic::Ordering::Relaxed); }
        unsafe { LOOKED = Some(t) }
        let heard = std::mem::take(&mut sound.orders);
        if self.step < 9 { let on = self.step == 0; self.held = if on && self.n % 60 < 4 { 16 } else { 0 }; return self.input() }
        let mut p = Box::new([0u8; MOST]);
        let size = if self.plain { screen.draw((&mut p[..256 * 192]).try_into().unwrap()); (256, 192) } else if self.deep { screen.paint_deep(&mut p) } else { screen.paint(&mut p) };
        let m = &self.mem;
        let now = format!("state {:2} level {} room {} -> {}x{}", m[0x60], m[0x6d], m[0x90], size.0, size.1);
        if self.log && now != self.last { println!("picture {}: {now} camera {} colours {:02x?} settings {:02x?}", self.n, m[0x70] as u32 | (m[0x71] as u32) << 8, &screen.colours, &screen.settings) }
        *self.stat.entry(now.clone()).or_default() += 1;
        self.last = now;
        if let Some(o) = &mut self.out {
            if self.full { o.write_all(&p[..256 * 192]).unwrap() } else {
                let mut f = vec![0u8; 320 * 180];
                if size.0 == 320 { f.copy_from_slice(&p[..320 * 180]) } else { for y in 0..180 { f[y * 320 + 32..y * 320 + 288].copy_from_slice(&p[(y + 6) * 256..(y + 7) * 256]) } }
                o.write_all(&f).unwrap();
            }
        }
        if let Some((o, every)) = &mut self.cap { if self.left % *every == 0 { o.write_all(&screen.memory[..]).unwrap(); o.write_all(&screen.colours[..32]).unwrap(); o.write_all(&screen.settings[..11]).unwrap(); o.write_all(&self.mem).unwrap(); if self.left <= *every { o.flush().unwrap() } } }
        // for the search of film scenes: 64 bytes of each picture
        if let Some(o) = &mut self.trace { let m = &self.mem; let mut b: Vec<u8> = [0x60, 0x6d, 0x90, 0xbd, 0xc8, 0x70, 0x71, 0xab, 0x88, 0x89, 0x8a, 0xc4, 0xb9, 0x180, 0x32d, 0x1c32].map(|i| m[i]).to_vec(); b[14] = m[0x1d04]; b[13] = (0..24).filter(|i| m[0x300 + 32 * i] != 0 && m[0x319 + 32 * i] & 1 != 0).count() as u8; b.extend(&m[0x200..0x230]); o.write_all(&b).unwrap() }
        if let Some(o) = &mut self.orders { o.write_all(&(heard.len() as u32).to_le_bytes()).unwrap(); o.write_all(&heard).unwrap() }
        if self.left == 1 {
            if let Some(o) = &mut self.orders { o.flush().unwrap() }
            if let Some(o) = &mut self.trace { o.flush().unwrap() }
            if let Some(o) = &mut self.out { o.flush().unwrap() }
            if self.log { std::fs::write("mem.bin", &self.mem).unwrap(); std::fs::write("vram.bin", screen.memory).unwrap() }
            println!("hash {:016x}", self.hash); println!("  slowest picture {} us", SLOWEST.load(std::sync::atomic::Ordering::Relaxed));
            println!("  memory {:.1} MB", memory::used() as f64 / 1048576.0);
            for (k, v) in &self.stat { println!("  {k}: {v}") }
            std::process::exit(0)
        }
        self.left -= 1;
        self.next()
    }
    fn dice(&mut self) -> u8 { self.luck ^= self.luck << 13; self.luck ^= self.luck >> 17; self.luck ^= self.luck << 5; (self.luck >> 8) as u8 & 0x7f }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let num = |s: &str| s.parse::<u32>().unwrap();
    let what = if a[1] == "start" { What::Start } else if let Some(l) = a[1].strip_prefix("boss:") { What::Boss(num(l) as u8) } else if let Some(k) = a[1].strip_prefix("scene:") { What::Scene(num(k) as u8) } else {
        let q: Vec<&str> = a[1].split('@').collect(); let (l, r) = q[0].split_once('.').unwrap(); What::Room(num(l) as u8, num(r) as u8, num(q[1]) as u16, num(q[2]) as u8) };
    let has = |s: &str| a.iter().any(|q| q == s);
    let value = |k: &str| a.iter().find_map(|q| q.strip_prefix(k));
    let seed = a[4].strip_prefix("seed:").map_or(0, |s| num(s) * 7919 + 1);
    let script = if seed > 0 || a[4] == "-" { vec![] } else { a[4].split(',').map(|q| { let (b, n) = q.split_once('x').unwrap(); (num(b) as u8, num(n)) }).collect() };
    let data: *mut [u8; 0x40000] = Box::leak(Box::new(*inside::DATA));
    let pokes = a.iter().filter_map(|q| q.strip_prefix("poke:")).map(|q| { let v: Vec<&str> = q.split(':').collect(); (num(v[0]), usize::from_str_radix(v[1], 16).unwrap() & 0x1fff, u8::from_str_radix(v[2], 16).unwrap()) }).collect();
    let cap = value("cap:").map(|q| { let (f, n) = q.rsplit_once(':').unwrap(); (std::io::BufWriter::new(std::fs::File::create(f).unwrap()), num(n)) });
    let trace = value("trace:").map(|f| std::io::BufWriter::new(std::fs::File::create(f).unwrap()));
    let orders = value("orders:").map(|f| std::io::BufWriter::new(std::fs::File::create(f).unwrap()));
    let t = T { orders, trace, cap, what, step: 0, n: 0, wait: value("wait:").map_or(20, num), left: num(&a[2]), script, at: (0, 0), seed, luck: 0x1234567, held: 0, out: (a[3] != "-").then(|| std::io::BufWriter::new(std::fs::File::create(&a[3]).unwrap())), plain: has("plain"), god: has("god"), deep: has("deep"), log: has("log"), full: has("full"), hash: 1, data, mem: vec![], last: String::new(), stat: Default::default(), pokes };
    let plain = has("plain");
    let at = data as usize;
    std::thread::Builder::new().stack_size(64 << 20).spawn(move || {
        let mut g = Game::new(Box::new(t));
        g.data = unsafe { &*(at as *const [u8; 0x40000]) };
        g.fixes = true; g.screen.all_figures = true; if !plain { g.wide = Some(Box::new(inside::Wide::new())) }
        inside::reset(&mut g);
    }).unwrap().join().unwrap();
}

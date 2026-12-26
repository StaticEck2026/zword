//! Plays a room and gives the pictures: hdtest WORLD.ROOM X Y PLAYER PICTURES OUT(raw 320x192 grey numbers, - for none) SCRIPT|seed:N [wait N] [key]
/// the tablet's own memory manager, so that this bench finds out when it is too small
#[path = "../../android/src/memory.rs"]
mod memory;
use asterix_game::{inside, Game, Host, Input, Screen, Sound, MOST};
use std::io::Write;
static mut LOOKED: Option<std::time::Instant> = None;
static SLOWEST: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
/// one room of the list rooms.bin: world, room, round, room one comes from, player, columns, and its blocks
#[derive(Clone)]
struct Place { world: u8, round: u8, cols: u8, blocks: Vec<u16> }
#[derive(Default)]
struct Survey { on: bool, changes: std::collections::BTreeMap<(u8, u8), (u32, usize)>, tiles: Vec<std::collections::BTreeSet<u64>>, odd: std::collections::BTreeMap<(usize, u8), (u32, u16)>, seen: u32, bad: u32 }
struct T { time: u8, bar: (u8, u8, u8, u8), tell: u32, free: bool, place: Place, cols: Vec<(u8, u8, u8)>, survey: Survey, hash: u64, via: u8, vias: u8, data: *mut [u8; 0x80000], y: u8, state: u32, wait: u32, script: Vec<(u8, u32)>, at: (usize, u32), left: u32, out: Option<std::io::BufWriter<std::fs::File>>, room: u8, player: u8, x: u16, luck: u32, seed: u32, held: u8, n: u32, sizes: (usize, usize), log: bool, key: bool, god: bool, classic: bool, mem: Vec<u8>, stat: std::collections::BTreeMap<String, u32>, map: Vec<u8> }
unsafe impl Send for T {}
impl Host for T {
    fn look(&mut self, m: &mut [u8; 0x2000]) {
        if self.log { unsafe {
            static mut MAPS: Vec<u8> = Vec::new(); static mut LAST: (u8, u8, u8, bool) = (0, 0, 0, false); static mut SINCE: u32 = 0;
            #[allow(static_mut_refs)] { if MAPS.is_empty() { MAPS = std::fs::read("maps.bin").unwrap() }
            let mut at = 0; let mut wrong = 0; let mut long = 0;
            while at < MAPS.len() { let n = MAPS[at + 2] as usize | (MAPS[at + 3] as usize) << 8; if MAPS[at] == m[0x90] && MAPS[at + 1] == m[0x92] { long = n; wrong = (0..n).filter(|i| m[0xa00 + i] & 127 != MAPS[at + 4 + i]).count() } at += 4 + n }
            let now = (m[0x60], m[0x90], m[0x92], wrong * 8 > long); SINCE += 1;
            if now != LAST { println!("after {} pictures: state {} world {} room {} strange map {} ({} of {}) mine {}", SINCE, now.0, now.1, now.2, now.3, wrong, long, self.state); LAST = now; SINCE = 0 } }
        } }
        match self.state {
            0 if m[0x60] == 3 && self.via > 0 => { m[0x90] = self.place.world; m[0x91] = self.place.round; m[0x92] = self.via; m[0x71] = 0; m[0x72] = 0; m[0x87] = self.player; m[0x8e] = 0; m[0x240..0x680].fill(0); m[0x60] = 2; self.via = 0; self.state = 9; self.n = 0; self.table(self.vias) }
            9 => { self.n += 1; if m[0x60] == 3 && self.n > 21 { self.state = 0; self.table(self.room) } }
            0 if m[0x60] == 3 => {
                let sc = self.x.saturating_sub(128);
                m[0x90] = self.place.world; m[0x91] = self.place.round; m[0x92] = self.room; m[0x71] = sc as u8; m[0x72] = (sc >> 8) as u8; m[0x87] = self.player; m[0x8e] = 0;
                m[0x240..0x680].fill(0); m[0x60] = 2; self.state = 1; self.n = 0;
            }
            1 => { self.n += 1; if m[0x60] == 2 { m[0x91] = self.place.round; m[0x76] = 0 } if m[0x60] == 3 && m[0x92] == self.room && self.n > 21 { self.state = 2; self.n = 0; } if self.n > 900 { println!("never got in"); std::process::exit(1) } }
            2 => { self.n += 1; if self.n >= self.wait { self.state = 3; self.n = 0; if self.free { unsafe { (&mut *self.data)[0x2c579..0x2c579 + 832].copy_from_slice(&inside::DATA[0x2c579..0x2c579 + 832]) } } if self.key { m[0x8c] = 1; m[0x11c] = 2 } if self.bar.0 > 0 { m[0x8b] = self.bar.0; m[0x11c] = 1 } } }
            _ => { if self.bar.1 > 0 { m[0x9d] = self.bar.1 } if self.bar.3 > 0 { m[0x9b] = self.bar.3 } if self.bar.2 > 0 { m[0x9a] = if self.n < 40 { self.bar.2 + 1 } else { self.bar.2 } } if self.time > 0 && self.n == 20 { m[0xa2] = self.time; m[0xa3] = 0 }
                if self.god { m[0x9a] = m[0x9a].max(3); if m[0xa3] == 0 { m[0xa3] = 4 } }
                if m[0x60]==3 {
                    if self.map.first() != Some(&m[0x92]) { self.map = m[0x92..0x93].to_vec(); self.map.extend_from_slice(&m[0xa00..0xa00+1440]); }
                    let many = (0..1440).filter(|&i| self.map[i+1] != m[0xa00+i]).count();
                    for i in 0..1440 { if self.map[i+1] != m[0xa00+i] && self.log { println!("picture {} room {} column {} row {}: {} -> {}", self.n, m[0x92], i/10, i%10, self.map[i+1] & 127, m[0xa00+i] & 127); } if self.survey.on && many < 13 && self.map[i+1] != m[0xa00+i] && m[0x92] == self.room { let e = self.survey.changes.entry((self.map[i+1] & 127, m[0xa00+i] & 127)).or_insert((0, i)); e.0 += 1 } self.map[i+1] = m[0xa00+i]; } } }
        }
        if self.state == 3 { for c in m.chunks(8) { self.hash = (self.hash ^ u64::from_le_bytes(c.try_into().unwrap())).wrapping_mul(0x100000001b3).rotate_left(23) } }
        self.mem = m.to_vec();
    }
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        // everything the game does for one picture, drawing it included
let t = std::time::Instant::now();
        if let Some(l) = unsafe { LOOKED } { SLOWEST.fetch_max((t - l).as_micros() as u32, std::sync::atomic::Ordering::Relaxed); }
        unsafe { LOOKED = Some(t) }
        // for films: ORDERS=FILE the orders of the sound (from the way in on), TRACE=FILE where everybody is, for every picture of the round
        if self.state >= 1 {
            static FILES: std::sync::OnceLock<[Option<std::fs::File>; 2]> = std::sync::OnceLock::new();
            let f = FILES.get_or_init(|| ["ORDERS", "TRACE"].map(|k| std::env::var(k).ok().map(|n| std::fs::File::create(n).unwrap())));
            if let Some(mut f) = f[0].as_ref() { f.write_all(&(sound.orders.len() as u32).to_le_bytes()).unwrap(); f.write_all(&sound.orders).unwrap() }
            if let Some(mut f) = f[1].as_ref().filter(|_| self.state >= 3) { let m = &self.mem; let mut r = vec![m[0x60], m[0x90], m[0x92], m[0x9a], m[0x9d], m[0x71], m[0x72], 0]; r.extend(&m[0xc0..0xc8]); r.extend(&m[0x200..0x230]); f.write_all(&r).unwrap() }
        }
        sound.orders.clear();
        let mut p = Box::new([0u8; MOST]);
        if self.state < 3 { self.n0(); let on = self.state == 0 && self.via == self.vias; self.held = if on && { self.seed = self.seed.wrapping_add(1); self.seed % 60 < 4 } { 16 } else { 0 }; return self.input() }
        let size = if self.classic { screen.draw((&mut p[..256 * 192]).try_into().unwrap()); (256, 192) } else { if std::env::args().any(|a| a == "deep") { screen.paint_deep(&mut p) } else { screen.paint(&mut p) } };
        let m = &self.mem;
        let _ = self.place.cols;
        if self.survey.on && m[0x60] == 3 && m[0x92] == self.room && m[0x90] == self.place.world {
            let s = &mut self.survey;
            s.seen += 1;
            for t in 256..448 { let mut h = 7u64; for c in screen.memory[t * 32..t * 32 + 32].chunks(8) { h = (h ^ u64::from_le_bytes(c.try_into().unwrap())).wrapping_mul(0x9e3779b97f4a7c15).rotate_left(29) } s.tiles[t].insert(h); }
            let camera = m[0x71] as usize | (m[0x72] as usize) << 8;
            let mut wrong = vec![];
            if self.n % 7 == 0 { for cx in 1..15 { for cy in 0..10 {
                let cell = (camera >> 4) + cx;
                let b = m[(0xa00 + cell * 10 + cy).min(0x1fff)] & 127;
                let column = ((((cell * 16) as i32 - camera as i32) as u8).wrapping_sub(screen.settings[8]) >> 3) as usize;
                for k in 0..4 { let e = 0x3800 + (4 + cy * 2 + (k >> 1)) * 64 + (column + (k & 1) & 31) * 2; let tile = u16::from_le_bytes([screen.memory[e], screen.memory[e + 1]]);
                    if tile & 0x7ff != self.place.blocks[b as usize * 4 + k] & 0x7ff { wrong.push((cell * 10 + cy, b, tile)) } }
            } }
            if wrong.len() < 200 { for (c, b, tile) in wrong { let o = s.odd.entry((c, b)).or_insert((0, tile)); o.0 += 1 } } else { s.bad += 1 } }
        }
        *self.stat.entry(format!("state {:02x} world {} room {} -> {}x{}", m[0x60], m[0x90], m[0x92], size.0, size.1)).or_default() += 1;
        if size != self.sizes && self.log { println!("picture {}: {}x{} state {:02x} room {} energy {} x {}", self.n, size.0, size.1, m[0x60], m[0x92], m[0x9a], m[0x20d] as u32 + m[0x71] as u32 + 256 * m[0x72] as u32) }
        if self.log && self.tell == self.n { for cy in 0..10 { let mut l = String::new(); for cx in 1..15usize { let camera = m[0x71] as usize | (m[0x72] as usize) << 8; let cell = (camera >> 4) + cx; let b = m[0xa00 + cell * 10 + cy] as usize & 127; let column = ((((cell * 16) as i32 - camera as i32) as u8).wrapping_sub(screen.settings[8]) >> 3) as usize; let e = 0x3800 + (4 + cy * 2) * 64 + (column & 31) * 2; l += &format!(" {}:{:x}/{:x}", b, u16::from_le_bytes([screen.memory[e], screen.memory[e + 1]]), self.place.blocks[b * 4]) } println!("T{l}") } }
        if self.log { println!("@ {} round {} room {} camera {} size {} blocks {:?} figures {}", self.n, m[0x91], m[0x92], m[0x71] as u32 + 256 * m[0x72] as u32, size.0, &m[0xa00..0xa04], m[0x60]) }
        self.sizes = size;
        if let Some(o) = &mut self.out {
            // with FULL set the old look keeps all its 256 x 192 dots
            if self.classic && std::env::var_os("FULL").is_some() { o.write_all(&p[..256 * 192]).unwrap(); self.n += 1; self.left -= 1; if self.left == 0 { o.flush().unwrap(); std::process::exit(0) } return self.next_input() }
            let mut f = vec![0u8; 320 * 180];
            if size.0 == 320 { f.copy_from_slice(&p[..320 * 180]) } else { for y in 0..180 { f[y * 320 + 32..y * 320 + 288].copy_from_slice(&p[(y + 6) * 256..(y + 7) * 256]) } }
            o.write_all(&f).unwrap();
        }
        self.n += 1; self.left -= 1;
        if self.left == 0 {
            if let Some(o) = &mut self.out { o.flush().unwrap() }
            if self.survey.on {
                let s = &self.survey;
                for (k, v) in &s.changes { println!("C {} {} {} {}", k.0, k.1, v.0, v.1) }
                for (t, v) in s.tiles.iter().enumerate().filter(|t| t.1.len() > 1) { println!("T {t} {}", v.len()) }
                for (k, v) in &s.odd { println!("O {} {} {} {}", k.0, k.1, v.0, v.1) }
                println!("N {} {}", s.seen, s.bad);
            }
            println!("first blocks {:?}", m[0xa00..0xa14].iter().map(|b| b & 127).collect::<Vec<_>>()); println!("hash {:016x}", self.hash); println!("  slowest picture {} us", SLOWEST.load(std::sync::atomic::Ordering::Relaxed)); println!("  memory {:.1} MB", memory::used() as f64 / 1048576.0); println!("end: x {} room {} energy {} lives {} state {:02x} score {:?}", m[0x20d] as u32 + m[0x71] as u32 + 256 * m[0x72] as u32, m[0x92], m[0x9a], m[0x9d], m[0x60], &m[0xc0..0xc7]);
            for (k, v) in &self.stat { println!("  {k}: {v}") }
            std::process::exit(0)
        }
        self.next_input()
    }
    fn dice(&mut self) -> u8 { self.luck ^= self.luck << 13; self.luck ^= self.luck >> 17; self.luck ^= self.luck << 5; (self.luck >> 8) as u8 & 0x7f }
}
impl T {
    /// where one arrives in a room
    fn table(&mut self, room: u8) {
        let (x, y) = if room == self.room { (self.x, self.y) } else { (48, 100) };
        let sc = x.saturating_sub(128);
        for r in 0..104 { for (i, b) in [0, sc as u8, (sc >> 8) as u8, self.cols.iter().find(|c| c.0 == self.place.world && c.1 == room).map_or(0, |c| (c.2 / 16).saturating_sub(1)), 0, y, (x - sc) as u8, room].into_iter().enumerate() { unsafe { (*self.data)[0x2c579 + 8 * r + i] = b } } }
    }
    fn n0(&mut self) {}
    fn next_input(&mut self) -> Input {
        if self.script.is_empty() {
            if self.n % 12 == 0 { const C: [u8; 19] = [8, 4, 24, 20, 16, 32, 32, 36, 40, 2, 1, 18, 48, 0, 33, 34, 8, 40, 17]; self.held = C[(self.dice2() as usize) % 19] }
        } else if self.at.0 < self.script.len() {
            let (b, n) = self.script[self.at.0];
            self.held = if self.at.1 + 3 < n || b == 0 { b } else { b & !32 };
            self.at.1 += 1; if self.at.1 >= n { self.at = (self.at.0 + 1, 0) }
        } else { self.held = 0 }
        self.input()
    }
    fn dice2(&mut self) -> u32 { self.seed ^= self.seed << 13; self.seed ^= self.seed >> 17; self.seed ^= self.seed << 5; self.seed >> 7 }
    fn input(&self) -> Input { let on = |i: u8| self.held >> i & 1 != 0; Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: false, restart: false } }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let v = |i: usize| a[i].parse::<u32>().unwrap();
    let (world, room) = a[1].split_once('.').map_or_else(|| (0, v(1) as u8), |(w, r)| (w.parse().unwrap(), r.parse().unwrap()));
    let list = std::fs::read(std::env::var("ROOMS").unwrap_or("rooms.bin".into())).expect("rooms.bin");
    let own = list.chunks(1032).find(|c| c[0] == world && c[1] == room).expect("no such room");
    let place = Place { world, round: own[2], cols: own[5], blocks: own[8..].chunks(2).map(|c| u16::from_le_bytes([c[0], c[1]])).collect() };
    let cols = list.chunks(1032).map(|c| (c[0], c[1], c[5])).collect();
    let (x, y, player, n) = ( v(2) as u16, v(3) as u8, v(4) as u8, v(5));
    let out = (a[6] != "-").then(|| std::io::BufWriter::new(std::fs::File::create(&a[6]).unwrap()));
    let (script, seed) = if let Some(s) = a[7].strip_prefix("seed:") { (vec![], s.parse::<u32>().unwrap() * 7919 + 1) } else { (a[7].split(',').map(|q| { let (b, n) = q.split_once('x').unwrap(); (b.parse().unwrap(), n.parse().unwrap()) }).collect(), 1) };
    let has = |s: &str| a.iter().position(|q| q == s);
    let data = Box::new(*inside::DATA);
    let data: *mut [u8; 0x80000] = Box::leak(data);
    let via = if own[3] == room { 0 } else { own[3] };
    let bar = |k: &str| a.iter().find_map(|q| q.strip_prefix(k)).map_or(0, |v| v.parse().unwrap());
    let mut t = T { time: bar("time:"), bar: (bar("potion:"), bar("lives:"), bar("energy:"), bar("most:")), tell: has("tell").map_or(9999999, |i| v(i + 1)), free: has("free").is_some(), survey: Survey { on: has("survey").is_some(), tiles: vec![Default::default(); 512], ..Default::default() }, place, cols, hash: 7, via, vias: via, data, y, state: 0, wait: has("wait").map_or(30, |i| v(i + 1)), script, at: (0, 0), left: n, out, room, player, x, luck: 77, seed, held: 0, n: 0, sizes: (0, 0), log: has("log").is_some(), key: has("key").is_some(), god: has("god").is_some(), classic: has("classic").is_some(), mem: vec![0; 0x2000], stat: Default::default(), map: vec![] };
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

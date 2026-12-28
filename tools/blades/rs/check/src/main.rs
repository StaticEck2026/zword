//! The original in the console model beside the Rust game, picture by picture.
//! check SEED SECONDS   compares; prints the first difference of each start
use nes::Nes;
use blades_game::{Figure, Game, Host, Input, Screen, Sound};
use std::{cell::RefCell, collections::BTreeMap, rc::Rc, time::Instant};
struct Rng(u64);
impl Rng { fn n(&mut self, m: u32) -> u32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 20) as u32 % m } }
struct Run { nes: Nes, r: Rng, f: u32, end: u32, mode: u32, held: [u8; 2], more: [u32; 2], bad: Option<String>, pics: u64, seen: BTreeMap<u16, u32>, poke: Vec<(usize, u8)>, wild: u32, inv: BTreeMap<Key, Vec<u8>>, views: BTreeMap<u32, Vec<u8>> }
type Key = (u8, u8, u64);
struct H(Rc<RefCell<Run>>);
const PLAY: [u8; 24] = [128, 64, 32, 16, 129, 65, 33, 17, 130, 66, 34, 18, 1, 2, 1, 2, 144, 80, 160, 96, 0, 145, 97, 3];
fn own(i: usize) -> bool { i < 0x1d0 || i > 0x1ff }
impl Run {
    fn differs(&self, s: &Screen, ram: &[u8; 0x800], snd: &[(u8, u8)]) -> Option<String> {
        let n = &self.nes;
        for i in 0..0x800 { if own(i) && ram[i] != n.ram[i] { return Some(format!("ram {:04x}: {:02x} not {:02x}", i, ram[i], n.ram[i])) } }
        for i in 0..0x2000 { if s.tiles[i] != n.chr[i] { return Some(format!("tiles {:04x}: {:02x} not {:02x}", i, s.tiles[i], n.chr[i])) } }
        for i in 0..0x800 { if s.map[i] != n.nt[i] { return Some(format!("map {:04x}: {:02x} not {:02x}", i, s.map[i], n.nt[i])) } }
        if s.colours != n.pal { return Some("colours".into()) }
        if s.figures != n.oam { let i = (0..256).find(|&i| s.figures[i] != n.oam[i]).unwrap(); return Some(format!("figures {i}: {:x} not {:x}", s.figures[i], n.oam[i])) }
        let (a, b) = ((s.settings, s.shown, s.scroll, s.fine, s.place, s.second), (n.ctrl, n.mask, n.t, n.fx, n.v, n.w));
        if a != b { return Some(format!("screen settings {:x?} not {:x?}", a, b)) }
        let m: Vec<(u8, u8)> = n.snd.iter().map(|x| (x.1, x.2)).filter(|x| x.0 != 0x11).collect();
        if m != snd { return Some(format!("sound {:x?} not {:x?}", &snd[..snd.len().min(12)], &m[..m.len().min(12)])) }
        if let Some(o) = &s.old { if o[..] != n.pic[..] { let i = (0..o.len()).find(|&i| o[i] != n.pic[i]).unwrap(); return Some(format!("picture at {},{}", i % 256, i / 256)) } }
        None
    }
}
fn input(p: u8) -> Input { Input { a: p & 1 != 0, b: p & 2 != 0, select: p & 4 != 0, start: p & 8 != 0, up: p & 16 != 0, down: p & 32 != 0, left: p & 64 != 0, right: p & 128 != 0, aim: 0 } }
fn word(t: &[u8], a: usize) -> usize { let d = blades_game::inside::DATA; let _ = t; d[a] as usize | (d[a + 1] as usize) << 8 }
impl Host for H {
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], s: &Screen) {
        let mut r = self.0.borrow_mut();
        let d = blades_game::inside::DATA;
        for f in placed {
            if f.kind == 2 { continue }
            let q = word(d, if f.kind == 0 { 0x316 } else { 0x3f6 } + f.id as usize * 2);
            if q < 0x8000 || q >= 0xc000 { continue }
            let q = q - 0x8000;
            let mut h = 0xcbf29ce484222325u64;
            for i in 0..d[q] as usize { let t = d[q + 2 + 4 * i] as usize; let b = (t & 1) << 12 | (t & 0xfe) << 4; for v in &s.tiles[b..b + 32] { h = (h ^ *v as u64).wrapping_mul(0x100000001b3) } }
            let k = (f.kind, f.id, h);
            if !r.inv.contains_key(&k) { let mut v = s.tiles.to_vec(); v.extend_from_slice(&s.colours); v.extend_from_slice(&[f.x as u8, f.y as u8, f.look, f.slot]); v.extend_from_slice(ram); r.inv.insert(k, v); }
        }
        // one whole view of every scene, step and picture number
        let key = (ram[0x18] as u32) << 24 | (ram[0x30] as u32) << 16 | (ram[0x67] as u32) << 8 | (ram[0x31] as u32 | ram[0x19] as u32) & 15;
        if let Some(o) = &s.old { if !r.views.contains_key(&key) || r.r.0 & 0x1ff == 0 { let mut v = o.to_vec(); v.extend_from_slice(&s.tiles); v.extend_from_slice(&s.map); v.extend_from_slice(&s.colours); v.extend_from_slice(ram); r.views.insert(key, v); } }
    }
    fn lost(&mut self, b: u8, a: u16) { self.0.borrow_mut().bad = Some(format!("no routine {b}:{a:04x}")); std::panic::panic_any(0u8) }
    fn luck(&mut self) -> Option<u8> { let mut r = self.0.borrow_mut(); let v = r.r.n(256) as u8; r.nes.ram[0x24] = v; Some(v) }
    fn look(&mut self, ram: &mut [u8; 0x800]) {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        r.nes.snd.clear();
        r.nes.calls.clear();
        if !r.nes.round() { r.bad = Some(format!("the original stops at {:04x}", r.nes.jam)); return }
        for i in 0..0x800 { if own(i) && ram[i] != r.nes.ram[i] { r.bad = Some(format!("ram {:04x}: {:02x} not {:02x}", i, ram[i], r.nes.ram[i])); return } }
        *r.seen.entry((ram[0x18] as u16) << 8 | ram[0x30] as u16).or_insert(0) += 1;
        // now and then something that would take hours to happen
        if r.wild > 0 && r.f > 1200 && r.r.n(1500) == 0 {
            let k = r.r.n(if r.wild == 1 { 7 } else { 14 });
            let v = r.r.n(256) as u8;
            let q: Vec<(usize, u8)> = match k {
                0 | 1 => vec![(0xc0, 0), (0xc1, 0), (0xc2, 0), (0xc3, 2)],
                2 => vec![(0x34, v % 4), (0xc0, 0), (0xc1, 0), (0xc2, 0), (0xc3, 1)],
                3 => vec![(0x29, v % 2)],
                4 => vec![(0x07ea, v % 4)],
                5 => vec![(0x07ff, v % 3), (0xc0, 0), (0xc1, 0), (0xc2, 0), (0xc3, 1)],
                6 => if ram[0x18] == 5 && ram[0x30] == 7 { let mut l = vec![(0x30, 17), (0x31, 0), (0x7a, 0), (0x74, 0), (0x33, 0), (0x6d, 0), (0x70, v & 1), (0xb1, ram[0x99]), (0xb0, ram[0x97]), (0xaf, ram[0x96])]; l.extend((0x80..0x90).map(|a| (a, 0))); l } else { vec![] },
                7 => vec![(0x30, v % 20), (0x31, 0)],
                8 => vec![(0x18, 7), (0x19, 0)],
                9 => vec![(0x6e, v & 1)],
                10 => vec![(0x34, v % 5)],
                11 => vec![(0x18, 4), (0x19, 0), (0x29, 1)],
                12 => vec![(0x74, v & 1)],
                _ => vec![(0x18, [3, 4, 6, 7][v as usize & 3]), (0x19, 0)],
            };
            if std::env::var("SHOW").is_ok() { eprintln!("{} scene {:x} {:x} step {:x}: {:x?}", r.f, ram[0x18], ram[0x30], ram[0x31], q) }
            r.poke = q;
        }
        for (a, v) in r.poke.drain(..) { ram[a] = v; r.nes.ram[a] = v }
    }
    fn show(&mut self, s: &mut Screen, snd: &mut Sound) -> [Input; 2] {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        let ram = r.nes.ram; // memory was compared in look
        if r.bad.is_none() { r.bad = r.differs(s, &ram, &snd.orders) }
        if r.bad.is_some() { let m = format!("picture {} scene {:02x} {:02x} step {:02x}: {}", r.f, ram[0x18], ram[0x30], ram[0x19], r.bad.take().unwrap()); r.bad = Some(m); std::panic::panic_any(0u8) }
        snd.orders.clear();
        snd.voice = None;
        r.f += 1; r.pics += 1;
        if r.f > r.end { std::panic::panic_any(1u8) }
        for i in 0..2 {
            if r.more[i] == 0 {
                let menu = r.f < 1500;
                r.held[i] = if menu { [8, 0, 32, 16, 1, 0, 128, 4][r.r.n(8) as usize] } else { PLAY[r.r.n(24) as usize] };
                r.more[i] = if menu { [3, 3, 20][r.r.n(3) as usize] } else { [2, 4, 8, 16, 24, 40, 60][r.r.n(7) as usize] };
                if r.r.n(60) == 0 { r.held[i] = 8; r.more[i] = 3 }
            }
            r.more[i] -= 1;
        }
        let p = if r.mode == 0 { [0, 0] } else { r.held };
        r.nes.pad = p;
        [input(p[0]), input(p[1])]
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let seed: u64 = a[1].parse().unwrap();
    let secs: f32 = a[2].parse().unwrap();
    let rom = std::fs::read("rom/blades.nes").unwrap();
    std::panic::set_hook(Box::new(|i| if i.payload().downcast_ref::<u8>().is_none() { eprintln!("{i} {}", std::backtrace::Backtrace::force_capture()) }));
    let t = Instant::now();
    let mut r = Rng(seed * 7919 + 12345); for _ in 0..9 { r.n(5); }
    let (mut n, mut pics, mut bad) = (std::env::var("FROM").map_or(0, |x| x.parse::<u32>().unwrap()), 0, 0);
    let mut seen: BTreeMap<u16, u32> = BTreeMap::new();
    let mut cov = vec![0u8; 0];
    let (mut inv, mut views) = (BTreeMap::new(), BTreeMap::new());
    for _ in 0..n { r.n(3); r.n(6); }
    while t.elapsed().as_secs_f32() < secs {
        let run = Rc::new(RefCell::new(Run { nes: Nes::new(&rom), r: Rng((seed << 20) + n as u64 * 104729 + 77), f: 0, end: [5000, 9000, 14000][r.n(3) as usize], mode: r.n(6), held: [0; 2], more: [0; 2], bad: None, pics: 0, seen: BTreeMap::new(), poke: vec![], wild: n % 3, inv: BTreeMap::new(), views: BTreeMap::new() }));
        let h = H(run.clone());
        let e = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut g: Box<Game> = Box::new(Game::new(Box::new(h)));
            if n % 2 == 0 { g.screen.keep_old() }
            blades_game::run(&mut g);
        }));
        let q = run.borrow();
        if e.err().and_then(|x| x.downcast_ref::<u8>().copied()) != Some(1) { bad += 1; if bad < 5 { println!("seed {seed} start {n}: {}", q.bad.clone().unwrap_or("stopped".into())) } if bad > 40 { break } }
        for (k, v) in &q.seen { *seen.entry(*k).or_insert(0) += v }
        if cov.is_empty() { cov = q.nes.cov.clone() } else { for i in 0..cov.len() { cov[i] |= q.nes.cov[i] } }
        for (k, v) in &q.inv { inv.entry(*k).or_insert_with(|| v.clone()); }
        for (k, v) in &q.views { views.entry(*k).or_insert_with(|| v.clone()); }
        pics += q.pics; n += 1;
    }
    std::fs::write(format!("cov/check{seed}.bin"), &cov).ok();
    let mut o = vec![];
    for (k, v) in &inv { o.extend_from_slice(&[k.0, k.1]); o.extend_from_slice(&k.2.to_le_bytes()); o.extend_from_slice(v) }
    std::fs::write(format!("cov/inv{seed}.bin"), &o).ok();
    let mut o = vec![];
    for (k, v) in &views { o.extend_from_slice(&k.to_le_bytes()); o.extend_from_slice(v) }
    std::fs::write(format!("cov/view{seed}.bin"), &o).ok();
    println!("seed {seed}: starts {n}, pictures {pics}, different {bad}, scenes {:x?}", seen.keys().collect::<Vec<_>>());
}

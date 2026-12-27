//! The original in the console model beside the Rust game, picture by picture.
//! check SEED SECONDS [cavern]   compares; prints the first difference of each start
use nes::Nes;
use digger_game::{Figure, Game, Host, Input, Screen, Sound};
use std::{cell::RefCell, collections::BTreeMap, rc::Rc, time::Instant};
struct Rng(u64);
impl Rng { fn n(&mut self, m: u32) -> u32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 20) as u32 % m } }
/// memory the game writes for both to see at the same moment
struct Run { nes: Nes, r: Rng, f: u32, end: u32, cave: usize, phase: u8, held: u8, more: u32, god: u8, spot: Option<(u8, u8, u8, u8)>, bad: Option<String>, pics: u64, seen: BTreeMap<u16, u32>, inv: BTreeMap<Key, Vec<u8>>, before: Vec<Figure> }
type Key = (u8, u8, u16, u8, u8, u8);
struct H(Rc<RefCell<Run>>);
const PLAY: [u8; 20] = [128, 128, 129, 129, 64, 65, 130, 2, 2, 1, 1, 32, 16, 18, 34, 0, 144, 96, 4, 17];
impl Run {
    fn differs(&self, s: &Screen, ram: &[u8; 0x800], snd: &[(u8, u8)]) -> Option<String> {
        let n = &self.nes;
        for i in 0..0x800 { if i != 0xfb && i != 0x10e && (i < 0x1d0 || i > 0x1ff) && ram[i] != n.ram[i] { return Some(format!("ram {:04x}: {:02x} not {:02x}", i, ram[i], n.ram[i])) } }
        for i in 0..0x2000 { if s.tiles[i] != n.chr[i] && !(0x1d80..0x1e00).contains(&i) { return Some(format!("tiles {:04x}: {:02x} not {:02x}", i, s.tiles[i], n.chr[i])) } }
        for i in 0..0x800 { if s.map[i] != n.nt[i] { return Some(format!("map {:04x}: {:02x} not {:02x}", i, s.map[i], n.nt[i])) } }
        if s.colours != n.pal { return Some("colours".into()) }
        if s.figures != n.oam { let i = (0..256).find(|&i| s.figures[i] != n.oam[i]).unwrap(); return Some(format!("figures {i}: {:x} not {:x}", s.figures[i], n.oam[i])) }
        let (a, b) = ((s.settings, s.shown, s.scroll, s.fine, s.place, s.second, s.panel), (n.ctrl, n.mask, n.t, n.fx, n.v, n.w, n.mirror != 0));
        if a != b { return Some(format!("screen settings {:x?} not {:x?}", a, b)) }
        let m: Vec<(u8, u8)> = n.snd.iter().map(|x| (x.1, x.2)).collect();
        if m != snd { return Some(format!("sound {:x?} not {:x?}", &snd[..snd.len().min(12)], &m[..m.len().min(12)])) }
        if let Some(o) = &s.old { if o[..] != n.pic[..] { let i = (0..o.len()).find(|&i| o[i] != n.pic[i]).unwrap(); return Some(format!("picture at {},{}", i % 256, i / 256)) } }
        None
    }
}
impl Host for H {
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], s: &Screen) {
        let mut r = self.0.borrow_mut();
        for f in placed {
            // cave, kind, table, parts, first tile, look -> tiles, colours and where it was
            let k = (ram[7], f.kind, f.table, f.parts, f.base, f.look);
            if !r.inv.contains_key(&k) { let mut v = s.tiles[..0x1000].to_vec(); v.extend_from_slice(&s.colours); v.extend_from_slice(&f.x.to_le_bytes()); v.extend_from_slice(&f.y.to_le_bytes()); v.extend_from_slice(&ram[..]); r.inv.insert(k, v); }
        }
        r.before = placed.to_vec();
    }
    fn lost(&mut self, b: u8, a: u16) { if std::env::var("CALLS").is_ok() { println!("{}", std::backtrace::Backtrace::force_capture()) } self.0.borrow_mut().bad = Some(format!("no routine {b}:{a:04x}")); std::panic::panic_any(0u8) }
    fn look(&mut self, ram: &mut [u8; 0x800]) {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        r.nes.snd.clear();
        r.nes.calls.clear();
        if !r.nes.round() { r.bad = Some(format!("the original stops at {:04x}", r.nes.jam)); return }
        for i in 0..0x800 { if i != 0xfb && i != 0x10e && (i < 0x1d0 || i > 0x1ff) && ram[i] != r.nes.ram[i] { r.bad = Some(format!("ram {:04x}: {:02x} not {:02x}", i, ram[i], r.nes.ram[i])); return } }
        let mut put = |n: &mut Nes, a: usize, v: u8| { ram[a] = v; n.ram[a] = v };
        let place = |n: &Nes| n.ram[0] as u16 | (n.ram[1] as u16) << 8;
        let p = place(&r.nes);
        *r.seen.entry(p).or_insert(0) += 1;
        if r.phase == 0 && matches!(p, 0x8394 | 0x8400 | 0x8418) {
            r.phase = 1;
            if r.cave < 8 { put(&mut r.nes, 7, r.cave as u8); put(&mut r.nes, 0, 0x21); put(&mut r.nes, 1, 0x83); put(&mut r.nes, 3, 1) }
        }
        if r.phase == 1 && matches!(p, 0x8394..=0x8418) {
            if r.god & 1 != 0 { put(&mut r.nes, 0x0a, 0x12); put(&mut r.nes, 0x0b, 0) }
            if r.r.n(1500) == 0 {
                match r.r.n(7) {
                    0 => if r.nes.ram[7] != 7 || r.nes.ram[3] & 1 == 0 { let v = r.nes.ram[3] | 0x20; put(&mut r.nes, 3, v) },
                    1 => { put(&mut r.nes, 0x1b, 1); put(&mut r.nes, 0x0a, 0); let v = r.r.n(3) as u8; put(&mut r.nes, 0x3f8, v); if v != 1 { put(&mut r.nes, 0x140, 9) } r.god &= 2 }
                    2 => { put(&mut r.nes, 0x1b, 1); put(&mut r.nes, 0x0a, 1); r.god &= 2 }
                    3 => { put(&mut r.nes, 0x19, 0x72); put(&mut r.nes, 0x1a, 0xfe); put(&mut r.nes, 0, 0x72); put(&mut r.nes, 1, 0xfe) }
                    4 => { put(&mut r.nes, 0, 0xd2); put(&mut r.nes, 1, 0x88) }
                    5 => { let v = [0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf7][(r.nes.ram[7] & 7) as usize]; put(&mut r.nes, 0x50, 0); put(&mut r.nes, 0x56, 0); put(&mut r.nes, 0x59, 0); put(&mut r.nes, 7, v); put(&mut r.nes, 0, 0x21); put(&mut r.nes, 1, 0x83) }
                    _ => { for a in [0x188, 0x189, 0x18a] { let v = r.r.n(256) as u8; put(&mut r.nes, a, v) } }
                }
            }
            if r.god & 2 != 0 && r.r.n(350) == 0 {
                // somewhere else in this cave, where there is room
                let w = r.nes.ram[0x3e] as usize;
                for _ in 0..60 {
                    let (x, y) = (r.r.n(w as u32 - 1) as usize, r.r.n((0x300 / w) as u32 - 1) as usize);
                    let i = 0x400 + y * w + x;
                    if r.nes.ram[i] <= 1 && i < 0x700 { let (x, y) = (x * 32 + 8, y * 32); for (a, v) in [(0x4c, x as u8), (0x4d, (x >> 8) as u8), (0x4e, y as u8), (0x4f, (y >> 8) as u8)] { put(&mut r.nes, a, v) } break }
                }
            }
        }
    }
    fn show(&mut self, s: &mut Screen, snd: &mut Sound) -> Input {
        let mut r = self.0.borrow_mut();
        let r = &mut *r;
        let ram = r.nes.ram; // memory was compared in look
        if r.bad.is_none() { r.bad = r.differs(s, &ram, &snd.orders) }
        if r.bad.is_some() { let m = format!("cavern {} picture {} at {:02x}{:02x} pc {:04x}: {}", r.nes.ram[7], r.f, r.nes.ram[1], r.nes.ram[0], r.nes.pc, r.bad.take().unwrap()); r.bad = Some(m); std::panic::panic_any(0u8) }
        snd.orders.clear();
        r.f += 1; r.pics += 1;
        if r.f > r.end { std::panic::panic_any(1u8) }
        let p = if r.phase == 0 { if r.cave == 9 { 0 } else if r.f % 50 < 4 && r.f > 200 { 8 } else { 0 } } else {
            if r.more == 0 { r.held = PLAY[r.r.n(20) as usize]; r.more = [4, 8, 16, 24, 40, 60][r.r.n(6) as usize]; if r.r.n(80) == 0 { r.held = [8, 4, 0][r.r.n(3) as usize]; r.more = 3 } }
            r.more -= 1; r.held };
        r.nes.pad[0] = p;
        Input { a: p & 1 != 0, b: p & 2 != 0, select: p & 4 != 0, start: p & 8 != 0, up: p & 16 != 0, down: p & 32 != 0, left: p & 64 != 0, right: p & 128 != 0 }
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let seed: u64 = a[1].parse().unwrap();
    let secs: f32 = a[2].parse().unwrap();
    let only: Option<usize> = a.get(3).and_then(|x| x.parse().ok());
    let rom = std::fs::read("rom/digger.nes").unwrap();
    std::panic::set_hook(Box::new(|i| if i.payload().downcast_ref::<u8>().is_none() { eprintln!("{i} {}", std::backtrace::Backtrace::force_capture()) }));
    let t = Instant::now();
    let mut r = Rng(seed * 7919 + 12345); for _ in 0..9 { r.n(5); }
    let (mut n, mut pics, mut bad) = (0, 0, 0);
    let mut seen: BTreeMap<u16, u32> = BTreeMap::new();
    let mut cov = vec![0u8; 0];
    let mut inv: BTreeMap<Key, Vec<u8>> = BTreeMap::new();
    while t.elapsed().as_secs_f32() < secs {
        let cave = only.unwrap_or_else(|| (seed as usize * 3 + n) % 10);
        let nes = Nes::new(&rom);
        let run = Rc::new(RefCell::new(Run { nes, r: Rng((seed << 20) + n as u64 * 104729 + 77), f: 0, end: [2500, 5000, 9000][r.n(3) as usize], cave, phase: 0, held: 0, more: 0, god: r.n(4) as u8, spot: None, bad: None, pics: 0, seen: BTreeMap::new(), inv: BTreeMap::new(), before: vec![] }));
        let h = H(run.clone());
        let e = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut g: Box<Game> = Box::new(Game::new(Box::new(h)));
            if n % 2 == 0 { g.screen.keep_old() }
            digger_game::run(&mut g);
        }));
        let q = run.borrow();
        if e.err().and_then(|x| x.downcast_ref::<u8>().copied()) != Some(1) { bad += 1; if bad > 40 { break } if bad < 5 { if let Ok(_) = std::env::var("CALLS") { println!("{}", q.nes.calls.iter().map(|c| format!("{}:{:04x}>{}:{:04x}", c.0 >> 15, c.0 & 0x7fff | 0x8000, c.1 >> 15, c.1 & 0x7fff | 0x8000)).collect::<Vec<_>>().join(" ")) } println!("start {n} at {cave}: cav {:x} pic {} st {:x}{:02x} fl {:x} act {:x}/{:x} step {:x}/{:x} {}", q.nes.ram[7], q.f, q.nes.ram[1], q.nes.ram[0], q.nes.ram[3], q.nes.ram[0x50], q.nes.ram[0x51], q.nes.ram[0x52], q.nes.ram[0x53], q.bad.clone().unwrap_or("Rust stopped".into())) } }
        for (k, v) in &q.seen { *seen.entry(*k).or_insert(0) += v }
        if cov.is_empty() { cov = q.nes.cov.clone() } else { for i in 0..cov.len() { cov[i] |= q.nes.cov[i] } }
        for (k, v) in &q.inv { inv.entry(*k).or_insert_with(|| v.clone()); }
        pics += q.pics; n += 1;
    }
    std::fs::write(format!("cov/check{seed}.bin"), &cov).ok();
    let mut o = vec![];
    for (k, v) in &inv { o.extend_from_slice(&[k.0, k.1, k.2 as u8, (k.2 >> 8) as u8, k.3, k.4, k.5, 0]); o.extend_from_slice(v) }
    std::fs::write(format!("cov/inv{seed}.bin"), &o).ok();
    println!("figures {}", inv.len());
    println!("seed {seed}: starts {n}, pictures {pics}, different {bad}, places {:x?}", seen.keys().collect::<Vec<_>>());
}

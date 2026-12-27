mod states;
use digger_look::cave::Cave;
fn main() {
    if std::env::args().nth(1).as_deref() == Some("tap") { return tap() }
    let a: Vec<String> = std::env::args().collect();
    if a[1] == "play" { play(&a) }
    if a[1] == "states" { digger_game::play(Box::new(states::H(Default::default(), View::new()))) }
    if a[1] == "cave" { // the whole cave: number, map file (w, h, bytes), out
        let m = std::fs::read(&a[3]).unwrap();
        let (w, h) = (m[0] as i32, m[1] as i32);
        let t = std::time::Instant::now();
        let mut c = Cave::load(a[2].parse().unwrap(), w, h, &mut digger_look::figures::Figures::load());
        println!("load {:?}", t.elapsed());
        c.follow(&m[2..]);
        let t = std::time::Instant::now();
        let mut o = vec![0u8; (w * h * 64 * 64 * 3) as usize];
        for y in 0..h { for x in 0..w { let b = c.block(x, y).to_vec(); for j in 0..64 { for i in 0..64 { let p = ((y * 64 + j) * w * 64 + x * 64 + i) as usize * 3; let v = b[(j * 64 + i) as usize]; o[p] = (v >> 16) as u8; o[p + 1] = (v >> 8) as u8; o[p + 2] = v as u8 } } } }
        println!("paint {:?} for {} blocks", t.elapsed(), w * h);
        std::fs::write(&a[4], o).unwrap();
    }
}
use digger_game::{Figure, Host, Input, Screen, Sound};
use digger_look::view::{Moment, View};
use std::{cell::RefCell, rc::Rc};
#[derive(Default)]
pub struct Job { cave: usize, spot: Option<(i32, i32)>, script: Vec<(usize, String)>, shots: Vec<usize>, f: usize, phase: u8, started: usize, time: u128, longest: u128, n: u32, pads: String, crops: Vec<(String, (i32, i32))>, god: bool }
struct H(Rc<RefCell<Job>>, View);
impl Host for H {
    fn view(&self) -> Option<(i32, i32)> { Some((384, 216)) }
    fn look(&mut self, ram: &mut [u8; 0x800]) {
        let mut j = self.0.borrow_mut();
        let p = ram[0] as u16 | (ram[1] as u16) << 8;
        if j.phase == 0 && matches!(p, 0x8394 | 0x8400 | 0x8418) { ram[7] = if j.cave == 8 { 0xf1 } else { j.cave as u8 }; ram[0] = 0x21; ram[1] = 0x83; ram[3] = 1; if j.cave > 8 { ram[3] = 0; ram[0x50] = 0; ram[0x56] = 0 } j.phase = 1; return }
        if j.phase == 1 && p != 0x8321 { j.phase = 2; j.started = j.f; if let Some((x, y)) = j.spot { let (w, h) = (ram[0x3e] as i32, (ram[0x38] as i32 | (ram[0x39] as i32) << 8) / ram[0x3e].max(1) as i32); let (cx, cy) = ((x - 128).clamp(0, w * 32 - 256), (y - 88).clamp(0, h * 32 - 176)); let jump = std::env::var("SLIDE").is_err(); for (a, v) in [(0x4c, x), (0x4d, x >> 8), (0x4e, y), (0x4f, y >> 8), (0x1c, cx), (0x1d, cx >> 8), (0x1e, cy), (0x1f, cy >> 8)] { if jump || a > 0x40 { ram[a] = v as u8 } } } }
        if j.phase == 2 && std::env::var("TAKE").is_ok() && (j.f - j.started) % 40 == 39 { let t = ((j.f - j.started) / 40 % 4 + 1) as u32; digger_look::view::take(ram, t); println!("asked {t} has {}", ram[0x181] + 1) }
        if j.phase == 2 { if let Ok(v) = std::env::var("POKE") { for q in v.split(' ') { let w: Vec<u32> = q.split(|c| c == ':' || c == '=').map(|h| u32::from_str_radix(h, 16).unwrap()).collect(); if w[0] as usize == j.f - j.started { ram[w[1] as usize] = w[2] as u8 } } } }
        if j.phase == 2 && std::env::var("LADDER").is_ok() && ram[0x17e] == 4 && j.shots.len() < 5 { let n = j.f - j.started; println!("ladder {n}"); j.shots = vec![n + 12, n + 40, n + 90, n + 150, n + 200]; j.script.push((n + 5, String::new())); j.script.push((n + 50, "d".into())); j.script.push((n + 130, "u".into())); let q: Vec<_> = j.script.drain(..).collect(); j.script = q.iter().filter(|a| a.0 <= n).cloned().chain([(n + 5, String::new()), (n + 45, "r".into()), (n + 52, "d".into()), (n + 130, "u".into())]).collect(); }
        if j.phase == 2 { if let Some(q) = std::env::var("GIVE").ok().and_then(|v| v.parse::<u8>().ok()) { for a in 0x17e..=0x180 { ram[a] = 5 } ram[0x181] = q } }
        if j.phase == 2 && j.god { ram[0x0a] = 0x12; ram[0x0b] = 0; ram[3] &= !1 }
    }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        let mut j = self.0.borrow_mut();
        let hunt = std::env::var("HUNT").is_ok();
        let t = std::time::Instant::now();
        self.1.show(&Moment { ram, screen, placed });
        let u = t.elapsed().as_micros(); if j.phase == 2 { j.time += u; j.longest = j.longest.max(u); j.n += 1 }
        if hunt && j.phase == 2 && j.f - j.started > 60 { // one picture of everything that appears, new and old
            let (cx, cy) = (ram[0x1c] as i32 | (ram[0x1d] as i32) << 8, ram[0x1e] as i32 | (ram[0x1f] as i32) << 8);
            let (vx, vy) = (self.1.seen.0 / 2, self.1.seen.1 / 2);
            for f in placed { let id = (f.kind as usize) << 16 | f.table as usize; if f.kind == 0 || j.pads.contains(&format!("{id:x} ")) { continue }
                let (x, y) = ((cx - vx + f.x as i32) * 2, (cy - vy + f.y as i32) * 2); if x < 40 || y < 90 || x > 640 || y > 380 { continue }
                let n = format!("v/h/{id:05x}_{}", ram[7]); j.pads += &format!("{id:x} "); if std::path::Path::new(&n).exists() { continue }
                let (x0, y0) = ((x - 80).clamp(0, 768 - 192) & !1, (y - 60).clamp(0, 432 - 144) & !1); let mut o = vec![];
                for yy in 0..72 { for xx in 0..96 { let c = self.1.picture[((y0 + yy * 2) * 768 + x0 + xx * 2) as usize]; o.extend([(c >> 16) as u8, (c >> 8) as u8, c as u8]) } }
                std::fs::write(&n, o).unwrap(); j.crops.push((n, (x0 / 2 + vx - cx, y0 / 2 + vy - cy))); }
        }
        if j.phase == 2 && j.shots.contains(&(j.f - j.started)) {
            let o: Vec<u8> = self.1.picture.iter().flat_map(|c| [(c >> 16) as u8, (c >> 8) as u8, *c as u8]).collect();
            std::fs::write(format!("v/s{}.raw", j.f - j.started), o).unwrap();
            std::fs::write(format!("v/s{}.ram", j.f - j.started), ram).unwrap(); if std::env::var("COL").is_ok() { println!("colours {:02x?}", &screen.colours[..32]); }
        }
    }
    fn show(&mut self, scr: &mut Screen, snd: &mut Sound) -> Input {
        snd.orders.clear();
        let mut j = self.0.borrow_mut();
        if scr.old.is_none() { scr.keep_old() }
        if j.phase == 2 && j.shots.contains(&(j.f - j.started)) { std::fs::write(format!("v/s{}.old", j.f - j.started), scr.old.as_ref().unwrap()).unwrap() }
        for (n, (x, y)) in std::mem::take(&mut j.crops) { let o = scr.old.as_ref().unwrap(); let mut q = vec![]; for b in 0..72 { for a in 0..96 { let (u, v) = (x + a, y + b); q.push(if (0..256).contains(&u) && (0..240).contains(&v) { o[(v * 256 + u) as usize] } else { 13 }) } } std::fs::write(n + ".old", q).unwrap(); }
        j.f += 1;
        if j.phase == 2 && j.f - j.started > *j.shots.iter().max().unwrap() { println!("pictures {} average {} us longest {} us", j.n, j.time / j.n as u128, j.longest); std::process::exit(0) }
        if j.phase == 0 { return Input { start: j.f > 200 && j.f % 50 < 4, ..Default::default() } }
        if j.phase < 2 { return Input::default() }
        let now = j.f - j.started;
        let mut s = String::new(); for (f, k) in &j.script { if now >= *f { s = k.clone() } }
        let h = |c: char| s.contains(c);
        Input { a: h('a') && now % 30 < 15, b: h('b') && now % 30 < 15, select: h('s') && now % 20 < 4, start: h('t'), up: h('u'), down: h('d'), left: h('l'), right: h('r') }
    }
}
pub fn play(a: &[String]) { // play CAVE x,y|- "0:r 100:ra 200:l" 50,100,150
    let spot = a[3].split_once(',').map(|(x, y)| (x.parse().unwrap(), y.parse().unwrap()));
    let script = a[4].split(' ').filter_map(|s| s.split_once(':')).map(|(f, k)| (f.parse().unwrap(), k.to_string())).collect();
    let shots = a[5].split(',').map(|x| x.parse().unwrap()).collect();
    let j = Rc::new(RefCell::new(Job { cave: a[2].parse().unwrap(), spot, script, shots, god: true, ..Default::default() }));
    digger_game::play(Box::new(H(j, View::new())))
}

/// picture 1500 with a tap on start once a second, in the dots of the game: for the comparison with the app
struct Tap(View, Vec<u32>, usize, digger_game::Synth, f64);
impl Host for Tap {
    fn view(&self) -> Option<(i32, i32)> { Some((384, 216)) }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) { self.0.show(&Moment { ram, screen, placed }); self.0.small(&mut self.1) }
    fn show(&mut self, _: &mut Screen, snd: &mut Sound) -> Input {
        for v in snd.orders.drain(..) { self.3.order(v) } for _ in 0..960 { self.4 += self.3.sample().abs() as f64 }
        self.2 += 1;
        if self.2 == 1500 { let mut o = b"P6 384 216 255\n".to_vec(); self.1.resize(384 * 216, 0); for c in &self.1 { o.extend([(c >> 16) as u8, (c >> 8) as u8, *c as u8]) } std::fs::write("adl/t1500.ppm", o).unwrap(); println!("loudness {}", self.4 / 1500.0 / 960.0 * 32000.0); std::process::exit(0) }
        Input { start: self.2 % 60 < 3, ..Default::default() }
    }
}
pub fn tap() { digger_game::play(Box::new(Tap(View::new(), vec![], 0, digger_game::Synth::new(48000.0), 0.0))) }

//! bench STAGE PICTURES SCRIPT OUT EVERY [pokes]: goes to a stage, plays the script (r60 ra20 l10 .30 = buttons and pictures),
//! writes every n-th picture as raw RGB (new 384x216; old 256x240 beside it with a leading "old" in OUT). pokes: 345=12,36a=3 once at the start
use sw_game::{Game, Host, Input, Screen, Sound};
use std::io::Write;
struct B { f: u32, stage: usize, phase: u8, at: u32, script: Vec<(u8, u32)>, out: std::fs::File, every: u32, n: u32, pokes: Vec<(usize, u8)>, scroll: i64, old: bool, ram: Vec<u8>, nmi: u16, t: std::time::Instant, info: bool }
const TV: [u32; 64] = [0x626262, 0x001fb2, 0x2404c8, 0x5200b2, 0x730076, 0x800024, 0x730b00, 0x522800, 0x244400, 0x005700, 0x005c00, 0x005324, 0x003c76, 0, 0, 0, 0xababab, 0x0d57ff, 0x4b30ff, 0x8a13ff, 0xbc08d6, 0xd21269, 0xc72e00, 0x9d5400, 0x607b00, 0x209800, 0x00a300, 0x009942, 0x007db4, 0, 0, 0,
    0xffffff, 0x53aeff, 0x9085ff, 0xd365ff, 0xff57ff, 0xff5dcf, 0xff7757, 0xfa9e00, 0xbdc700, 0x7ae700, 0x43f611, 0x26ef7e, 0x2cd5f6, 0x4e4e4e, 0, 0, 0xffffff, 0xb6e1ff, 0xced1ff, 0xe9c3ff, 0xffbcff, 0xffbdf4, 0xffc6c3, 0xffd59a, 0xe9e681, 0xcef481, 0xb6fb9a, 0xa9fac3, 0xa9f0f4, 0xb8b8b8, 0, 0];
impl Host for B {
    fn look(&mut self, ram: &mut [u8; 0x800], card: &mut [u8; 0x2000]) {
        if std::env::var("PASSIVE").is_ok() { self.nmi = u16::from_le_bytes([ram[0x318], ram[0x319]]); self.ram = ram[..].to_vec(); return }
        if self.phase == 0 && ram[0x31c] == 1 && ram[0x1a] > 30 { if self.stage == 0 { self.phase = 2 } else { ram[0x494] = 0x43; self.phase = 1 } }
        else if self.phase == 1 && ram[0x300] == 6 { ram[0x300] = self.stage as u8; self.phase = 2; self.at = self.f }
        let nmi = u16::from_le_bytes([ram[0x318], ram[0x319]]);
        if self.phase == 2 && self.f > self.at + 120 && (nmi == 0x8460 || nmi == 0xa1c4 || self.stage >= 200) { self.phase = 3; self.at = self.f; for (a, v) in &self.pokes { if *a < 0x2000 { ram[*a] = *v } else { card[a - 0x6000] = *v } } }
        if self.phase == 3 && !self.info { ram[0x729] = 0x40 }
        if self.phase == 3 && std::env::var("HERO").is_ok() && self.f % 20 == 0 { eprintln!("hero {} {}", ram[0x345] as u32 | (ram[0x36a] as u32) << 8, ram[0x423] as u32 | (ram[0x448] as u32) << 8) }
        if self.phase == 3 && std::env::var("FLAGS").is_ok() { for i in 0..36 { let k = card[0x1ac8 + i]; if k != 0 && card[0x1aa3 + i] & 0x30 == 0x30 { println!("level {} type {} number {}", ram[0x31c], k, if i == 0 { 0 } else if i < 16 { 1 } else { 16 }) } } }
        self.nmi = nmi;
        self.ram = ram[..].to_vec();
    }
    fn show(&mut self, s: &mut Screen, _: &mut Sound) -> Input {
        self.f += 1;
        if let Ok(e) = std::env::var("SURVEY") {
            let e: u32 = e.parse().unwrap();
            if self.f % e == 0 {
                if let Ok(d) = std::env::var("DUMP") { let mut v = s.map.to_vec(); v.extend(s.colours); v.extend(s.figures); v.extend([s.settings, s.shown]); v.extend(s.tiles); v.push(s.choice); for l in s.lines { v.extend([l.0 as u8, (l.0 >> 8) as u8, l.1, l.2, l.3]) } v.extend(&self.ram); std::fs::write(format!("{d}/{:06}.bin", self.f), v).unwrap() }
                let mut o = Vec::new();
                if std::env::var("NEW").is_ok() { if s.wide.is_empty() { s.wide.resize(384 * 216, 0) } for c in &s.wide { o.extend(&c.to_be_bytes()[1..]) } } else {
                for c in s.old.as_ref().unwrap().iter() { o.extend(&TV[*c as usize & 63].to_be_bytes()[1..]) } }
                self.out.write_all(&o).unwrap();
                println!("{} {:04x} {} {}", self.f, self.nmi, self.ram[0x300], self.ram[0x31c]);
            }
            if self.f >= self.n { std::process::exit(0) }
        }
        let mut p = 0;
        if self.phase < 3 { if std::env::var("PASSIVE").as_deref() != Ok("2") && self.f % 40 < 3 && self.f > 60 && (self.phase == 0 || self.nmi != 0x8460) { p = 8 } }
        else {
            let k = self.f - self.at - 1;
            if k % self.every == 0 && std::env::var("SURVEY").is_err() {
                let mut o = Vec::new();
                if self.old { for c in s.old.as_ref().unwrap().iter() { o.extend(&TV[*c as usize & 63].to_be_bytes()[1..]) } }
                if s.wide.is_empty() { s.wide.resize(384 * 216, 0) }
                for c in &s.wide { o.extend(&c.to_be_bytes()[1..]) }
                self.out.write_all(&o).unwrap();
            }
            if k >= self.n { eprintln!("stage {} level {} us/picture {}", self.ram[0x300], self.ram[0x31c], self.t.elapsed().as_micros() as u32 / self.f.max(1)); std::process::exit(0) }
            let mut t = k;
            for (b, n) in &self.script { if t < *n { p = *b; break } t -= n }
        }
        Input { a: p & 1 != 0, b: p & 2 != 0, select: p & 4 != 0, start: p & 8 != 0, up: p & 16 != 0, down: p & 32 != 0, left: p & 64 != 0, right: p & 128 != 0 }
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let script = a[3].split(' ').filter(|x| !x.is_empty()).map(|w| { let i = w.find(|c: char| c.is_ascii_digit()).unwrap(); (w[..i].chars().map(|c| match c { 'a' => 1, 'b' => 2, 'e' => 4, 's' => 8, 'u' => 16, 'd' => 32, 'l' => 64, 'r' => 128, _ => 0 }).sum(), w[i..].parse().unwrap()) }).collect();
    let pokes = a.get(6).map(|p| p.split(',').filter(|x| !x.is_empty()).map(|q| { let (x, y) = q.split_once('=').unwrap(); (usize::from_str_radix(x, 16).unwrap(), u8::from_str_radix(y, 16).unwrap()) }).collect()).unwrap_or_default();
    let old = a[4].contains("old");
    let b = B { f: 0, stage: a[1].parse().unwrap(), phase: 0, at: 0, script, out: std::fs::File::create(&a[4]).unwrap(), every: a[5].parse().unwrap(), n: a[2].parse().unwrap(), pokes, scroll: 0, old, ram: vec![], nmi: 0, t: std::time::Instant::now(), info: false };
    let mut g = Box::new(Game::new(Box::new(b)));
    if old { g.screen.keep_old() }
    g.wide = Some(Box::new(sw_game::inside::Wide::new()));
    sw_game::inside::reset(&mut g);
}

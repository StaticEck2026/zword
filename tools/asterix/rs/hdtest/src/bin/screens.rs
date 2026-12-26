//! Shows what the game does outside of the rounds: screens JOB OUT EVERY PICTURES [french] [classic]
//! JOB: title, menu, card0..card7, map0.P..map7.P, over, points, ending. OUT gets "number, state, wide?, 320x180 dots" for every EVERYth picture.
#[path = "../../../android/src/memory.rs"]
mod memory;
use asterix_game::{inside, Game, Host, Input, Screen, Sound, MOST};
use std::io::Write;
struct T { job: String, every: u32, left: u32, n: u32, stage: u32, french: bool, classic: bool, state: u8, out: std::io::BufWriter<std::fs::File>, last: (u8, usize), slow: u128, at: std::time::Instant, keys: Vec<(u32, u8)> }
impl Host for T {
    fn look(&mut self, m: &mut [u8; 0x2000]) {
        self.slow = self.slow.max(self.at.elapsed().as_micros());
        if self.stage == 0 && (matches!(self.job.as_str(), "title" | "menu")) { self.stage = 1; self.n = 0 }
        if self.stage == 0 && m[0x60] == 3 {
            self.stage = 1; self.n = 0;
            if self.french { m[0xb8] = 1 }
            let j = self.job.clone();
            if let Some(w) = j.strip_prefix("card") { m[0x90] = w.parse().unwrap(); m[0x91] = 0; m[0x60] = 4 }
            else if let Some(w) = j.strip_prefix("map") { let (w, p) = w.split_once('.').unwrap(); m[0x90] = w.parse().unwrap(); m[0x91] = 0; m[0x87] = p.parse().unwrap(); m[0x60] = 8; m[0x8f] = 3 }
            else if j == "over" { m[0x8f] = 1; m[0x60] = 10 } else if j == "points" { m[0x8f] = 3; m[0x60] = 16 }
            else if j == "ending" { m[0x90] = 7; m[0x91] = 2; m[0x60] = 12 } else { panic!("which?") }
        }
        self.state = m[0x60];
    }
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        if self.stage > 0 {
            static FILE: std::sync::OnceLock<Option<std::fs::File>> = std::sync::OnceLock::new();
            if let Some(mut f) = FILE.get_or_init(|| std::env::var("ORDERS").ok().map(|n| std::fs::File::create(n).unwrap())).as_ref() { f.write_all(&(sound.orders.len() as u32).to_le_bytes()).unwrap(); f.write_all(&sound.orders).unwrap() }
        }
        sound.orders.clear();
        let mut p = Box::new([0u8; MOST]);
        let mut held = 0;
        if self.stage == 0 { self.n += 1; if self.n % 60 < 4 { held = 16 } }
        else {
            let size = if self.classic { screen.draw((&mut p[..256 * 192]).try_into().unwrap()); (256, 192) } else { if std::env::args().any(|a| a == "deep") { screen.paint_deep(&mut p) } else { screen.paint(&mut p) } };
            if (self.state, size.0) != self.last { println!("{}: state {:02x} {}", self.n, self.state, size.0); self.last = (self.state, size.0) }
            if self.n % self.every == 0 {
                let mut f = vec![0u8; 320 * 180];
                if size.0 == 320 { f.copy_from_slice(&p[..320 * 180]) } else { for y in 0..180 { f[y * 320 + 32..y * 320 + 288].copy_from_slice(&p[(y + 6) * 256..(y + 7) * 256]) } }
                self.out.write_all(&self.n.to_le_bytes()).unwrap(); self.out.write_all(&[self.state, (size.0 == 320) as u8]).unwrap(); self.out.write_all(&f).unwrap();
            }
            held = self.keys.iter().filter(|k| (k.0..k.0 + 4).contains(&self.n)).fold(0, |h, k| h | k.1);
            if self.n == 5 { self.slow = 0 }
            self.n += 1; self.left -= 1;
            if self.left == 0 { self.out.flush().unwrap(); println!("slowest {} us, memory {:.1} MB", self.slow, memory::used() as f64 / 1048576.0); std::process::exit(0) }
        }
        self.at = std::time::Instant::now();
        let on = |i: u8| held >> i & 1 != 0;
        Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: false, restart: false }
    }
    fn dice(&mut self) -> u8 { (self.n.wrapping_mul(2654435761) >> 11) as u8 & 0x7f }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let has = |s: &str| a.iter().any(|q| q == s);
    let keys = a.iter().filter_map(|q| q.strip_prefix("key:")).map(|q| { let (n, k) = q.split_once(':').unwrap(); (n.parse().unwrap(), k.parse().unwrap()) }).collect();
    let t = T { job: a[1].clone(), every: a[3].parse().unwrap(), left: a[4].parse().unwrap(), n: 0, stage: 0, french: has("french"), classic: has("classic"), state: 0, out: std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap()), last: (255, 0), slow: 0, at: std::time::Instant::now(), keys };
    std::thread::Builder::new().stack_size(64 << 20).spawn(move || {
        let mut g = Game::new(Box::new(t));
        g.fixes = true; g.screen.all_figures = true; g.wide = Some(Box::new(inside::Wide::new()));
        inside::reset(&mut g);
    }).unwrap().join().unwrap();
}

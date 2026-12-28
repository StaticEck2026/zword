//! Plays the game with the new picture and keeps pictures: bench W OUT "0:s 100:ra" 100,200 [POKE frame:addr=v ...]; keys: u d l r a b s(tart) e(lect), capitals tap
use blades_look::{view::{Moment, View}, Figure, Host, Input, Screen, Sound};
struct H { v: View, f: usize, script: Vec<(usize, String)>, shots: Vec<usize>, out: String, poke: Vec<(usize, usize, u8)>, time: u128, worst: u128, scenes: Vec<(u8, u8, u8)>, film: Vec<(usize, usize, usize, String, Vec<u8>)> }
impl Host for H {
    fn look(&mut self, ram: &mut [u8; 0x800]) { for (f, a, v) in &self.poke { if *f == self.f { ram[*a] = *v } } if std::env::var("CALLS").is_ok() && ram[0x36] >= 0x80 && self.f % 32 == 0 { println!("call {:x} at {}", ram[0x36], self.f) } let k = (ram[0x18], ram[0x30], ram[0x31]); if self.scenes.last() != Some(&k) { self.scenes.push(k); if std::env::var("SCENES").is_ok() { println!("{} {:x} {:x} {:x}", self.f, k.0, k.1, k.2) } } }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        if std::env::var("TRACE").is_ok() { use std::io::Write; let mut o = std::io::stdout().lock(); let mut b = (self.f as u32).to_le_bytes().to_vec(); b.extend(ram.iter()); b.push(placed.len() as u8); for p in placed { b.extend([p.kind, p.slot, p.id, p.look]); b.extend(p.x.to_le_bytes()); b.extend(p.y.to_le_bytes()) } o.write_all(&b).unwrap() }
        let t = std::time::Instant::now();
        // CROP=dir: what each new movement looks like in the match, 72 by 56 dots every 6th picture
        let was = self.v.moves.begun;
        self.v.show(&Moment { ram, screen, placed });
        if std::env::var("MOVES").is_ok() { for k in 0..20 { if self.v.moves.begun[k] != was[k] { let (w, c) = (self.v.moves.who, self.v.corner); let p = self.v.moves.place(w); println!("move {} {} {:x} {} {} {}", self.f, k + 1, ram[0x30], w, p.0 - c.0, p.1 - c.1); if let Ok(d) = std::env::var("CROP") { if self.v.moves.begun[k] <= 40 && self.v.moves.begun[k] % if self.v.moves.begun[k] > 4 { 9 } else { 1 } == 0 { self.film.push((k, self.v.moves.who, self.f, format!("{}/{:02}_{:05}.raw", d, k + 1, self.f), vec![])) } } } } }
        let (vx, vy) = self.v.corner; let (f, w, h) = (self.f, self.v.wide, self.v.high);
        for (_, i, t, name, o) in &mut self.film { if (f - *t) % 6 == 0 && f - *t < 84 { let p = self.v.moves.place(*i); for y in -40..16 { for x in -36..36 { let (a, b) = (p.0 - vx + x, p.1 - vy + y); let c = if a >= 0 && b >= 0 && a < w && b < h { self.v.picture[(b * w + a) as usize] } else { 0 }; o.extend([(c >> 16) as u8, (c >> 8) as u8, c as u8]) } } } if f - *t == 84 { std::fs::write(&name, &o).unwrap() } }
        let u = t.elapsed().as_micros(); self.time += u; self.worst = self.worst.max(u);
        if self.shots.contains(&self.f) {
            if std::env::var("SCENES").is_ok() { println!("shot {} scene {:x} {:x} {:x} step {:x} 32:{:x} shown {:x} colours {:x?} placed {:?}", self.f, ram[0x18], ram[0x30], ram[0x31], ram[0x67], ram[0x32], screen.shown, screen.colours, placed.iter().filter(|f| f.kind == 1).map(|f| (f.id, f.x, f.y)).collect::<Vec<_>>()) }
            let mut o = format!("P6 {} {} 255\n", self.v.wide, self.v.high).into_bytes();
            o.extend(self.v.picture.iter().flat_map(|c| [(c >> 16) as u8, (c >> 8) as u8, *c as u8]));
            std::fs::write(format!("{}{}.ppm", self.out, self.f), o).unwrap();
        }
    }
    fn show(&mut self, s: &mut Screen, snd: &mut Sound) -> [Input; 2] {
        snd.orders.clear(); snd.voice = None;
        if s.old.is_none() { s.keep_old() }
        self.f += 1;
        if self.f > *self.shots.iter().max().unwrap() { println!("average {} us, longest {} us", self.time / self.f as u128, self.worst); std::process::exit(0) }
        let mut k = String::new(); for (f, s) in &self.script { if self.f >= *f { k = s.clone() } }
        // K=n: any keys, from the match on
        if let (Ok(n), true) = (std::env::var("K").map(|n| n.parse::<u64>().unwrap()), self.f > 2300) {
            let mut r = ((self.f / 23) as u64 * 7919 + n * 104729 + 13).wrapping_mul(0x9E37_79B9_7F4A_7C15); r ^= r >> 29; r = r.wrapping_mul(0xBF58_476D_1CE4_E5B9); r ^= r >> 32;
            k = String::new(); for (i, c) in "udlrABAB".chars().enumerate() { if r >> (i * 5) & 7 < 3 { k.push(c) } }
        }
        let tap = self.f % 16 < 4;
        let h = |c: char| k.contains(c) || tap && k.contains(c.to_ascii_uppercase());
        [Input { up: h('u'), down: h('d'), left: h('l'), right: h('r'), a: h('a'), b: h('b'), start: h('s'), select: h('e') }, if std::env::var("TWO").is_ok() { Input { left: h('u'), right: h('b'), up: h('l'), down: h('d'), a: h('r'), b: h('a'), ..Default::default() } } else { Input::default() }]
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let mut v = View::new(); { let q: Vec<i32> = a[1].split('x').map(|n| n.parse().unwrap()).collect(); v.wide = q[0]; if q.len() > 1 { v.high = q[1] } }
    let script = a[3].split(' ').filter_map(|s| s.split_once(':')).map(|(f, k)| (f.parse().unwrap(), k.to_string())).collect();
    let shots = a[4].split(',').map(|x| x.parse().unwrap()).collect();
    let poke = a[5..].iter().map(|p| { let q: Vec<&str> = p.split([':', '=']).collect(); (q[0].parse().unwrap(), usize::from_str_radix(q[1], 16).unwrap(), u8::from_str_radix(q[2], 16).unwrap()) }).collect();
    blades_look::play(Box::new(H { v, f: 0, script, shots, out: a[2].clone(), poke, time: 0, worst: 0, scenes: vec![], film: vec![] }))
}

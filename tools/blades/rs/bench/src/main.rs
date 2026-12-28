//! Plays the game with the new picture and keeps pictures: bench W OUT "0:s 100:ra" 100,200 [POKE frame:addr=v ...]; keys: u d l r a b s(tart) e(lect), capitals tap
use blades_look::{view::{Moment, View}, Figure, Host, Input, Screen, Sound};
struct H { ram: Vec<u8>,  v: View, f: usize, script: Vec<(usize, String)>, shots: Vec<usize>, out: String, poke: Vec<(usize, usize, u8)>, time: u128, worst: u128, scenes: Vec<(u8, u8, u8)>, film: Vec<(usize, usize, usize, String, Vec<u8>)> }
impl Host for H {
    fn look(&mut self, ram: &mut [u8; 0x800]) { self.ram.copy_from_slice(&ram[..]); for (f, a, v) in &self.poke { if *f == self.f { ram[*a] = *v } } if std::env::var("CALLS").is_ok() && ram[0x36] >= 0x80 && self.f % 32 == 0 { println!("call {:x} at {}", ram[0x36], self.f) } let k = (ram[0x18], ram[0x30], ram[0x31]); if self.scenes.last() != Some(&k) { self.scenes.push(k); if std::env::var("SCENES").is_ok() { println!("{} {:x} {:x} {:x}", self.f, k.0, k.1, k.2) } } }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        if std::env::var("TRACE").is_ok() { use std::io::Write; let mut o = std::io::stdout().lock(); let mut b = (self.f as u32).to_le_bytes().to_vec(); b.extend(ram.iter()); b.push(placed.len() as u8); for p in placed { b.extend([p.kind, p.slot, p.id, p.look]); b.extend(p.x.to_le_bytes()); b.extend(p.y.to_le_bytes()) } o.write_all(&b).unwrap() }
        let t = std::time::Instant::now();
        // CROP=dir: what each new movement looks like in the match, 72 by 56 dots every 6th picture
        let was = self.v.moves.begun;
        self.v.show(&Moment { ram, screen, placed });
        if std::env::var("MOVES").is_ok() { for k in 0..23 { if self.v.moves.begun[k] != was[k] { let (w, c) = (self.v.moves.who, self.v.corner); let p = self.v.moves.place(w); println!("move {} {} {:x} {} {} {}", self.f, k + 1, ram[0x30], w, p.0 - c.0, p.1 - c.1); if let Ok(d) = std::env::var("CROP") { if self.v.moves.begun[k] <= 40 && self.v.moves.begun[k] % if self.v.moves.begun[k] > 4 { 9 } else { 1 } == 0 { self.film.push((k, self.v.moves.who, self.f, format!("{}/{:02}_{:05}.raw", d, k + 1, self.f), vec![])) } } } } }
        let (vx, vy) = self.v.corner; let (f, w, h) = (self.f, self.v.wide, self.v.high);
        for (_, i, t, name, o) in &mut self.film { if (f - *t) % 6 == 0 && f - *t < 84 { let p = self.v.moves.place(*i); for y in -40..16 { for x in -36..36 { let (a, b) = (p.0 - vx + x, p.1 - vy + y); let c = if a >= 0 && b >= 0 && a < w && b < h { self.v.picture[(b * w + a) as usize] } else { 0 }; o.extend([(c >> 16) as u8, (c >> 8) as u8, c as u8]) } } } if f - *t == 84 { std::fs::write(&name, &o).unwrap() } }
        // NEAR=n: 64 by 56 dots round one man in every picture, for a strip
        if let (Ok(n), Some(_)) = (std::env::var("NEAR").map(|n| n.parse::<usize>().unwrap()), self.shots.iter().find(|q| **q / 1000 == self.f / 1000)) { use std::io::Write; let i = if n > 9 { ram[0x602] as usize } else { n }; let q = self.v.moves.place(i); let (cx, cy) = self.v.corner;
            let mut b = (self.f as u32).to_le_bytes().to_vec(); b.extend((q.2 as u32).to_le_bytes()); for y in -44..16 { for x in -36..36 { let (a, c) = (q.0 - cx + x, q.1 - cy + y); let v = if a >= 0 && c >= 0 && a < self.v.wide && c < self.v.high { self.v.picture[(c * self.v.wide + a) as usize] } else { 0 }; b.extend(&v.to_be_bytes()[1..]) } } std::io::stdout().write_all(&b).unwrap() }
        if std::env::var("EVEN").is_ok() && self.v.parts.on && ram[0x30] == 7 { let cam = ram[0x40] as i32 | (ram[0x41] as i32) << 8; println!("even {} {} {} {}", self.f, self.v.parts.to.0, (ram[0x3a8 + 2] as i32 | (ram[0x3b5 + 2] as i32) << 8) as f32 + ram[0x39b + 2] as f32 / 256.0, (cam + 128 - self.v.wide / 2).clamp(0, 840 - self.v.wide)) }
        let u = t.elapsed().as_micros(); self.time += u; self.worst = self.worst.max(u);
        if self.shots.contains(&self.f) {
            if std::env::var("SCENES").is_ok() { println!("shot {} scene {:x} {:x} {:x} step {:x} 32:{:x} shown {:x} colours {:x?} placed {:?}", self.f, ram[0x18], ram[0x30], ram[0x31], ram[0x67], ram[0x32], screen.shown, screen.colours, placed.iter().filter(|f| f.kind == 1).map(|f| (f.id, f.x, f.y)).collect::<Vec<_>>()) }
            // Z=n: put together from its parts with n dots for each, for this picture (and with HALF also for the time between)
            if let Some(z) = std::env::var("Z").ok().map(|z| z.parse::<i32>().unwrap()) { let (w, h) = (self.v.wide * z, self.v.high * z); let mut b = vec![0u32; (w * h) as usize];
                for (a, n) in [(0.5, ".5"), (1.0, "")] { if a < 1.0 && std::env::var("HALF").is_err() { continue }
                    if self.v.parts.on { self.v.parts.flat(&mut b, self.v.wide, self.v.high, z, a) } else { for y in 0..h { for x in 0..w { b[(y * w + x) as usize] = self.v.picture[(y / z * self.v.wide + x / z) as usize] } } }
                    if self.out == "-" { use std::io::Write; let o: Vec<u8> = b.iter().flat_map(|c| [(c >> 16) as u8, (c >> 8) as u8, *c as u8]).collect(); std::io::stdout().write_all(&o).unwrap(); continue } // for a film
                    let mut o = format!("P6 {} {} 255\n", w, h).into_bytes(); o.extend(b.iter().flat_map(|c| [(c >> 16) as u8, (c >> 8) as u8, *c as u8])); std::fs::write(format!("{}{}{}.ppm", self.out, self.f, n), o).unwrap() }
                return }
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
        // BOT=1: a simple player: after the puck, then to the other goal and shoot
        if std::env::var("BOT").is_ok() && self.f > 2300 {
            let r = &self.ram; let i = r[0x602] as usize % 10; let at = |i: usize| (r[0x3a8 + i] as i32 | (r[0x3b5 + i] as i32) << 8, r[0x3cf + i] as i32);
            let h = r[0xac] as usize; let me = at(i); let to = if h == i { at(11) } else if h < 12 { at(h) } else { (r[0x96] as i32 | (r[0x97] as i32) << 8, r[0x99] as i32) };
            let (dx, dy) = (to.0 - me.0, to.1 - me.1); k = String::new();
            if dx.abs() * 2 > dy.abs() && dx.abs() > 3 { k.push(if dx < 0 { 'l' } else { 'r' }) } if dy.abs() * 2 > dx.abs() && dy.abs() > 3 { k.push(if dy < 0 { 'u' } else { 'd' }) }
            if h == i && dx.abs() < 130 || r[0x30] == 6 || h != i && dx * dx + dy * dy < 900 && self.f % 40 < 3 { k.push('B') } if h & 1 == 1 && self.f % 50 == 0 { k.push('a') }
        }
        let tap = self.f % 16 < 4;
        let h = |c: char| k.contains(c) || tap && k.contains(c.to_ascii_uppercase());
        [Input { up: h('u'), down: h('d'), left: h('l'), right: h('r'), a: h('a'), b: h('b'), start: h('s'), select: h('e') }, if std::env::var("TWO").is_ok() { Input { left: h('u'), right: h('b'), up: h('l'), down: h('d'), a: h('r'), b: h('a'), ..Default::default() } } else { Input::default() }]
    }
}
fn main() {
    // DOLL=file: draws poses, 40 numbers each, to compare them with the drawings they were made from
    if let Ok(f) = std::env::var("DOLL") {
        use std::io::Write; let v: Vec<f32> = std::fs::read(f).unwrap().chunks(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect(); let mut d = blades_look::doll::Dolls::load(); let mut o = std::io::stdout().lock();
        let t = std::time::Instant::now(); for q in v.chunks(40) { let s = d.draw(q[..39].try_into().unwrap(), q[39] as f64, &[]); for n in [s.w, s.h, s.ox, s.oy, s.foot] { o.write_all(&n.to_le_bytes()).unwrap() } o.write_all(&s.dots).unwrap() }
        eprintln!("{} us each", t.elapsed().as_micros() as usize / (v.len() / 40)); return
    }
    let a: Vec<String> = std::env::args().collect();
    let mut v = View::new(); { let q: Vec<i32> = a[1].split('x').map(|n| n.parse().unwrap()).collect(); v.wide = q[0]; if q.len() > 1 { v.high = q[1] } }
    let script = a[3].split(' ').filter_map(|s| s.split_once(':')).map(|(f, k)| (f.parse().unwrap(), k.to_string())).collect();
    let shots = a[4].split(',').map(|x| x.parse().unwrap()).collect();
    let poke = a[5..].iter().map(|p| { let q: Vec<&str> = p.split([':', '=']).collect(); (q[0].parse().unwrap(), usize::from_str_radix(q[1], 16).unwrap(), u8::from_str_radix(q[2], 16).unwrap()) }).collect();
    blades_look::play_as(Box::new(H { ram: vec![0; 2048],  v, f: 0, script, shots, out: a[2].clone(), poke, time: 0, worst: 0, scenes: vec![], film: vec![] }), std::env::var("OLD").is_err())
}

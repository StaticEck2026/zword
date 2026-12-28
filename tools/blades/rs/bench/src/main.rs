//! Plays the game with the new picture and keeps pictures: bench W OUT "0:s 100:ra" 100,200 [POKE frame:addr=v ...]; keys: u d l r a b s(tart) e(lect), capitals tap
use blades_look::{view::{Moment, View}, Figure, Host, Input, Screen, Sound};
struct H { ram: Vec<u8>,  v: View, f: usize, script: Vec<(usize, String)>, shots: Vec<usize>, out: String, poke: Vec<(usize, usize, u8)>, time: u128, worst: u128, scenes: Vec<(u8, u8, u8)>, film: Vec<(usize, usize, usize, String, Vec<u8>)> }
thread_local!(static TOSS: std::cell::Cell<Option<f32>> = std::cell::Cell::new(None));
impl Host for H {
    fn toss(&mut self) -> Option<f32> { TOSS.take() }
    fn look(&mut self, ram: &mut [u8; 0x800]) { if std::env::var("MENU").is_ok() { thread_local!(static M: std::cell::Cell<[u8; 10]> = std::cell::Cell::new([0; 10])); let n = [ram[0x18], ram[0x60], ram[0x61], ram[0x1d], ram[0x29], ram[0x28], ram[0x2a], ram[0x2b], ram[0x7ea], ram[0x32]]; if M.get() != n { println!("m {} {:x?}", self.f, n); M.set(n) } } if std::env::var("FIGHT").is_ok() && std::env::var("CPU").is_err() && ram[0x30] == 0x10 { ram[0x1d] = 1 } if let Ok(q) = std::env::var("LAB") { lab(q.parse().unwrap(), self.f, ram) } if std::env::var("HOLD").is_ok() && ram[0x18] == 5 && ram[0x30] == 7 { let i = ram[0x602] as usize; for k in 0..12 { ram[0x437 + k] = (k == i) as u8 * ram[0x437 + i].max(1) } ram[0xac] = i as u8 } self.ram.copy_from_slice(&ram[..]); for (f, a, v) in &self.poke { if *f == self.f { ram[*a] = *v } } if std::env::var("CALLS").is_ok() && ram[0x36] >= 0x80 && self.f % 32 == 0 { println!("call {:x} at {}", ram[0x36], self.f) } let k = (ram[0x18], ram[0x30], ram[0x31]); if self.scenes.last() != Some(&k) { self.scenes.push(k); if std::env::var("SCENES").is_ok() { println!("{} {:x} {:x} {:x}", self.f, k.0, k.1, k.2) } } }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        if std::env::var("TRACE").is_ok() { use std::io::Write; let mut o = std::io::stdout().lock(); let mut b = (self.f as u32).to_le_bytes().to_vec(); b.extend(ram.iter()); b.push(placed.len() as u8); for p in placed { b.extend([p.kind, p.slot, p.id, p.look]); b.extend(p.x.to_le_bytes()); b.extend(p.y.to_le_bytes()) } o.write_all(&b).unwrap() }
        let t = std::time::Instant::now();
        // CROP=dir: what each new movement looks like in the match, 72 by 56 dots every 6th picture
        let was = self.v.moves.begun;
        if std::env::var("EV").is_ok() { thread_local!(static N: std::cell::Cell<u32> = std::cell::Cell::new(0)); while N.get() < screen.count { let e = screen.events[N.get() as usize % 8]; println!("e {} {} {} {:.0} {:.0} {:.1} {:.2} {:.2} {:.2} act {}", self.f, e.kind, e.who, e.x, e.y, e.z, e.force, e.vx, e.vy, ram[0x49f + e.who as usize] & 15); N.set(N.get() + 1) } }
        // SLICK=1: passes and shots in numbers: how long from the button to the ice, where they end
        if std::env::var("SLICK").is_ok() { if ram[0x18] == 5 && ram[0x30] == 7 { thread_local!(static S: std::cell::Cell<([u8; 12], usize, usize, usize, bool, f32, u8)> = std::cell::Cell::new(([0; 12], 0, 99, 0, false, 0.0, 0)));
            let (mut act, mut press, mut who, mut left, loose, mut top, mut kind) = S.get(); let v = (i16::from_be_bytes([ram[0x9c], ram[0x9b]]) as f32 / 256.0).hypot(i16::from_be_bytes([ram[0x9e], ram[0x9d]]) as f32 / 256.0);
            for i in 0..12 { let n = ram[0x49f + i] & 15; if n != act[i] && (n == 1 || n == 2) { press = self.f; who = i; kind = n } act[i] = n }
            let now = ram[0x54] & 0x80 != 0; if now && !loose { left = self.f; top = v } if now { top = top.max(v) }
            if !now && loose && who < 12 && self.f - left < 200 { let to = ram[0xac] as usize; println!("s {} man {} act {} wait {} flew {} v {:.1} to {} {}", self.f, who, kind, left - press, self.f - left, top, to, if to == who { "self" } else if to & 1 == who & 1 { "mate" } else { "foe" }); who = 99 }
            S.set((act, press, who, left, now, top, kind)) } return }
        if std::env::var("KEEP").is_ok() { if ram[0x18] == 5 { let k = &screen.keepers; println!("k {} {} {} {} {} {:.1} {:.1} {:.2} {:.2} {} {:x} {} {} | {} {} {} {:.1} {:.1} {} | {} {} {} {:.1} {:.1} {}", self.f, ram[0x30], ram[0x54], ram[0xac], ram[0x6c], ram[0x96] as f32 + ram[0x97] as f32 * 256.0, ram[0x99], i16::from_be_bytes([ram[0x9c], ram[0x9b]]) as f32 / 256.0, i16::from_be_bytes([ram[0x9e], ram[0x9d]]) as f32 / 256.0, ram[0xa1], ram[0x34], ram[0x7e5], ram[0x7e9],
            k[0].kind, k[0].age, k[0].side, k[0].x, k[0].y, k[0].hit, k[1].kind, k[1].age, k[1].side, k[1].x, k[1].y, k[1].hit) } return }
        // EVENT=picture:kind:who:x:y:z:force:vx:vy, more after a space: things at the boards, to look at
        let mut own = None; if let Ok(q) = std::env::var("EVENT") { thread_local!(static L: std::cell::RefCell<Vec<blades_look::Event>> = Default::default()); L.with(|l| { let mut l = l.borrow_mut();
            for e in q.split(' ') { let v: Vec<f32> = e.split(':').map(|v| v.parse().unwrap()).collect(); if v[0] as usize == self.f { let i = v[2] as usize; let at = if v[3] < 0.0 { (ram[0x3a8 + i] as f32 + ram[0x3b5 + i] as f32 * 256.0, ram[0x3cf + i] as f32) } else { (v[3], v[4]) }; l.push(blades_look::Event { kind: v[1] as u8, who: i as u8, x: at.0, y: at.1, z: v[5], force: v[6], vx: v[7], vy: v[8] }) } }
            let mut s = screen.clone(); s.count = l.len() as u32; for (k, e) in l.iter().enumerate() { s.events[k % 8] = *e } own = Some(s) }) }
        let screen = own.as_ref().unwrap_or(screen);
        self.v.show(&Moment { ram, screen, placed });
        if std::env::var("MOVES").is_ok() { for k in 0..23 { if self.v.moves.begun[k] != was[k] { let (w, c) = (self.v.moves.who, self.v.corner); let p = self.v.moves.place(w); println!("move {} {} {:x} {} {} {}", self.f, k + 1, ram[0x30], w, p.0 - c.0, p.1 - c.1); if let Ok(d) = std::env::var("CROP") { if self.v.moves.begun[k] <= 40 && self.v.moves.begun[k] % if self.v.moves.begun[k] > 4 { 9 } else { 1 } == 0 { self.film.push((k, self.v.moves.who, self.f, format!("{}/{:02}_{:05}.raw", d, k + 1, self.f), vec![])) } } } } }
        // LOG=1: phases, saves, goals, movements, for finding something worth filming
        if std::env::var("LOG").is_ok() { thread_local!(static L: std::cell::Cell<([u8; 4], [u8; 2], u32)> = std::cell::Cell::new(([0; 4], [0; 2], 0))); let (mut p, mut k, mut n) = L.get();
            let q = [ram[0x18], ram[0x30], ram[0x31], 0]; if q != p { println!("p {} {:x} {:x}.{:x} score {} {} cam {:?}", self.f, q[0], q[1], q[2], ram[0x7e5], ram[0x7e9], self.v.corner); p = q }
            for i in 0..2 { let a = screen.keepers[i].kind; if a != k[i] { if a > 1 { println!("k {} {} kind {} at {:.0} {:.0}", self.f, i, a, screen.keepers[i].x, screen.keepers[i].y) } k[i] = a } }
            while n < screen.count { let e = screen.events[n as usize % 8]; println!("e {} {} {} {:.0} {:.0} {:.1} {:.2}", self.f, e.kind, e.who, e.x, e.y, e.z, e.force); n += 1 }
            for i in 0..23 { if self.v.moves.begun[i] != was[i] { println!("m {} {} {}", self.f, i + 1, self.v.moves.who) } }
            L.set((p, k, n)) }
        let (vx, vy) = self.v.corner; let (f, w, h) = (self.f, self.v.wide, self.v.high);
        for (_, i, t, name, o) in &mut self.film { if (f - *t) % 6 == 0 && f - *t < 84 { let p = self.v.moves.place(*i); for y in -40..16 { for x in -36..36 { let (a, b) = (p.0 - vx + x, p.1 - vy + y); let c = if a >= 0 && b >= 0 && a < w && b < h { self.v.picture[(b * w + a) as usize] } else { 0 }; o.extend([(c >> 16) as u8, (c >> 8) as u8, c as u8]) } } } if f - *t == 84 { std::fs::write(&name, &o).unwrap() } }
        // NEAR=n: 64 by 56 dots round one man in every picture, for a strip
        if let (Ok(n), Some(_)) = (std::env::var("NEAR").map(|n| n.parse::<usize>().unwrap()), self.shots.iter().find(|q| **q / 1000 == self.f / 1000)) { use std::io::Write; let i = if n > 9 { ram[0x602] as usize } else { n }; let q = self.v.moves.place(i); let (cx, cy) = self.v.corner;
            let mut b = (self.f as u32).to_le_bytes().to_vec(); b.extend((q.2 as u32).to_le_bytes()); for y in -44..16 { for x in -36..36 { let (a, c) = (q.0 - cx + x, q.1 - cy + y); let v = if a >= 0 && c >= 0 && a < self.v.wide && c < self.v.high { self.v.picture[(c * self.v.wide + a) as usize] } else { 0 }; b.extend(&v.to_be_bytes()[1..]) } } std::io::stdout().write_all(&b).unwrap() }
        // AIR=1: pictures with the puck in the air or somebody aiming
        if std::env::var("AIR").is_ok() && ram[0x18] == 5 && (screen.air > 5.0 || screen.aim[0] >= 0) { println!("a {} {} {} {:.1} {:?}", self.f, ram[0x96] as i32 + ram[0x97] as i32 * 256, ram[0x99], screen.air, screen.aim) }
        // WHO=1: who stands where, every 8th picture
        if std::env::var("WHO").is_ok() && self.f % 8 == 0 { let cam = ram[0x40] as i32 | (ram[0x41] as i32) << 8; print!("w {} s{:x} p{:x}.{:x}.{:x} cam {} {} |", self.f, ram[0x18], ram[0x30], ram[0x31], ram[0x32], cam, ram[0x42]);
            for f in placed { print!(" {}:{}:{:x}/{:x}@{},{}", f.kind, f.slot, f.id, f.look, f.x as i32 + cam, f.y as i32 + ram[0x42] as i32) } print!(" |"); for i in 0..13 { print!(" {:x},{},{}", ram[0x301 + i], ram[0x3a8 + i] as i32 + ram[0x3b5 + i] as i32 * 256, ram[0x3cf + i]) } println!(" c {:x?}", &screen.colours) }
        // JUMP=1: anybody who moves too far within one picture
        if std::env::var("JUMP").is_ok() { static mut LAST: [Option<(f32, f32)>; 10] = [None; 10]; for i in 0..10 { let n = self.v.show.place(i); let o = unsafe { LAST[i] }; if let (Some(a), Some(b)) = (n, o) { let d = (a.0 - b.0).abs() + (a.1 - b.1).abs(); if d > 7.0 { println!("j {} p{:x}.{:x} man {} {:.0} from {:.0},{:.0} to {:.0},{:.0}", self.f, ram[0x30], ram[0x31], i, d, b.0, b.1, a.0, a.1) } } unsafe { LAST[i] = n } } }
        // WORLD=x,y,w,h: this piece of the rink in the pictures asked for, one after the other
        if let (Ok(q), true) = (std::env::var("WORLD"), self.shots.contains(&self.f)) { use std::io::Write; let q: Vec<i32> = q.split(',').map(|v| v.parse().unwrap()).collect(); let (cx, cy) = self.v.corner; let mut b = Vec::new();
            for j in 0..q[3] { for i in 0..q[2] { let (a, c) = (q[0] - cx + i, q[1] - cy + j); let v = if a >= 0 && c >= 0 && a < self.v.wide && c < self.v.high { self.v.picture[(c * self.v.wide + a) as usize] } else { 0 }; b.extend(&v.to_be_bytes()[1..]) } } std::io::stdout().write_all(&b).unwrap(); return }
        // OLD=1: the console's own picture of 256 by 240 for the pictures asked for
        if let (Ok(_), true, Some(o)) = (std::env::var("OLD"), self.shots.contains(&self.f), &screen.old) { std::fs::write(format!("{}{}.old", self.out, self.f), &o[..]).unwrap() }
        // KNEAR=0/1: 96 by 72 dots round a goalkeeper in the pictures asked for, one after the other
        if let (Ok(n), true) = (std::env::var("KNEAR").map(|n| n.parse::<usize>().unwrap()), self.shots.contains(&self.f)) { use std::io::Write; let (x, y) = (ram[0x3a8 + 10 + n] as i32 + ram[0x3b5 + 10 + n] as i32 * 256, ram[0x3cf + 10 + n] as i32); let (cx, cy) = self.v.corner; let mut b = Vec::new();
            for j in -46..26 { for i in -48..48 { let (a, c) = (x - cx + i, y - cy + j); let v = if a >= 0 && c >= 0 && a < self.v.wide && c < self.v.high { self.v.picture[(c * self.v.wide + a) as usize] } else { 0 }; b.extend(&v.to_be_bytes()[1..]) } } std::io::stdout().write_all(&b).unwrap(); return }
        if std::env::var("EVEN").is_ok() && self.v.parts.on && ram[0x30] == 7 { let cam = ram[0x40] as i32 | (ram[0x41] as i32) << 8; println!("even {} {} {} {}", self.f, self.v.parts.to.0, (ram[0x3a8 + 2] as i32 | (ram[0x3b5 + 2] as i32) << 8) as f32 + ram[0x39b + 2] as f32 / 256.0, (cam + 128 - self.v.wide / 2).clamp(0, 840 - self.v.wide)) }
        let u = t.elapsed().as_micros(); self.time += u; self.worst = self.worst.max(u);
        // TRACK=file: for each picture asked for: corner of the view, puck, its height, the two goalkeepers, the steered man, the ten; OLDPIC=file: the old picture and where it lies in the new one
        if let (Ok(q), true) = (std::env::var("TRACK"), self.shots.contains(&self.f)) { use std::io::Write; let c = self.v.corner; let at = |i: usize| (ram[0x3a8 + i] as i32 + ram[0x3b5 + i] as i32 * 256 - c.0, ram[0x3cf + i] as i32 - c.1);
            let mut o = std::fs::OpenOptions::new().create(true).append(true).open(q).unwrap(); let mut l = format!("{} {} {} {} {}", self.f, c.0, c.1, ram[0x96] as i32 + ram[0x97] as i32 * 256 - c.0, ram[0x99] as i32 - c.1);
            for i in [10, 11, ram[0x602] as usize % 12, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9] { let p = at(i); l += &format!(" {} {}", p.0, p.1) } writeln!(o, "{l}").unwrap() }
        if let (Ok(q), true, Some(p)) = (std::env::var("OLDPIC"), self.shots.contains(&self.f), &screen.old) { use std::io::Write; let c = self.v.corner; let mut o = std::fs::OpenOptions::new().create(true).append(true).open(q).unwrap();
            for v in [(ram[0x40] as i32 | (ram[0x41] as i32) << 8) - c.0, ram[0x42] as i32 - c.1] { o.write_all(&v.to_le_bytes()).unwrap() } o.write_all(&p[..]).unwrap() }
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
        // WAV=file: what it sounds like, 800 samples of 32 bits for each picture, 48000 a second
        if let Ok(q) = std::env::var("WAV") { ears(&q, snd) }
        snd.orders.clear(); snd.voice = None;
        if s.old.is_none() { s.keep_old() }
        self.f += 1;
        if self.f > *self.shots.iter().max().unwrap() { EARS.with(|e| *e.borrow_mut() = None); println!("average {} us, longest {} us", self.time / self.f as u128, self.worst); std::process::exit(0) }
        let mut k = String::new(); for (f, s) in &self.script { if self.f >= *f { k = s.clone() } }
        // K=n: any keys, from the match on
        if let (Ok(n), true) = (std::env::var("K").map(|n| n.parse::<u64>().unwrap()), self.f > 2300) {
            let mut r = ((self.f / 23) as u64 * 7919 + n * 104729 + 13).wrapping_mul(0x9E37_79B9_7F4A_7C15); r ^= r >> 29; r = r.wrapping_mul(0xBF58_476D_1CE4_E5B9); r ^= r >> 32;
            k = String::new(); for (i, c) in "udlrABAB".chars().enumerate() { if r >> (i * 5) & 7 < 3 { k.push(c) } }
        }
        // BOT=1: a simple player: after the puck, then to the other goal and shoot
        if std::env::var("BOT").is_ok() && self.f > 2300 + std::env::var("SHIFT").map_or(0, |n| n.parse::<usize>().unwrap() * 37) {
            let r = &self.ram; let i = r[0x602] as usize % 10; let at = |i: usize| (r[0x3a8 + i] as i32 | (r[0x3b5 + i] as i32) << 8, r[0x3cf + i] as i32);
            let h = r[0xac] as usize; let me = at(i); let to = if h == i { at(11) } else if h < 12 { at(h) } else { (r[0x96] as i32 | (r[0x97] as i32) << 8, r[0x99] as i32) };
            // BOT=2: weaves in front of the goal and shoots from anywhere there
            let two = std::env::var("BOT").as_deref() == Ok("2"); let to = if two && h == i { let q = (self.f / 40 * 7919 % 5) as i32; let right = r[0x444 + i] & 1 == 0; (if right { 700 - q * 13 } else { 130 + q * 13 }, 112 + (self.f / 40 * 104729 % 7) as i32 * 12) } else { to };
            let (dx, dy) = (to.0 - me.0, to.1 - me.1); k = String::new();
            if dx.abs() * 2 > dy.abs() && dx.abs() > 3 { k.push(if dx < 0 { 'l' } else { 'r' }) } if dy.abs() * 2 > dx.abs() && dy.abs() > 3 { k.push(if dy < 0 { 'u' } else { 'd' }) }
            let goal = (at(i).0 - if r[0x444 + i] & 1 == 0 { 740 } else { 90 }).abs(); if two && h == i && goal < 140 && self.f % 45 < 3 || !two && h == i && dx.abs() < 130 || r[0x30] == 6 || h != i && dx * dx + dy * dy < 900 && self.f % 40 < 3 { k.push('B') } if h & 1 == 1 && self.f % 50 == 0 { k.push('a') }
            // BOT=4: passes near the goal and takes the shot straight off the pass
            if std::env::var("BOT").as_deref() == Ok("4") { k.retain(|c| !"aAbB".contains(c)); let c = match std::env::var("PASSKEY") { Ok(_) => ('a', 'b'), _ => ('b', 'a') }; if h == i && dx.abs() < 230 && self.f % 60 < 3 { k.push(c.0) } if r[0x54] & 0x80 != 0 && self.f % 8 < 3 { k.push(c.1) } if h == i && dx.abs() < 110 && self.f % 60 > 40 { k.push(c.1) } }
            // BOT=3: goes for the body
            if std::env::var("BOT").as_deref() == Ok("3") && h != i { k.retain(|c| !"aB".contains(c)); if dx * dx + dy * dy * 2 < 2300 && self.f % 24 < 3 { k.push('a'); k.push('b') } }
        }
        // FIGHT="0:ra 40:": what the left man presses in a fight, counted from its first picture; FOE the other one; BRAWL=1 says what goes on
        let mut foe = None; if screen_on(s) { let t = self.f - FROM.with(|c| { if c.get() == 0 { c.set(self.f) } c.get() });
            let at = |q: String| { let mut k = String::new(); for w in q.split(' ') { let (a, b) = w.split_once(':').unwrap(); if t >= a.parse::<usize>().unwrap() { k = b.to_string() } } k };
            if let Ok(q) = std::env::var("FIGHT") { k = at(q); foe = Some(at(std::env::var("FOE").unwrap_or("0:".into()))) }
            if std::env::var("BRAWL").is_ok() { let b = &s.brawl; println!("b {} {} | {} {} {:.0} {} | {} {} {:.0} {} | tug {:.2} {:?}", self.f, t, b.men[0].act, b.men[0].t, b.men[0].x, b.men[0].life, b.men[1].act, b.men[1].t, b.men[1].x, b.men[1].life, b.tug, b.hit) } } else { FROM.set(0) }
        let tap = self.f % 16 < 4; if let Some(q) = foe { let h = |k: &str, c: char| k.contains(c) || tap && k.contains(c.to_ascii_uppercase()); let i = |k: &str| Input { up: h(k, 'u'), down: h(k, 'd'), left: h(k, 'l'), right: h(k, 'r'), a: h(k, 'a'), b: h(k, 'b'), ..Default::default() }; return [i(&k), i(&q)] }
        let h = |c: char| k.contains(c) || tap && k.contains(c.to_ascii_uppercase());
        [Input { up: h('u'), down: h('d'), left: h('l'), right: h('r'), a: h('a'), b: h('b'), start: h('s'), select: h('e'), aim: 0 }, if std::env::var("TWO").is_ok() { Input { left: h('u'), right: h('b'), up: h('l'), down: h('d'), a: h('r'), b: h('a'), ..Default::default() } } else { Input::default() }]
    }
}
thread_local!(static EARS: std::cell::RefCell<Option<(blades_look::Synth, std::io::BufWriter<std::fs::File>)>> = std::cell::RefCell::new(None));
fn ears(file: &str, snd: &mut Sound) { use std::io::Write; EARS.with(|e| { let mut e = e.borrow_mut(); let (y, o) = e.get_or_insert_with(|| (blades_look::Synth::new(48000.0), std::io::BufWriter::new(std::fs::File::create(file).unwrap())));
    if let Some((v, c)) = snd.voice.take() { if std::env::var("VOICE").is_ok() { eprintln!("voice of {:.2} s", v.len() as f32 * c as f32 / 1_662_607.0) } y.speak(v, c) } for q in &snd.orders { y.order(*q) } let mut b = [0u8; 3200]; for k in 0..800 { b[k * 4..k * 4 + 4].copy_from_slice(&y.sample().to_le_bytes()) } o.write_all(&b).unwrap() }) }
fn screen_on(s: &Screen) -> bool { s.brawl.on }
thread_local!(static FROM: std::cell::Cell<usize> = std::cell::Cell::new(0));
/// LAB=1: shots from everywhere at everywhere, nobody else about; 2: one across first, then at once a shot; 3: hard and close
fn lab(kind: u32, f: usize, r: &mut [u8; 0x800]) {
    thread_local!(static S: std::cell::Cell<(u32, f32, f32, f32, u64)> = std::cell::Cell::new((0, 0.0, 0.0, 0.0, 88172645463325252)));
    if f < 2500 || r[0x18] != 5 { return } let (mut t, mut x, mut y, mut aim, mut d) = S.get();
    let mut c = || { d ^= d << 13; d ^= d >> 7; d ^= d << 17; (d >> 20 & 0xffff) as f32 / 65536.0 };
    if r[0x30] != 7 { S.set((0, x, y, aim, d)); return }
    for i in 0..10 { r[0x3a8 + i] = 0x90; r[0x3b5 + i] = 1; r[0x3cf + i] = 0x50 + (i as u8) * 16; for a in [0x3e9, 0x3f6, 0x403, 0x410, 0x437] { r[a + i] = 0 } }
    if t == 0 { let far = if kind == 3 { 45.0 + 30.0 * c() } else { 60.0 + 130.0 * c() }; let a = (c() - 0.5) * 2.2; x = 735.0 - far * a.cos(); y = (147.0 + far * a.sin() / 1.57).clamp(76.0, 232.0); aim = 136.5 + 21.0 * c(); }
    let mut put = |r: &mut [u8; 0x800], x: f32, y: f32, v: (f32, f32)| { let q = (x * 256.0) as u32; r[0x95] = q as u8; r[0x96] = (q >> 8) as u8; r[0x97] = (q >> 16) as u8; let q = (y * 256.0) as u32; r[0x98] = q as u8; r[0x99] = (q >> 8) as u8;
        let s = (v.0 * v.0 + v.1 * v.1).sqrt(); let s = (s * 256.0) as u16; r[0x9f] = s as u8; r[0xa0] = (s >> 8) as u8; for (a, v) in [(0x9b, v.0), (0x9d, v.1)] { let q = (v * 256.0) as i16; r[a] = q as u8; r[a + 1] = (q >> 8) as u8 } for a in 0xa2..0xaa { r[a] = 0 } };
    let shoot = if kind == 2 { 75 } else { 50 };
    r[0x71] = 0; r[0x36] = 0; if t < shoot { r[0x54] |= 0x80; r[0xac] = 0x40; }
    if t < 50 { put(r, x, y, (0.0, 0.0)) } else if t < shoot { // across to the other side
        let to = 294.0 - y; let k = (t - 50) as f32 / 25.0; put(r, x, y + (to - y) * k, (0.0, (to - y) / 25.0)) }
    if t == shoot { if kind == 2 { y = 294.0 - y } let gx = 829.0 - (96.0 - 0.36 * (aim - 135.0)); let (dx, dy) = (gx - x, aim - y); let n = (dx * dx + dy * dy).sqrt(); let v = if kind == 3 { 5.4 } else { 4.4 + c() }; let v = if kind == 3 { 5.6 } else { v + 0.8 }; put(r, x, y, (dx / n * v, dy / n * v)); let z = [1.0, 9.0, 16.5][(c() * 2.99) as usize] + (c() - 0.5) * 3.0; let w = n / v * 1.03; TOSS.set(Some(if z < 1.2 { 0.0 } else { z / w + 0.0225 * w })); println!("shot {} {:.0} {:.0} {:.0} {:.1} {:.1}", f, x, y, aim, v, z) }
    t += 1; if t == shoot + 85 { t = 0 } S.set((t, x, y, aim, d));
}
fn main() {
    // DOLL=file: draws poses, 40 numbers each, to compare them with the drawings they were made from
    if let Ok(f) = std::env::var("DOLL") {
        use std::io::Write; let v: Vec<f32> = std::fs::read(f).unwrap().chunks(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect(); let mut d = blades_look::doll::Dolls::load(); let mut o = std::io::stdout().lock();
        let t = std::time::Instant::now(); for q in v.chunks(40) { let s = d.draw(q[..39].try_into().unwrap(), q[39] as f64, &[]); for n in [s.w, s.h, s.ox, s.oy, s.foot] { o.write_all(&n.to_le_bytes()).unwrap() } o.write_all(&s.dots).unwrap() }
        eprintln!("{} us each", t.elapsed().as_micros() as usize / (v.len() / 40)); return
    }
    // KEEPER=kind,side,look,right: what a goalkeeper does, 13 poses 4 pictures apart, as sheets of materials
    if let Ok(q) = std::env::var("KEEPER") {
        use std::io::Write; use blades_look::keeper::*; let mut o = std::io::stdout().lock(); let d = blades_look::doll::Dolls::load(); let mut p = Painter::new();
        for q in q.split(' ') { let v: Vec<f32> = q.split(',').map(|n| n.parse().unwrap()).collect(); let mut b = Body::default(); let mut t = Told { kind: 0, age: 0, side: v[1], look: v[2], v: 0.0, right: v[3] > 0.0, held: false, hit: 0 };
            for i in 0..20 { b.step(&t, i) } t.kind = v[0] as u8; if v[0] == 0.0 { t.v = v[1] }
            for i in 0..66 { t.age = i as u8; b.step(&t, 20 + i); if i % 5 == 0 { let s = p.draw(&d, &b, t.right); for n in [s.w, s.h, s.ox, s.oy] { o.write_all(&n.to_le_bytes()).unwrap() } o.write_all(&s.dots).unwrap() } } }
        return
    }
    // TUNES=dir: every tune and sound of the game by its number, 40 seconds each, as WAV writes them
    if let Ok(d) = std::env::var("TUNES") {
        struct E(String); impl Host for E { fn figures(&mut self, _: &[Figure], _: &[u8; 0x800], _: &Screen) {} fn show(&mut self, _: &mut Screen, snd: &mut Sound) -> [Input; 2] { ears(&self.0, snd); snd.orders.clear(); snd.voice = None; Default::default() } }
        use blades_game::inside as i; let q = std::env::var("PART").map_or((0, 1), |q| { let (a, b) = q.split_once('/').unwrap(); (a.parse::<u8>().unwrap(), b.parse::<u8>().unwrap()) });
        for n in (1..0x57u8).filter(|n| n % q.1 == q.0) { EARS.with(|e| *e.borrow_mut() = None); let mut g = blades_game::Game::new(Box::new(E(format!("{d}/{n:02x}.f32")))); g.fixes = true; g.smooth = true; i::reset(&mut g);
            let long = std::env::var("LONG").map_or(900, |n| n.parse().unwrap());
            for f in 0..30 + long { i::next_picture(&mut g); g.placed.clear(); if f == 30 { g.a = 0x58; g.zero = false; i::sound(&mut g); } if f == 32 { g.a = n; g.zero = n == 0; i::sound(&mut g) } if f < 20 { i::every_picture(&mut g) } else { g.y = 6; i::see_part_again(&mut g); i::play_music(&mut g) } } }
        EARS.with(|e| *e.borrow_mut() = None); return
    }
    let a: Vec<String> = std::env::args().collect();
    let mut v = View::new(); { let q: Vec<i32> = a[1].split('x').map(|n| n.parse().unwrap()).collect(); v.wide = q[0]; if q.len() > 1 { v.high = q[1] } }
    let script = a[3].split(' ').filter_map(|s| s.split_once(':')).map(|(f, k)| (f.parse().unwrap(), k.to_string())).collect();
    let shots = a[4].split(',').map(|x| x.parse().unwrap()).collect();
    let poke = a[5..].iter().map(|p| { let q: Vec<&str> = p.split([':', '=']).collect(); (q[0].parse().unwrap(), usize::from_str_radix(q[1], 16).unwrap(), u8::from_str_radix(q[2], 16).unwrap()) }).collect();
    blades_look::play_as(Box::new(H { ram: vec![0; 2048],  v, f: 0, script, shots, out: a[2].clone(), poke, time: 0, worst: 0, scenes: vec![], film: vec![] }), std::env::var("OLD").is_err())
}

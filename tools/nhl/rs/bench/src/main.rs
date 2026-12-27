use game::*; use std::io::Write;
// plays a script of key presses and writes the game's memory after every picture
struct Test { keys: Vec<(u64, [u8; 2])>, n: u64, end: u64, out: Option<std::io::BufWriter<std::fs::File>>, shots: Vec<u64>, pokes: Vec<(u64, usize, u32)>, wav: Vec<i16>, hear: bool, look: Option<game::look::Look> }
impl Host for Test {
    fn pads(&mut self) -> [u8; 2] { let mut k = [0, 0]; for (f, p) in &self.keys { if *f <= self.n { k = *p; } } k }
    fn show(&mut self, m: &mut M) {
        self.n += 1; if let Some(l) = &mut self.look { l.step(m); if self.wav.is_empty() && std::env::var_os("DRAW").is_some() { let mut p = vec![0u32; 320 * 224]; l.draw(m, &mut p); } }
        if self.hear { let k = (self.n as f64 * 44100.0 / 59.9227) as usize * 2; let p = self.wav.len(); self.wav.resize(k, 0); m.hear(44100.0, &mut self.wav[p..]); if self.n == self.end { save(&self.wav); } }
        if self.shots.contains(&self.n) { let mut p = vec![0u32; 320 * 224]; let w = if let Some(l) = &mut self.look { l.draw(m, &mut p) } else { m.video.draw(&mut p) }; let mut b = format!("P6 {} 224 255\n", w).into_bytes(); for v in &p[..w * 224] { b.extend(&v.to_be_bytes()[1..]); } std::fs::write(format!("out/s{:05}.ppm", self.n), b).unwrap(); if std::env::var_os("RAM").is_some() { std::fs::write(format!("out/m{:05}.bin", self.n), &m.ram).unwrap(); } }
        if let Some(o) = &mut self.out { o.write_all(&m.ram).unwrap(); o.write_all(&m.video.mem).unwrap();
            for c in m.video.col { o.write_all(&c.to_be_bytes()).unwrap(); } for c in m.video.vs { o.write_all(&c.to_be_bytes()).unwrap(); } }
    }
    fn early(&mut self, ram: &mut [u8]) { for (f, a, v) in &self.pokes { if *f == self.n { ram[*a] = (v >> 8) as u8; ram[a + 1] = *v as u8; } } }
    fn stop(&self) -> bool { self.n >= self.end }
}
fn save(w: &[i16]) {
    let n = w.len() as u32 * 2; let mut b = b"RIFF".to_vec(); b.extend((n + 36).to_le_bytes()); b.extend(b"WAVEfmt \x10\0\0\0\x01\0\x02\0"); b.extend(44100u32.to_le_bytes()); b.extend(176400u32.to_le_bytes()); b.extend(b"\x04\0\x10\0data"); b.extend(n.to_le_bytes());
    for v in w { b.extend(v.to_le_bytes()); } std::fs::write(std::env::var("WAV").unwrap(), b).unwrap();
}
// one sound by itself, from a machine that is only just switched on
fn alone(rom: Vec<u8>, n: u32, pictures: u64) {
    let mut m = M::new(rom); m.a[7] = 0xfffffffe; let mut w = vec![];
    for a in [0x1acc2, 0x1a264, 0x1a50a] { m.push(0); call(&mut m, a); }
    m.play(n);
    for i in 1..=pictures { m.push(0); call(&mut m, 0x1a50a); let p = w.len(); w.resize((i as f64 * 44100.0 / 59.9227) as usize * 2, 0); m.hear(44100.0, &mut w[p..]); }
    save(&w);
}
fn main() {
    if let Ok(n) = std::env::var("SOUND") { let a: Vec<String> = std::env::args().collect(); return alone(std::fs::read(&a[1]).unwrap(), n.parse().unwrap(), a[2].parse().unwrap()); }
    let a: Vec<String> = std::env::args().collect();
    let rom = std::fs::read(&a[1]).unwrap(); let end: u64 = a[2].parse().unwrap();
    let keys = std::fs::read_to_string(&a[3]).unwrap_or_default().lines().filter(|l| !l.starts_with('p')).filter_map(|l| { let v: Vec<u64> = l.split_whitespace().filter_map(|x| x.parse().ok()).collect(); if v.len() == 3 { Some((v[0], [v[1] as u8, v[2] as u8])) } else { None } }).collect();
    let pokes = std::fs::read_to_string(&a[3]).unwrap_or_default().lines().filter(|l| l.starts_with('p')).map(|l| { let v: Vec<&str> = l.split_whitespace().collect(); (v[1].parse().unwrap(), usize::from_str_radix(v[2], 16).unwrap() & 0xffff, u32::from_str_radix(v[3], 16).unwrap()) }).collect();
    let mut m = M::new(rom); m.strict = true;
    m.host = Some(Box::new(Test { look: std::env::var("LOOK").ok().map(|f| game::look::Look::new(&std::fs::read(f).unwrap())), keys, pokes, wav: vec![], hear: std::env::var("WAV").is_ok(), n: 0, end, shots: std::env::var("SHOTS").unwrap_or_default().split(',').filter_map(|x| x.parse().ok()).collect(), out: a.get(4).filter(|p| *p != "-").map(|p| std::io::BufWriter::new(std::fs::File::create(p).unwrap())) }));
    let t = std::time::Instant::now(); m.run();
    println!("{} pictures {:?}", m.frames, t.elapsed());
}

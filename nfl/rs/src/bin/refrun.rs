//! Test program: plays the game from a key script, writes pictures and what was executed.
use nfl::{core::*, sys::*};
fn main() {
    let a: Vec<String> = std::env::args().collect(); let root = std::path::PathBuf::from(&a[1]); let secs: f64 = a[2].parse().unwrap(); let keys = &a[3]; let pre = &a[4];
    let ips: u64 = std::env::var("IPS").ok().and_then(|s| s.parse().ok()).unwrap_or(5_000_000);
    let mut s = Sys::new(root.clone(), Port::new()); s.ips = ips; s.trace = std::env::var("TRACE").is_ok(); s.stop_at = (secs * ips as f64) as u64;
    // keys: time:key,time:key  key = name or character
    for k in keys.split(',').filter(|k| !k.is_empty()) { let (t, k) = k.split_once(':').unwrap(); let t = (t.parse::<f64>().unwrap() * ips as f64) as u64; let (c, sc) = key(k); s.script.push_back((t, c, sc)); }
    if let Ok(e) = std::env::var("SHOTS") { for t in e.split(',') { let t: f64 = t.parse().unwrap(); s.shots.push(((t * ips as f64) as u64, format!("{}-{:06.1}.ppm", pre, t))); } }
    if let Ok(e) = std::env::var("LOG") { s.log = Some((std::io::BufWriter::new(std::fs::File::create(e).unwrap()), 0)); }
    if let Ok(e) = std::env::var("TEXTS") { s.texts = Some((std::fs::File::create(e).unwrap(), vec![])); }
    if let Ok(e) = std::env::var("FINE") { let (a, b) = e.split_once(',').unwrap(); s.fine = (a.parse().unwrap(), b.parse().unwrap()); }
    let exe = std::fs::read(root.join("NFL.EXE")).unwrap(); let mut m = M::new(s); let seg = m.load(&exe, &std::env::var("ARGS").unwrap_or_default());
    #[cfg(feature = "reference")] { let c = nfl::interp::cov(); c.on = std::env::var("NOCOV").is_err(); c.load((seg as usize) << 4, 104144, 0x2a00); }
    #[cfg(feature = "reference")] if let Ok(f) = std::env::var("FORCE") { let v: Vec<u64> = f.split(',').map(|x| u64::from_str_radix(x, 16).unwrap()).collect(); nfl::interp::cov().force = Some((v[0] * ips, v[1] as u16, v[2] as u16, v[3] as u32)); }
    #[cfg(feature = "reference")] if let Ok(f) = std::env::var("BLOCKS") { let c = nfl::interp::cov(); for l in std::fs::read_to_string(f).unwrap().lines() { let x: Vec<&str> = l.split(' ').collect(); c.blocks.entry((u32::from_str_radix(x[0], 16).unwrap(), u16::from_str_radix(x[1], 16).unwrap())).or_default().push((x[2].parse().unwrap(), (0..x[3].len() / 2).map(|i| u8::from_str_radix(&x[3][i * 2..i * 2 + 2], 16).unwrap()).collect())); } }
    let t = std::time::Instant::now();
    std::panic::set_hook(Box::new(|i| { if i.payload().downcast_ref::<Exit>().is_none() { eprintln!("{}", i); } }));
    let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| m.run()));
    if let Err(e) = r { if let Some(x) = e.downcast_ref::<Exit>() { println!("ended {}", x.0); } else { println!("CRASH at {:04x}:{:04x}", m.s[CS], m.ip); } }
    println!("{} instructions, {:.1} s game time, {:.1} s real, modes {:x?}, load {:04x}", m.clk, m.clk as f64 / ips as f64, t.elapsed().as_secs_f64(), m.sys.v.seen, seg);
    for (k, v) in &m.sys.notes { println!("  note {} x{}", k, v); }
    let mut f = nfl::video::Frame::default(); m.sys.v.render(&m.mem, true, &mut f); let mut o = format!("P6 {} {} 255\n", f.w, f.h).into_bytes(); for p in &f.px { o.extend([(p >> 16) as u8, (p >> 8) as u8, *p as u8]); } std::fs::write(format!("{}-end.ppm", pre), o).unwrap();
    if !m.sys.out.is_empty() { println!("out: {}", String::from_utf8_lossy(&m.sys.out)); }
    if let Ok(f) = std::env::var("MEM") { std::fs::write(f, &m.mem).unwrap(); }
    for i in 0..256 { let (o, s) = (m.p16(i * 4), m.p16(i * 4 + 2)); if s != 0xf000 { println!("  vector {:02x} {:04x}:{:04x}", i, s, o); } }
    #[cfg(feature = "reference")] { let c = nfl::interp::cov(); use std::fmt::Write; let mut o = String::new(); for (k, r) in &c.seen { let b: String = r.b.iter().map(|x| format!("{:02x}", x)).collect(); writeln!(o, "I {} {:x} {:x} {:x} {} {:x} {}", k.0, k.1, r.cs, r.ip, b, r.diff, r.count).unwrap(); } for (k, r) in &c.entries { writeln!(o, "E {} {:x} {:x} {:x} {}", k.0, k.1, r.0, r.1, r.2).unwrap(); } std::fs::write(format!("{}.cov", pre), o).unwrap(); for &(s, l, t) in &c.regions { if std::env::var("REGS").is_ok() { println!("region {:x} len {:x} tag {:x}", s, l, t); } std::fs::write(format!("{}-{:x}.last", pre, t), &m.mem[s..s + l]).unwrap(); } for (t, b) in &c.snap { std::fs::write(format!("{}-{:x}.snap", pre, t), b).unwrap(); } }
}
fn key(k: &str) -> (u8, u8) { match k { "ret" => (13, 0x1c), "esc" => (27, 1), "sp" => (32, 0x39), "up" => (0, 0x48), "dn" => (0, 0x50), "lt" => (0, 0x4b), "rt" => (0, 0x4d), "tab" => (9, 15), "bs" => (8, 14), "pgup" => (0, 0x49), "pgdn" => (0, 0x51), "n1" => (b'1', 0x4f), "n2" => (b'2', 0x50), "n3" => (b'3', 0x51), "n4" => (b'4', 0x4b), "n5" => (b'5', 0x4c), "n6" => (b'6', 0x4d), "n7" => (b'7', 0x47), "n8" => (b'8', 0x48), "n9" => (b'9', 0x49), "n0" => (b'0', 0x52), "n." => (b'.', 0x53), "n+" => (b'+', 0x4e), "n-" => (b'-', 0x4a), "home" => (0, 0x47), "end" => (0, 0x4f), "ins" => (0, 0x52), "del" => (0, 0x53), _ if k.starts_with("a-") => { let l = k.as_bytes()[2]; (0, b"\0\x1b1234567890-=\x08\tqwertyuiop[]\r\0asdfghjkl;'`\0\\zxcvbnm,./".iter().position(|&x| x == l).unwrap() as u8) } _ => { let c = k.as_bytes()[0]; if k.len() > 1 && c == b'F' { return (0, 0x3a + k[1..].parse::<u8>().unwrap()); } let l = match c { b'|' => b'\\', b'?' => b'/', b'+' => b'=', b'*' => b'8', _ => c.to_ascii_lowercase() }; let sc = b"\0\x1b1234567890-=\x08\tqwertyuiop[]\r\0asdfghjkl;'`\0\\zxcvbnm,./".iter().position(|&x| x == l).unwrap_or(0); (c, sc as u8) } } }

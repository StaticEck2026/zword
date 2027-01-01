//! Unpacks the game's speech and menu music with the game's own routine: talk ROM BANK OUTDIR < "name offset samples" lines, writes raw 16-bit sound.
use hockey::sys; use std::io::BufRead;
fn main() {
    let a: Vec<String> = std::env::args().collect(); sys::boot(std::fs::read(&a[1]).unwrap()); // the main part is in memory now, that is enough
    let s = sys::sys(); let mut c = cpu::C::new(s.m); c.fcr = 0x0100_0800; let d = std::fs::read(&a[2]).unwrap(); assert!(d.len() < 0x40_0000); let go = |v: u32| game::lookup(0, v).unwrap();
    for (i, b) in d.iter().enumerate() { c.sb(0x8020_0000 + i as u32, *b as u32) }
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap(); let w: Vec<&str> = l.split(' ').collect(); let (o, n): (u32, u32) = (w[1].parse().unwrap(), w[2].parse().unwrap()); let st = 0x8010_0000u32; for i in 0..1024 { c.sw(st + 4 * i, 0) }
        if w.len() > 3 { std::fs::write(format!("{}/{}.raw", a[3], w[0]), plain(&d[o as usize..], n as usize, w[3])).unwrap(); continue }
        c.r[29] = 0x801f_f000; c.sw(0x801f_f010, 0x8010_8000); c.sw(0x801f_f014, 0x8010_8004); c.r[4] = st; c.r[5] = 0x8020_0000 + o; c.r[6] = n; c.r[7] = 1; go(0x8003_a714)(&mut c);
        let mut out = Vec::with_capacity(n as usize * 2); let mut left = n;
        while left > 0 { let k = left.min(432); c.r[29] = 0x801f_f000; c.sw(0x8010_8000, 0x8011_0000); c.r[4] = st; c.r[5] = k; c.r[6] = 0x8010_8000; go(0x8003_a4a8)(&mut c); for i in 0..k { out.extend((c.lhu(0x8011_0000 + 2 * i) as u16).to_le_bytes()) } left -= k }
        let end = c.lw(st) - 0x8020_0000; println!("{} {} {}", w[0], o, end); std::fs::write(format!("{}/{}.raw", a[3], w[0]), out).unwrap()
    }
    std::process::exit(0)
}
/// the sounds: either as they are or in the machine's usual 4-bit form with their own code book (hex)
fn plain(d: &[u8], n: usize, book: &str) -> Vec<u8> {
    if book == "pcm" { return d[..n * 2].chunks(2).flat_map(|b| [b[1], b[0]]).collect() }
    let b: Vec<i64> = (16..book.len()).step_by(4).map(|i| u16::from_str_radix(&book[i..i + 4], 16).unwrap() as i16 as i64).collect(); let mut out: Vec<i64> = vec![];
    for f in d.chunks(9).take(n.div_ceil(16)) { if f.len() < 9 { break } let (sh, p) = (f[0] >> 4, (f[0] & 15) as usize * 16);
        for g in 0..2 { let e: Vec<i64> = (0..8).map(|i| { let x = f[1 + g * 4 + i / 2]; let x = if i & 1 == 0 { x >> 4 } else { x & 15 }; (((x << 4) as i8 >> 4) as i64) << sh }).collect();
            let l = out.len(); let (a1, a2) = (if l > 0 { out[l - 1] } else { 0 }, if l > 1 { out[l - 2] } else { 0 });
            for i in 0..8 { let mut v = b[p + i] * a2 + b[p + 8 + i] * a1 + (e[i] << 11); for k in 0..i { v += b[p + 8 + i - k - 1] * e[k] } out.push((v >> 11).clamp(-32768, 32767)) } } }
    out.iter().take(n).flat_map(|v| (*v as i16).to_le_bytes()).collect()
}

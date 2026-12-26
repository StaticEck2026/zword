//! soft IN OUT: IN holds pictures with depth (320 x 180, from the other benches with "deep"), OUT gets the soft pictures behind them (red, green, blue, -)
use asterix_game::Dof;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (d, mut out, mut f, mut slow) = (std::fs::read(&a[1]).unwrap(), Vec::new(), Dof::new(), std::time::Duration::ZERO);
    let n = d.len() / 57600;
    for p in d.chunks_exact(57600) {
        let mut b = vec![0xff00_0000u32; 57600];
        let t = std::time::Instant::now();
        f.blur(p, 320, &mut b, 0);
        slow += t.elapsed();
        for v in b { out.extend(v.to_le_bytes()) }
    }
    std::fs::write(&a[2], out).unwrap();
    println!("{} pictures, {} us each", n, slow.as_micros() / n.max(1) as u128);
}

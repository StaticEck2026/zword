//! hear IN OUT [PICTURES A SECOND]: turns the orders of the sound (the other benches with ORDERS=FILE) into 48000 samples a second, 32 bit numbers
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let d = std::fs::read(&a[1]).unwrap();
    let (mut s, mut out, mut at, mut owed) = (asterix_game::Synth::new(48000.0), Vec::new(), 0, 0.0);
    let each = 48000.0 / a.get(3).map_or(49.7015, |v| v.parse().unwrap());
    while at < d.len() {
        let n = u32::from_le_bytes(d[at..at + 4].try_into().unwrap()) as usize;
        for &v in &d[at + 4..at + 4 + n] { s.order(v) }
        at += 4 + n; owed += each;
        while owed >= 1.0 { owed -= 1.0; out.extend(s.sample().to_le_bytes()) }
    }
    std::fs::write(&a[2], out).unwrap();
}

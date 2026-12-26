//! The things one can touch, one below the other: buttons OUT.ppm
fn main() {
    let mut rows: Vec<Vec<[u8; 4]>> = Vec::new();
    for k in 0..asterix_game::BUTTONS {
        let (w, _, c) = asterix_game::button_colours(k);
        for r in c.chunks(w) { let mut r = r.to_vec(); r.resize(170, [0; 4]); rows.push(r) }
    }
    let mut o = format!("P6 170 {} 255\n", rows.len()).into_bytes();
    for c in rows.iter().flatten() { o.extend(if c[3] == 0 { [90, 110, 90] } else { [c[0], c[1], c[2]] }) }
    std::fs::write(std::env::args().nth(1).unwrap(), o).unwrap();
}

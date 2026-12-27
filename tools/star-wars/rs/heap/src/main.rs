//! How much memory the Android version needs: its own memory keeper, every level and screen in many orders, two at a time as in the game.
extern crate alloc;
#[path = "../../android/src/memory.rs"]
mod memory;
fn main() {
    let t = std::time::Instant::now();
    let w = sw_game::inside::Wide::new();
    println!("figures and screens {} MB", memory::used() >> 20);
    let (mut worst, mut n, mut k) = (0, 0u32, 7u32);
    let mut held = None;
    for _ in 0..500 { k = k.wrapping_mul(1103515245).wrapping_add(12345); let s = std::time::Instant::now(); let new = { let l = 1 + (k >> 16) as usize % 64; sw_game::inside::load(if l > 39 { l + 31 } else { l }) }; if new.is_some() { n += 1; worst = worst.max(s.elapsed().as_millis()); held = new } }
    println!("{n} loads: at most {} MB, slowest {} ms, all {} ms", memory::used() >> 20, worst, t.elapsed().as_millis());
    drop((held, w));
}

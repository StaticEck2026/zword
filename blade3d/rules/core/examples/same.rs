//! The old way of playing must not change by a hair: a number worked out of everything that happens in six matches
use rink_core::{bot, game::*, extra::Stage};
fn main() {
    let h: Vec<u64> = std::thread::scope(|q| (0..6u32).map(|k| q.spawn(move || one(k))).collect::<Vec<_>>().into_iter().map(|t| t.join().unwrap()).collect()); for v in &h { print!("{v:016x} "); } println!();
}
fn one(k: u32) -> u64 {
    let mut g = Game::teams(5, 5, true); g.dice = Dice(k * 7919 + 11); g.laws(true, true, true); g.fights(true); g.watch = k % 2 == 0; g.match_of(150 * 60); let mut h = 0xcbf29ce484222325u64; let mut eat = |v: u32| { h = (h ^ v as u64).wrapping_mul(0x100000001b3); };
    for t in 0..60 * 700u32 { let y = g.you; let pad = if k % 2 == 0 { bot::think(&g, y) } else { let a = (t / 50) as f32 * 1.7; Pad { stick: rink_core::math::V2::turned(a), held: if t / 37 % 5 == 0 { C } else if t / 29 % 6 == 1 { B } else if t / 41 % 9 == 2 { F } else { 0 } } }; g.step(pad); g.told.clear(); if g.time.stage != Stage::Play { g.go_on(); if g.time.stage == Stage::Done { break; } }
        if t % 4 == 0 { for m in &g.men { eat(m.p.x.to_bits()); eat(m.p.y.to_bits()); eat(m.face.to_bits()); eat(m.t as u32); } eat(g.puck.p.x.to_bits()); eat(g.puck.p.y.to_bits()); eat(g.puck.p.z.to_bits()); eat(g.score[0] * 100 + g.score[1]); } } h
}
use rink_core::math::Dice;

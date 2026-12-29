//! The walls and goals, as the arena is modelled (blade3d/arena.py).
use crate::math::*;
pub const LONG: f32 = 30.48;
pub const WIDE: f32 = 12.95;
pub const ROUND: f32 = 8.53;
pub const GOAL: f32 = LONG - 3.353; // the goal line
/// the net of a goal stands between the two
pub fn net_between(a: V2, b: V2) -> bool { let s = a.x.signum(); (1..12).any(|k| { let p = a.mix(b, k as f32 / 12.0); (0.06..1.0).contains(&(p.x * s - GOAL)) && p.y.abs() < 0.90 }) }
pub const POST: f32 = 0.915;
pub const BAR: f32 = 1.22;
pub const BOARDS: f32 = 1.07;
/// how far inside the boards a place is (below nought: outside), and which way is in
pub fn wall(p: V2) -> (f32, V2) {
    let (cx, cy) = (LONG - ROUND, WIDE - ROUND); let q = v2(p.x.abs() - cx, p.y.abs() - cy); let s = v2(p.x.signum(), p.y.signum());
    if q.x > 0.0 && q.y > 0.0 { let l = q.len().max(1e-6); return (ROUND - l, v2(-q.x / l * s.x, -q.y / l * s.y)); }
    let (a, b) = (ROUND - q.x, ROUND - q.y);
    if a < b { (a, v2(-s.x, 0.0)) } else { (b, v2(0.0, -s.y)) }
}

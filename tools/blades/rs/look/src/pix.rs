//! The last hand on every figure: hard dots in place of soft shades. His colours stay flat, shadows are a chequered pattern,
//! the dark line breaks where the light falls. Works on the numbers of the materials, so it goes for every team.
use crate::men::Sheet;
use crate::prelude::*;
const K: u8 = 1; const BOOT: u8 = 14;
fn main_of(c: u8) -> u8 { match c { 3 | 4 => 2, 6 | 7 => 5, 9 => 8, 11 => 10, 13 => 12, 18 | 19 => 17, c => c } }
fn dark(c: u8) -> bool { matches!(c, 3 | 6 | 18) }
fn cloth(c: u8) -> bool { matches!(c, 2..=7 | 17..=19) }
pub fn hard(s: Sheet) -> Sheet {
    if s.w == 0 { return s }
    // one empty dot more all round
    let (w, h) = (s.w + 2, s.h + 2); let ix = |x: i32, y: i32| (y * w + x) as usize;
    let mut a = vec![0u8; (w * h) as usize]; for y in 0..s.h { for x in 0..s.w { a[ix(x + 1, y + 1)] = s.dots[(y * s.w + x) as usize] } }
    let at = |x: i32, y: i32| if x < 0 || y < 0 || x >= w || y >= h { 0 } else { a[ix(x, y)] };
    let mut o = a.clone();
    for y in 0..h { for x in 0..w {
        // counted from the place he stands on, so the pattern goes with him
        let c = a[ix(x, y)]; let (px, py) = (x + s.ox, y + s.oy); let even = (px + py) & 1 == 0;
        let (l, r, u, d) = (at(x - 1, y), at(x + 1, y), at(x, y - 1), at(x, y + 1));
        if c == 0 { if l == K && u == K && at(x - 1, y - 1) > K { o[ix(x, y)] = K } continue } // a square corner
        let m = main_of(c); let inner = if l == 0 && cloth(r) { r } else if u == 0 && cloth(d) { d } else { 0 };
        o[ix(x, y)] = match c {
            K if inner != 0 && (py * 2 + px).rem_euclid(6) < 3 => main_of(inner),
            9 | 11 => if even { c } else { m },
            BOOT if !even => K,
            // the seams across a goalkeeper's pads stay seams
            18 if !dark(l) && !dark(r) || !dark(u) && !dark(d) => c,
            c if cloth(c) && (dark(c) || r == K && d == K || cloth(d) && main_of(d) != m) => if even { K } else { m },
            _ => m,
        }
    } }
    Sheet { w, h, ox: s.ox - 1, oy: s.oy - 1, foot: s.foot + 1, dots: o }
}

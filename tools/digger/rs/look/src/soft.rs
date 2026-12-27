//! Depth of field: what lies far behind is a very little softer; the figures and all they can touch stay as they are.
//! Every dot says how far away it is: only 0xfd, the great halls behind the cave, gets softer. The dots stay dots: each only takes on
//! a part of the colour of the far ones around it.
use alloc::vec::Vec;

/// how much of the colour comes from the dots around, in 256ths
const SOFT: u32 = 120;

#[derive(Default)]
pub struct Dof { row: Vec<u64> }
impl Dof {
    pub fn new() -> Dof { Dof::default() }
    /// The colours of a picture: red << `red` | green << 8 | blue << (16 - `red`) | opaque.
    pub fn colours(&mut self, dots: &[u32], w: usize, out: &mut [u32], red: u32, soft: bool) {
        let turn = |c: u32| if red == 16 { c | 0xff00_0000 } else { (c >> 16 & 255) | c & 0xff00 | (c & 255) << 16 | 0xff00_0000 };
        for (o, &d) in out.iter_mut().zip(dots) { *o = turn(d) }
        if !soft || w == 0 { return }
        // red, green, blue and the weight side by side in one number; what is near counts for nothing
        let value = |d: u32| if d >> 24 == 0xfd { let c = d as u64; (c >> 16 & 255) << 32 | (c >> 8 & 255) << 16 | c & 255 | 1 << 48 } else { 0 };
        let high = dots.len() / w;
        self.row.clear();
        self.row.resize(w * high, 0);
        // 1 2 1 across, then 1 2 1 down
        for (to, from) in self.row.chunks_exact_mut(w).zip(dots.chunks_exact(w)) {
            for x in 0..w { to[x] = 2 * value(from[x]) + value(from[x.saturating_sub(1)]) + value(from[(x + 1).min(w - 1)]) }
        }
        for y in 0..high {
            for x in 0..w {
                let i = y * w + x;
                let d = dots[i];
                if d >> 24 != 0xfd { continue }
                let sum = 2 * self.row[i] + self.row[if y > 0 { i - w } else { i }] + self.row[if y + 1 < high { i + w } else { i }];
                let all = (sum >> 48) as u32;
                let part = |s: u32, own: u32| { let around = ((sum >> s & 0xffff) as u32 + all / 2) / all; ((own & 255) * (256 - SOFT) + around * SOFT + 128) >> 8 };
                out[i] = turn(part(32, d >> 16) << 16 | part(16, d >> 8) << 8 | part(0, d));
            }
        }
    }
}

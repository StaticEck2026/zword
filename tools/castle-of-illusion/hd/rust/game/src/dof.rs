//! Depth of field: what lies far behind the players is a very little softer; the players and all they can touch stay as they are.
//! Every dot of the wide pictures says how far away it is (see `Paper::far`): 0 and 1 are sharp, 2 the hills, 3 the sky and the sea.
//! The dots stay dots: each far one only takes on a part of the colour of the far ones around it.
use alloc::vec::Vec;

/// how much of the colour comes from the dots around, in 256ths
const SOFT: [u32; 4] = [0, 0, 88, 128];

#[derive(Default)]
pub struct Dof { row: Vec<u64> }
impl Dof {
    pub fn new() -> Dof { Dof::default() }
    /// The colours of a picture with depth (`Screen::paint_deep`): red << `red` | green << 8 | blue << (16 - `red`) | opaque.
    pub fn colours(&mut self, dots: &[u8], w: usize, out: &mut [u32], red: u32, soft: bool) {
        let mut plain = [0u32; 256];
        for (d, c) in plain.iter_mut().enumerate() { let part = |s: u32| (d as u32 >> s & 3) * 85; *c = part(0) << red | part(2) << 8 | part(4) << (16 - red) | 0xff00_0000 }
        for (o, &d) in out.iter_mut().zip(dots) { *o = plain[d as usize] }
        if !soft || w == 0 { return }
        // red, green, blue and the weight side by side in one number; what is near counts for nothing
        let mut value = [0u64; 256];
        for (d, v) in value.iter_mut().enumerate().skip(128) { let c = d as u64; *v = (c & 3) | (c >> 2 & 3) << 16 | (c >> 4 & 3) << 32 | 1 << 48 }
        // 1 2 1 across, then 1 2 1 down
        let high = dots.len() / w;
        self.row.clear();
        self.row.resize(w * high, 0);
        for (to, from) in self.row.chunks_exact_mut(w).zip(dots.chunks_exact(w)) {
            for x in 0..w {
                let v = |i: usize| value[from[i] as usize];
                to[x] = 2 * v(x) + v(x.saturating_sub(1)) + v((x + 1).min(w - 1));
            }
        }
        for y in 0..high {
            for x in 0..w {
                let i = y * w + x;
                let much = SOFT[(dots[i] >> 6) as usize];
                if much == 0 { continue }
                let sum = 2 * self.row[i] + self.row[if y > 0 { i - w } else { i }] + self.row[if y + 1 < high { i + w } else { i }];
                let all = (sum >> 48) as u32;
                let part = |s: u32, own: u8| { let around = ((sum >> s & 0xffff) as u32 * 85 + all / 2) / all; (own as u32 * 85 * (256 - much) + around * much + 128) >> 8 };
                let d = dots[i];
                out[i] = part(0, d & 3) << red | part(16, d >> 2 & 3) << 8 | part(32, d >> 4 & 3) << (16 - red) | 0xff00_0000;
            }
        }
    }
}

//! Depth of field: what lies far behind the players is a little out of focus, the players and all they can touch stay sharp.
//! Every dot of the wide pictures says how far away it is (see `Paper::far`): 0 is sharp, 3 the sky and the sea.
use alloc::{vec, vec::Vec};

#[derive(Default)]
pub struct Dof { from: Vec<u64>, across: Vec<u64>, best: Vec<u16> }

/// how much the dots around count
const SOFT: [&[u64]; 3] = [&[1, 4, 1], &[1, 2, 1], &[1, 4, 6, 4, 1]];

impl Dof {
    pub fn new() -> Dof { Dof::default() }
    /// Makes the soft picture that lies behind the sharp dots, from a picture with depth (`Screen::paint_deep`).
    /// It goes on a little behind the edges of the sharp things. False: nothing in this picture is far away.
    /// `back` gets red << `red` | green << 8 | blue << (16 - `red`) | opaque.
    pub fn blur(&mut self, dots: &[u8], w: usize, back: &mut [u32], red: u32) -> bool {
        let n = dots.len();
        let mut there = [false; 4];
        for d in dots { there[(d >> 6) as usize] = true }
        if !there[1] && !there[2] && !there[3] { return false }
        self.from.resize(n, 0);
        self.across.resize(n, 0);
        self.best.clear();
        self.best.resize(n, 0);
        for level in 1..4u8 {
            if !there[level as usize] { continue }
            // red, green, blue and the weight side by side in one number. Sharp things do not run into what is behind them,
            // and what is nearer hardly runs into what is farther away.
            let mut value = [0u64; 256];
            for (d, v) in value.iter_mut().enumerate().skip(64) {
                let c = d as u64;
                *v = ((c & 3) | (c >> 2 & 3) << 16 | (c >> 4 & 3) << 32 | 1 << 48) * if d as u8 >> 6 >= level { 4 } else { 1 };
            }
            for (f, &d) in self.from.iter_mut().zip(dots) { *f = value[d as usize] }
            let soft = SOFT[level as usize - 1];
            let r = soft.len() / 2;
            for (to, from) in self.across.chunks_exact_mut(w).zip(self.from.chunks_exact(w)) {
                to.fill(0);
                for (k, &s) in soft.iter().enumerate() {
                    // the dot k - r places to the right
                    if k >= r { let q = k - r; for (t, f) in to[..w - q].iter_mut().zip(&from[q..]) { *t += f * s } }
                    else { let q = r - k; for (t, f) in to[q..].iter_mut().zip(&from[..w - q]) { *t += f * s } }
                }
            }
            let high = n / w;
            let mut sum = vec![0u64; w];
            for y in 0..high {
                sum.fill(0);
                for (k, &s) in soft.iter().enumerate() {
                    let q = y as i32 + k as i32 - r as i32;
                    if q < 0 || q >= high as i32 { continue }
                    for (t, f) in sum.iter_mut().zip(&self.across[q as usize * w..][..w]) { *t += f * s }
                }
                for (x, &v) in sum.iter().enumerate() {
                    let i = y * w + x;
                    let d = dots[i] >> 6;
                    let much = (v >> 48) as u16;
                    if d == level || d == 0 && much > self.best[i] {
                        self.best[i] = much;
                        let m = much.max(1) as u32;
                        let part = |s: u32| ((v >> s & 0xffff) as u32 * 85 + m / 2) / m;
                        back[i] = part(0) << red | part(16) << 8 | part(32) << (16 - red) | 0xff00_0000;
                    }
                }
            }
        }
        // behind the middle of large sharp things there is nothing to be seen
        for (b, (&m, &d)) in back.iter_mut().zip(self.best.iter().zip(dots)) { if m == 0 && d < 64 { *b = 0xff00_0000 } }
        true
    }
}

//! Films: opens them, counts their pictures at the right pace. The decoder itself is in binkv.rs.
use crate::*;
pub struct Film { pub data: Vec<u8>, pub w: u32, pub h: u32, frames: Vec<u32>, rate: (u32, u32), next: u64, tracks: u32, pub video: crate::binkv::Video }
static mut FILMS: Vec<(u32, Film)> = vec![];
fn film(a: u32) -> Option<&'static mut Film> { unsafe { FILMS.iter_mut().find(|f| f.0 == a).map(|f| &mut f.1) } }
pub fn open(x: &mut X) -> u32 {
    let n = x.text(0); let Some(data) = w().files.whole(&files::plain(&n)) else { once(format!("no film {n}")); return 0 }; if data.len() < 44 || &data[..3] != b"BIK" { return 0 }
    let u = |o: usize| u32::from_le_bytes(data[o..o + 4].try_into().unwrap()); let (count, wi, h, r, d, tracks) = (u(8), u(20), u(24), u(28), u(32), u(40)); if count == 0 || count > 1_000_000 { return 0 }
    let at = 44 + 12 * tracks as usize; if data.len() < at + 4 * count as usize { return 0 } let frames = (0..count as usize).map(|k| u(at + 4 * k) & !1).collect(); once(format!("film {n}: {wi}×{h}, {count} pictures"));
    let a = w().heap.get(1024, true); for (k, v) in [(0, wi), (4, h), (8, count), (12, 1), (16, 0), (20, r), (24, d.max(1))] { x.p(a + k, v) } let next = w().os.micro();
    let video = crate::binkv::Video::new(data[3], wi as usize, h as usize, u(36) & 0x100000 != 0);
    unsafe { FILMS.push((a, Film { data, w: wi, h, frames, rate: (r.max(1), d.max(1)), next, tracks, video })) } a
}
pub fn wait(x: &mut X) -> u32 { os::tick(x); film(x.a(0)).map_or(0, |f| (w().os.micro() < f.next) as u32) }
pub fn next(x: &mut X) -> u32 { let a = x.a(0); let Some(f) = film(a) else { return 0 }; let n = x.r(a + 12); x.p(a + 16, n); x.p(a + 12, if n >= f.frames.len() as u32 { 1 } else { n + 1 }); let step = 1_000_000 * f.rate.1 as u64 / f.rate.0 as u64; let now = w().os.micro(); f.next = (f.next + step).max(now.saturating_sub(step)); 0 }
impl Film {
    pub fn picture(&mut self, n: u32) {
        if self.video.shown == Some(n) { return } self.video.shown = Some(n); let Some(&a) = self.frames.get(n as usize) else { return }; let z = self.frames.get(n as usize + 1).copied().filter(|&z| z > a).unwrap_or(self.data.len() as u32);
        let mut d = &self.data[(a as usize).min(self.data.len())..(z as usize).min(self.data.len())]; for _ in 0..self.tracks { if d.len() < 4 { return } let n = u32::from_le_bytes(d[..4].try_into().unwrap()) as usize; d = &d[(4 + n).min(d.len())..] }
        self.video.frame(d)
    }
}
pub fn frame(x: &mut X) -> u32 { let a = x.a(0); let n = x.r(a + 12).wrapping_sub(1); let Some(f) = film(a) else { return 0 }; f.picture(n); 0 }
pub fn copy(x: &mut X) -> u32 {
    // film, where to, bytes a row, rows, place x y, part x y w h, kind of dots
    let Some(f) = film(x.a(0)) else { return 0 }; let (to, pitch, rows, px, py) = (x.a(1), x.a(2), x.a(3), x.a(4), x.a(5)); let (sx, sy, sw, sh) = (x.a(6), x.a(7), x.a(8), x.a(9)); let kind = x.a(10) & 15; let b = if (3..=6).contains(&kind) { 4 } else { 2 }; once(format!("film onto {to:x} row {pitch} rows {rows} at {px} {py} kind {kind}"));
    let (sw, sh) = (sw.min(f.w.saturating_sub(sx)), sh.min(f.h.saturating_sub(sy)));
    for y in 0..sh.min(rows.saturating_sub(py)) {
        let r = x.bytes(to + (y + py) * pitch + px * b, (sw * b).min(pitch.saturating_sub(px * b)));
        for (k, d) in r.chunks_exact_mut(b as usize).enumerate() { let [r, g, b_] = f.video.dot(k + sx as usize, (y + sy) as usize); if b == 4 { d.copy_from_slice(&if kind & 1 == 1 { [b_, g, r, 255] } else { [r, g, b_, 255] }) } else { let v = if kind == 10 { (r as u16 >> 3) << 11 | (g as u16 >> 2) << 5 | b_ as u16 >> 3 } else { 0x8000 | (r as u16 >> 3) << 10 | (g as u16 >> 3) << 5 | b_ as u16 >> 3 }; d.copy_from_slice(&v.to_le_bytes()) } }
    } 0
}
pub fn close(x: &mut X) -> u32 { let a = x.a(0); unsafe { FILMS.retain(|f| f.0 != a) } w().heap.put(a); 0 }

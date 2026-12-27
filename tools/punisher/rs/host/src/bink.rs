//! Films: opens them, counts their pictures at the right pace. The decoder itself is in binkv.rs.
use crate::*;
pub struct Film { pub data: Vec<u8>, pub w: u32, pub h: u32, frames: Vec<u32>, rate: (u32, u32), next: u64, shown: u32, pub yuv: Vec<u8>, pub alpha: bool }
static mut FILMS: Vec<(u32, Film)> = vec![];
fn film(a: u32) -> Option<&'static mut Film> { unsafe { FILMS.iter_mut().find(|f| f.0 == a).map(|f| &mut f.1) } }
pub fn open(x: &mut X) -> u32 {
    let n = x.text(0); let Some(data) = w().files.whole(&files::plain(&n)) else { once(format!("no film {n}")); return 0 }; if data.len() < 44 || &data[..3] != b"BIK" { return 0 }
    let u = |o: usize| u32::from_le_bytes(data[o..o + 4].try_into().unwrap()); let (count, wi, h, r, d, tracks) = (u(8), u(20), u(24), u(28), u(32), u(40)); if count == 0 || count > 1_000_000 { return 0 }
    let at = 44 + 12 * tracks as usize; if data.len() < at + 4 * count as usize { return 0 } let frames = (0..count as usize).map(|k| u(at + 4 * k) & !1).collect(); once(format!("film {n}: {wi}×{h}, {count} pictures"));
    let a = w().heap.get(1024, true); for (k, v) in [(0, wi), (4, h), (8, count), (12, 1), (16, 0), (20, r), (24, d.max(1))] { x.p(a + k, v) } let next = w().os.micro();
    unsafe { FILMS.push((a, Film { data, w: wi, h, frames, rate: (r.max(1), d.max(1)), next, shown: u32::MAX, yuv: vec![], alpha: false })) } a
}
pub fn wait(x: &mut X) -> u32 { os::tick(x); film(x.a(0)).map_or(0, |f| (w().os.micro() < f.next) as u32) }
pub fn next(x: &mut X) -> u32 { let a = x.a(0); let Some(f) = film(a) else { return 0 }; let n = x.r(a + 12); x.p(a + 16, n); x.p(a + 12, if n >= f.frames.len() as u32 { 1 } else { n + 1 }); let step = 1_000_000 * f.rate.1 as u64 / f.rate.0 as u64; let now = w().os.micro(); f.next = (f.next + step).max(now.saturating_sub(step)); 0 }
pub fn frame(x: &mut X) -> u32 { let a = x.a(0); let n = x.r(a + 12) - 1; let Some(f) = film(a) else { return 0 }; f.shown = n; let _ = &f.yuv; 0 }
pub fn copy(x: &mut X) -> u32 {
    // film, where to, bytes a row, rows, place x y, part x y w h, kind of dots
    let Some(f) = film(x.a(0)) else { return 0 }; let (to, pitch, rows) = (x.a(1), x.a(2), x.a(3)); let kind = x.a(10) & 15; let b = if kind == 3 || kind == 4 || kind == 5 || kind == 6 { 4 } else { 2 }; once(format!("film onto {to:x} row {pitch} rows {rows} kind {kind}"));
    for y in 0..f.h.min(rows) { let r = x.bytes(to + y * pitch, (f.w * b).min(pitch)); r.fill(0); if b == 4 { for p in r.chunks_exact_mut(4) { p[3] = 255 } } } 0
}
pub fn close(x: &mut X) -> u32 { let a = x.a(0); unsafe { FILMS.retain(|f| f.0 != a) } w().heap.put(a); 0 }

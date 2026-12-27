// Routines written by hand in place of the game's.
use crate::*;
pub fn pads(m: &mut M) {
    let mut t = m.host.take();
    let p = t.as_mut().map_or([0, 0], |h| h.pads());
    m.host = t;
    m.w8(0xffffbef6, !p[0] as u32 & 255); m.w8(0xffffbef7, !p[1] as u32 & 255);
    m.rts();
}

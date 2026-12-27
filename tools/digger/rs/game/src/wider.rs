//! The new picture shows more of the cave than the console did. What moves there is found by letting the game draw its figures again
//! with the camera moved, in a copy of its memory that is thrown away afterwards.
use crate::code::*;
use alloc::boxed::Box;

struct Nobody;
impl Host for Nobody { fn show(&mut self, _: &mut crate::Screen, _: &mut crate::Sound) -> Input { Input::default() } }

/// left upper corner of the new picture in the cave
pub fn corner(ram: &[u8; 0x800], wide: i32, tall: i32) -> (i32, i32) {
    let two = |a: usize| u16::from_le_bytes([ram[a], ram[a + 1]]) as i32;
    let w = (ram[0x3e] as i32).max(1); let h = (two(0x38) + w - 1) / w;
    let c = |v: i32, all: i32, see: i32| if all <= see { (all - see) / 2 } else { v.clamp(0, all - see) };
    (c(two(0x1c) - (wide - 256) / 2, w * 32, wide), c(two(0x1e) - (tall - 176) * 2 / 3, h * 32, tall))
}
pub fn look_around(g: &mut Game, other: &mut Option<Box<Game>>) {
    let Some((wide, tall)) = g.host.view() else { return };
    g.wider = true;
    if g.before.is_empty() { if !g.placed.is_empty() || g.ram[3] & 0x18 == 0 { g.screen.around.clear() } return }
    g.screen.around.clear();
    let o = other.get_or_insert_with(|| Box::new(Game::new(Box::new(Nobody))));
    let mut ram = [0u8; 0x800]; ram.copy_from_slice(&g.before); g.before.clear();
    let (cx, cy) = (u16::from_le_bytes([ram[0x1c], ram[0x1d]]) as i32, u16::from_le_bytes([ram[0x1e], ram[0x1f]]) as i32);
    let (vx, vy) = corner(&ram, wide, tall);
    for (sx, sy) in [(vx - cx, vy - cy), (vx + wide - 256 - cx, vy - cy), (vx - cx, vy + tall - 176 - cy), (vx + wide - 256 - cx, vy + tall - 176 - cy)] {
        if sx == 0 && sy == 0 { continue }
        o.ram = ram; o.placed.clear(); o.saved.clear(); o.round_over = false; o.set(0x8000, ram[6]);
        let (x, y) = ((cx + sx) as u16, (cy + sy) as u16);
        [o.ram[0x1c], o.ram[0x1d], o.ram[0x1e], o.ram[0x1f]] = [x as u8, (x >> 8) as u8, y as u8, (y >> 8) as u8];
        let g_ = &mut **o;
        a_922d(g_); a_f908(g_); a_f946(g_); a_9be0(g_); a_a98e(g_); a_9203(g_); a_fd0d(g_); visit(g_, 2, c_8036); a_f7dd(g_); a_8db6(g_); a_903a(g_); visit(g_, 2, c_805d);
        a_f896(g_); a_fbfb(g_); a_fbe0(g_); a_fc76(g_); a_9063(g_); visit(g_, 2, c_8051); a_91a8(g_); a_88c3(g_); a_c841(g_); a_8d00(g_);
        for f in &o.placed {
            if f.kind == 0 { continue }
            let f = Figure { x: f.x + sx as i16, y: f.y + sy as i16, ..*f };
            let near = |a: &Figure| a.kind == f.kind && (a.x - f.x).abs() < 6 && (a.y - f.y).abs() < 6;
            if !g.placed.iter().any(near) && !g.screen.around.iter().any(near) { g.screen.around.push(f) }
        }
    }
}

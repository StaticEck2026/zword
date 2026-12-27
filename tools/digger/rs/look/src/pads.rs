//! What one can touch: switches, the cross, the buttons and the board with the settings, for the hosts to draw. The pictures are in the data (art/pads.py), in the dots of the game.
use crate::art::sheets;
use crate::art::Sheet;
use alloc::vec::Vec;

/// 0 and 1: the switch for the television look, off and on (36 x 17). 2: start and pause (21 x 21). 3: the settings (19 x 17). 4: the cross (64 x 64)
/// and 5: the ball that follows the thumb (18 x 18). 6 to 9: button B, let go and pressed, button A, the same (36 x 36). 10 and 11: the next tool, let go and pressed (40 x 17).
/// 12 to 35: the board with the settings; 12 + 4 * touch controls (0 stone, 1 basic, 2 off) + 1 with the television look + 2 with the soft distance + 12 with A and B of the controller flipped.
pub const BUTTONS: u32 = 36;
const BOARD: usize = 12;
/// The board: its size, and what one can choose on it (left, top, width; all 17 high).
pub const PANEL: (i32, i32) = (168, 172);
const CHOICES: [(i32, i32, i32); 10] = [(12, 37, 46), (61, 37, 46), (110, 37, 46), (12, 71, 46), (61, 71, 46), (12, 105, 46), (61, 105, 46), (112, 139, 42), (12, 139, 46), (61, 139, 46)];
/// What is at this dot of the board: 1 to 3 touch controls of stone, basic, off; 4, 5 television look on, off; 6, 7 soft distance on, off; 8 done; 9, 10 the controller's A and B flipped, not flipped; 0 nothing.
pub fn panel_at(x: i32, y: i32) -> u32 { CHOICES.iter().position(|c| (c.0 - 1..c.0 + c.2 + 2).contains(&x) && (c.1 - 2..c.1 + 20).contains(&y)).map_or(0, |n| n as u32 + 1) }

/// Width, height and dots, each red, green, blue and how solid it is.
pub fn button_colours(which: u32) -> (usize, usize, Vec<[u8; 4]>) {
    let all: Vec<Sheet> = sheets(56);
    if all.is_empty() { return (0, 0, Vec::new()) }
    let dot = |s: &Sheet, i: usize| match s.dots[i] { 0 => [0; 4], c => { let c = s.colours[c as usize]; [(c >> 16) as u8, (c >> 8) as u8, c as u8, 255] } };
    let base = &all[(which as usize).min(BOARD)];
    let (w, h) = (base.w as usize, base.h as usize);
    let mut o: Vec<[u8; 4]> = (0..w * h).map(|i| dot(base, i)).collect();
    if which as usize >= BOARD {
        let q = which - BOARD as u32;
        let (flip, touch, dof, tv) = (q / 12, q % 12 / 4, q >> 1 & 1, q & 1);
        for (n, &(x, y, _)) in CHOICES.iter().enumerate() {
            let on = match n { 0..=2 => n as u32 == touch, 3 => tv == 1, 4 => tv == 0, 5 => dof == 1, 6 => dof == 0, 8 => flip == 1, 9 => flip == 0, _ => false };
            let s = &all[BOARD + 1 + 2 * n + on as usize];
            for i in 0..(s.w * s.h) as usize { let c = dot(s, i); if c[3] != 0 { o[(y as usize + i / s.w as usize) * w + x as usize + i % s.w as usize] = c } }
        }
    }
    (w, h, o)
}

/// The four tools on the panel: which one is at this dot of the picture (384 x 216), from 1; 0 none.
pub fn tool_at(x: i32, y: i32) -> u32 { let (l, w) = (crate::hud::POUCH.0 / 2, crate::hud::POUCH.1 / 2); if (0..30).contains(&y) && (l..l + 4 * w).contains(&x) { ((x - l) / w) as u32 + 1 } else { 0 } }

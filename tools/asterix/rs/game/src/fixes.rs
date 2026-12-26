//! Mistakes of the original that this version puts right. Everything here is only used when `Game::fixes` is on;
//! the checks against the original run with it off.
//!
//! Slowing down needs nothing here: the console was too slow for some moments of the game, a computer is not.
//! The figures that flickered are put right in screen.rs (`all_figures`) and in `sub_05483` (always the same order).
use crate::code::*;

const PLAYER_MOVE: u16 = 0xc200;
/// bit 0: he is in the air
const PLAYER_MARKS: u16 = 0xc222;
const FALLING: u8 = 6;

/// The player comes out of a well at the top of the next room. The original still believes that he stands on its rim,
/// so for two pictures he can jump from nothing, back into the room above, and gets stuck there.
pub fn arrive_in_the_air(g: &mut Game) {
    if g.get(PLAYER_MOVE) == FALLING {
        *g.at(PLAYER_MARKS) |= 1;
    }
}

/// Left and right together (or up and down) mean nothing. The original goes both ways at once:
/// on a ladder that takes the player through the floor and through walls.
pub fn no_opposites(i: &mut Input) {
    if i.left && i.right { i.left = false; i.right = false }
    if i.up && i.down { i.up = false; i.down = false }
}

/// A figure whose middle has left the picture on the left or right. The original drops it at once,
/// so half of it vanishes while it should still be seen; this shows the half that is still inside.
pub fn draw_half(g: &mut Game) {
    let me = g.ix;
    let far = g.get(me + 0x13);
    // one picture's width to the right, or to the left
    if far != 1 && far != 0xff { return }
    let animation = g.get16(me + 0x02);
    if animation == 0 { return }
    let list = g.get16(animation.wrapping_add(g.get(me + 0x05) as u16 * 4 + g.get(me + 0x08) as u16 * 2));
    let (heights, places) = (g.get16(0xc065), g.get16(0xc067));
    let mut n = 0;
    for k in 0..g.get(list) as u16 {
        let part = list + 2 + 3 * k;
        let (down, right, tile) = (g.get(part) as i8 as i32, g.get(part + 1) as i8 as i32, g.get(part + 2));
        let x = g.get(me + 0x0d) as i32 + right + if far == 1 { 256 } else { -256 };
        let mut y = g.get(me + 0x0b) as i32 + down + if g.get(me + 0x12) != 0 { 192 } else { 0 };
        // the lists hold 64 sprites
        if !(0..256).contains(&x) || !(-15..192).contains(&y) || heights + n >= 0xde40 { continue }
        if y == 0xd0 { y -= 1 }
        g.set(heights + n, y as u8);
        g.set(places + 2 * n, x as u8);
        g.set(places + 2 * n + 1, tile);
        n += 1;
    }
    g.set16(0xc065, heights + n);
    g.set16(0xc067, places + 2 * n);
}

/// Some rooms have slope blocks inside their walls, but no slope written down for them. If he gets onto one, the
/// original works out his height from whatever lies around in memory and throws him somewhere up or down, now and
/// then into a wall or out of the room. On a real slope he never moves more than a few dots from one picture to the
/// next. If it is more, he keeps his height here, and stands or falls as he would without the slope.
pub fn thrown_by_no_slope(g: &mut Game, before: u8) -> bool {
    if g.get(PLAYER_Y).abs_diff(before) <= 20 {
        return false;
    }
    g.set(PLAYER_Y, before);
    if g.get(0xc122) & 0x1f != 0 {
        sub_02cee(g);
    } else {
        *g.at(PLAYER_MARKS) |= 1;
    }
    true
}

/// The chariot keeps its driver wherever he landed, so he can hang half off its edge for the whole race.
/// Here he moves to its middle while it gathers speed, one dot a picture, too little to notice.
pub fn take_the_seat(g: &mut Game) {
    const DRIVING: u8 = 35;
    if g.get(PLAYER_MOVE) != DRIVING { return }
    let place = |g: &Game, me: u16| i16::from_le_bytes([g.get(me + X), g.get(me + 0x13)]);
    let (he, seat) = (place(g, PLAYER_MOVE), place(g, g.ix) + 5);
    let [low, high] = (he + (seat - he).signum()).to_le_bytes();
    g.set(PLAYER_MOVE + X, low);
    g.set(PLAYER_MOVE + 0x13, high);
}

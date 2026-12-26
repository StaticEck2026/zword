//! Mistakes of the original that this version puts right. Everything here is only used when `Game::fixes` is on;
//! the checks against the original run with it off.
use crate::code::*;

const LAST_TOUCHED: u16 = 0xc116;
const PUSHED_BLOCK: u16 = 0xc22b;
const SLOPE_UNDER_MICKEY: u16 = 0xc12c;
/// In an object's second byte: it is fixed in its place (locked door, sliding door, coloured block, moving stone).
const FIXED: u8 = 8;

/// Mickey stands on a slope with something in his hands. The original starts the plain jump and the plain standing here,
/// so he forgets what he carries and it hangs in the air above him.
/// True if this was handled.
pub fn stand_on_slope_with_item(g: &mut Game) -> bool {
    if g.b() & 0x20 != 0 {
        sub_036ce(g); // the jump with something in his hands
        return true;
    }
    if g.get(SLOPE_UNDER_MICKEY) & 0x12 == 0 {
        sub_036a6(g); // standing with something in his hands
        return true;
    }
    false
}

/// Notes the last thing Mickey touched that can be carried. `ix` is the object.
pub fn remember_item(g: &mut Game) {
    if g.get(g.ix + 1) & FIXED == 0 {
        g.last_item = g.ix;
    }
}

/// The original picks up whatever Mickey touched last. If he stands between an item and a door, that can be the door:
/// it comes off, pushes him around and can block the way for good. This takes the item instead.
/// True if there is nothing to pick up.
pub fn choose_item(g: &mut Game) -> bool {
    if g.get(PUSHED_BLOCK) != 0 || g.get(g.get16(LAST_TOUCHED) + 1) & FIXED == 0 {
        return false;
    }
    let item = g.last_item;
    if item >= 0xc000 && g.get(item) != 0 && g.get(item + 1) & FIXED == 0 && near_mickey(g, item) {
        g.set16(LAST_TOUCHED, item);
        return false;
    }
    let in_water = g.get(g.ix) == 0x20;
    g.set(g.ix, if in_water { 0x1b } else { 1 });
    g.set(PLAY_SOUND, 0);
    start_mickey_move(g);
    true
}

fn near_mickey(g: &Game, object: u16) -> bool {
    let away = |place: u16| (g.get(object + place) as i16 - g.get(0xc200 + place) as i16).abs();
    away(X) <= 28 && away(Y) <= 24
}

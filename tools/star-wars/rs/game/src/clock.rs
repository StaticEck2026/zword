//! What happens between two rounds of the game: the once-per-picture work, then the picture itself with its changes on the way down.
use crate::code::*;

/// runs a routine without disturbing the working values
fn aside(g: &mut Game, address: u16) {
    let k = (g.a, g.x, g.y, g.zero, g.minus, g.carry, g.hold_lines);
    g.hold_lines = true;
    jump_to(g, address);
    (g.a, g.x, g.y, g.zero, g.minus, g.carry, g.hold_lines) = k;
}
/// Shows the finished picture and waits for the time of the next one. If the round that waits is asking for the end of the picture, `ask` is set.
pub fn next_picture(g: &mut Game) {
    g.pads_read = 0;
    g.input = {
        g.host.look(&mut g.ram, &mut g.card);
        if let Some(w) = &mut g.wide { w.show(&g.ram, &g.card, g.data, &g.screen); core::mem::swap(&mut g.screen.wide, &mut w.picture) }
        g.host.show(&mut g.screen, &mut g.sound)
    };
    g.screen.over = true;
    if g.screen.settings & 0x80 != 0 {
        let place = g.get16(0x0318);
        aside(g, place);
    }
    g.sound.half();
    g.sound.half();
    g.screen.over = false;
    g.screen.begin();
    for line in 0..240 {
        g.screen.line(line);
        if g.screen.line_event() && !g.hold_lines {
            let place = g.get16(0x031a);
            aside(g, place);
        }
    }
    g.screen.over = g.screen.asked;
    g.screen.asked = false;
}

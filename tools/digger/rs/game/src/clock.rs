//! Between two rounds of the game: finish the picture, show it, begin the next one.
use crate::code::*;

/// The rest of the picture that is being drawn, then the wait for the time of the next one.
pub fn next_picture(g: &mut Game) {
    g.screen.finish();
    g.host.figures(&g.placed, &g.ram, &g.screen);
    g.host.look(&mut g.ram);
    g.input = g.host.show(&mut g.screen, &mut g.sound);
    g.sound.half();
    g.sound.half();
    g.screen.begin();
}
/// The picture down to the line that is marked by the first figure: from there the panel is shown.
pub fn wait_for_marked_line(g: &mut Game) { g.screen.to_mark() }
/// A routine in another part of the program; that part's data is seen while it runs.
pub fn visit(g: &mut Game, bank: u8, routine: fn(&mut Game)) {
    g.ram[0xfb] = bank;
    let number = g.ram[6] | bank;
    (g.a, g.x) = (number, number);
    g.set(0x8000, number);
    routine(g);
    let number = g.ram[6];
    (g.a, g.x) = (number, number);
    g.set(0x8000, number);
}

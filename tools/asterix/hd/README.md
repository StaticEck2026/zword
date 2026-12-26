# Asterix HD preview

New scenery for the first level, drawn from scratch by code, behind the unchanged game.

- `art.py` draws the sky, clouds, coast, village, woods and bushes; `layers.py` writes them out.
- `level.py` redraws the ground, trees and blocks on the exact shape of the room.
- `up.py` makes the game's own figures larger with clean edges and flat colours.
- `hdbot.py` finds buttons for a run, `hdrec.py` records it, `compose.py` turns it into a widescreen video.

Expects the analysis tools of the folder above and your own copy of the game. No game data is kept here.
The display font is Luckiest Guy (Apache licence), fetched separately.

## Pixel version

The same level as a scene of a very late 8-bit game: 320x180 dots, the console's 64 colours, the game's figures untouched.

- `pxgen.py` grows shaded trees, bark, pines, bushes, stones and clouds; `pxart.py` shades soil, sky, sea and slopes.
- `px.py` and `colours.py` bring the drawings of `art.py` down to whole dots and console colours.
- `scene.py` puts the layers together, with some trees in front of the figures.
- `pxplay.py` shows a recorded run with everything that moves by itself: ships, clouds, birds, leaves, smoke, animals.
- `hdstand.py` records a run that begins by standing still.

## In the playable game

The first level (all six rooms) of the Rust version in `../rs` uses this scenery; the other levels look as before.

- `natural.py` gives earth, walls and doors rough, rounded edges; `cave.py` draws the underground rooms.
- `pack.py` writes scenery, small sprites and the table of blocks into `hd.dat` (goes into `../rs/game/data/`, not kept here).
- `../rs/game/src/wide.rs` draws the picture of 320x180 dots: layers, grass, flowers, leaves, birds, bats, torches, status bar,
  the way down a well, the curtain between lives. It only reads the game's memory and never changes it.
- The translated `draw_object` in `game_code.rs` (not kept here) needs one line at its start:
  `if let Some(w) = &mut g.wide { w.figures.push(g.ix) }`
- `../rs/hdtest` plays the level without a window. `same.sh` plays the same random game with and without the new picture
  and compares the whole memory after every picture. The bench uses the Android version's memory manager, so it notices when that is too small.
- `all.sh` does everything: scenery, packing, test bench.

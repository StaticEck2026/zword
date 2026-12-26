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

# Asterix HD preview

New scenery for the first level, drawn from scratch by code, behind the unchanged game.

- `art.py` draws the sky, clouds, coast, village, woods and bushes; `layers.py` writes them out.
- `level.py` redraws the ground, trees and blocks on the exact shape of the room.
- `up.py` makes the game's own figures larger with clean edges and flat colours.
- `hdbot.py` finds buttons for a run, `hdrec.py` records it, `compose.py` turns it into a widescreen video.

Expects the analysis tools of the folder above and your own copy of the game. No game data is kept here.
The display font is Luckiest Guy (Apache licence), fetched separately.

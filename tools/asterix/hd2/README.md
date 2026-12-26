# The new look for levels 2 to 9

Draws the scenery of worlds 1 to 8 (world 0, the first level, is in `../hd`) and packs it into `game/data/worlds.dat`,
which `../rs/game/src/land.rs` and `wide.rs` show. All shapes come from these scripts; nothing is taken from the
game's pictures. The figures stay the game's own. The packed data follows the game's maps, so it is not in the repository.

- `mat.py` stone, wood, snow, grass and so on; `kit.py` puts them on a room's blocks with rough, rounded edges;
  `land.py` hills, trees and buildings; `things.py` doors, spikes, lamps and other single things
- `back1.py` to `back5.py` the backgrounds in layers; `living.py` what moves by itself (birds, bats, fish, ships, leaves)
- `w1.py` to `w8.py` one world each: which block is made of what, extra decoration, backgrounds and their life
- `pack2.py [WORLD | WORLD.ROOM ...]` packs; repack all worlds after a change in `living.py`; `go.sh` packs and builds the bench
- `all.sh OUT PICTURES SEED...` plays every room at random with and without the new look and compares the game's memory;
  the last column lists moments in which the old picture was seen
- `shot.sh`, `sheet.py`, `try.py`, `view.py`, `vis.py` for looking at single rooms

The scripts expect the exported game data next to them (`../../w`, `rooms.txt`, `rooms.bin`, `maps.bin`).

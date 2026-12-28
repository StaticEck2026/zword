# Blade 3D

The basis of a new 3D ice hockey game: an arena and players modelled in Blender by script, rules in Rust, picture by Godot 4.
For now: five skaters and a goalkeeper a side (or 4, 3, or you alone), face-offs, puck, goals. Not yet: crowd, clock, penalties, offside, icing.

How it plays: movement, turning, stopping, passing and shooting are tuned to times and distances measured in a 16-bit hockey classic
(`rules/core/tests/feel.rs` compares them). None of its code or art is in here.

| | with the puck | without |
|---|---|---|
| A | flip | hook |
| B | pass | switch player (poke if you are the nearest) |
| C | shoot – hold for a slap shot, aim with the stick, B fakes | burst / check, one-timer while a pass is coming |

Face-off: point the stick and press any button as the puck drops. Nobody steers the goalkeepers.

Controller: X A B = A B C, Y camera, START menu. Keys: arrows, Z X C, V, Esc.

* `paint.py` draws the pictures: ice with its lines, goal net, big screen, LED band.
* `arena.py` builds the arena with Blender's Python module (1 unit = 1 m): a 60.96 × 25.91 m rink, boards, glass, safety nets,
  team benches, penalty boxes, two goals, two tunnels, a lower and an upper stand with 10,143 seats, suites, roof, lamps, big screen.
  It writes `out/arena.blend` and `out/seats.json`, the place and direction of every seat – that is where the crowd will sit.
* `bake.py` works out the light once and keeps it in the corners of the faces, so that a tablet need not calculate any lamps.
* `shot.py NAME WIDTH HEIGHT SAMPLES view…` takes pictures in Blender (tv, wide, ice, bench, goal, top, seat).
* `clay.py` models with distances: forms that melt together, get cut and folded, and become a mesh at the end.
* `skater.py`, `retro.py`, `marks.py` make the three skaters to choose from – pro (28,900 triangles), power (30,400), retro (1,700, with painted
  pixels) –, `rig.py` their bones and stances. `lineup.py build` writes `out/skater_KIND.blend` and `.glb`; `lineup.py W H SAMPLES view…` takes
  pictures of them on the ice, `look.py` of one alone.
* `gameman.py` turns the power skater into the player of the game: three finenesses, colour numbers, openness, bones, all in `app/skater.bin`.
  `shirts.py` draws numbers and crests, `letters.py` the lettering, `noises.py` works out the sounds.
* `keeper.py` is the goalkeeper: leg pads, catching glove, blocker, mask, big stick over the same body; `gameman.py keeper` makes `app/keeper.bin`.
* `rules/core/` is the game itself, plain Rust without Godot: skating, puck, sticks, the other players, who keep their positions (`bot.rs`), the goalkeepers (`keeper.rs`: where they stand, how fast they see a shot,
  eleven kinds of save; what they stop is what the body covers at that moment) and the body (`body.rs`:
  every stance is worked out live, so that feet, hands and stick follow what the player does). `cargo test --release` in there.
* `rules/` hands all that to Godot (godot-rust). godot-rust 0.5.6 does not compile for 32-bit tablets, so the app is for 64-bit ones.
* `app/` is the Godot project: `play.gd` the game view, `hud.gd` score board, buttons and menu, `men.gd` the figures, `main.gd` the arena and
  the look round. `sheet.gd` draws stances, `try.gd` plays the whole app with fingers and checks it, `demo.gd` plays scenes for a film.
* `build.sh` does everything in a row.

Good to know:

* The reflection in the ice is the building itself, upside down below half-transparent ice.
* Godot must not simplify the meshes on import (`generate_lods=false`): it drops the points that hold the light.
* Buttons only hear fingers with `emulate_mouse_from_touch=true`.
* `seats.bin` is only packed because of `include_filter="*.bin"`.

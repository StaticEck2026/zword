# Blade 3D – the rink

The basis of a new 3D ice hockey game: an empty arena, modelled in Blender by script and shown live by Godot 4.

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
* `rules/` is the Rust library for the rules of the game, loaded by Godot (godot-rust). For now it only answers; the app shows bottom right
  whether the device runs it. godot-rust 0.5.6 does not compile for 32-bit tablets, so the app is for 64-bit ones.
* `app/` is the Godot project: the arena to look round in, with six cameras, a tour and the three skaters.
* `try.gd` presses all buttons, drags and pinches in the packed app.
* `build.sh` does everything in a row.

Good to know:

* The reflection in the ice is the building itself, upside down below half-transparent ice.
* Godot must not simplify the meshes on import (`generate_lods=false`): it drops the points that hold the light.
* Buttons only hear fingers with `emulate_mouse_from_touch=true`.
* `seats.bin` is only packed because of `include_filter="*.bin"`.

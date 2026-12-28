# Blades of Steel HD

A native Rust version of the NES game (Europe; no emulator) with a new widescreen picture. Work in progress. Needs your own copy of the game as `blades.nes`; no game data is kept here.

- `flow.py`, `gen_rs.py`, `names.py`, `mkdata.py`, `mkr.sh` turn the game's routines and data into Rust (`rs/game`).
- `rs/check` plays the Rust version and the original side by side and compares every picture and the whole memory.
- `rs/look` draws the new picture from what the game remembers; it never changes the game.
- `rs/look/src/moves.rs` watches what happens on the ice (who has the puck, shots, hits, goals) and shows a skater in one of twenty new movements where it fits.
- `art/moves.py` holds these twenty movements as poses. The jointed figure that wears them (`art/doll.py`) is put together from the game's own dots and is therefore not here.
- `art/` draws rink, people, boards and letters by code; `art/pack.py` writes it all into `rs/look/data/art.dat`.
- `rs/bench` plays with random keys and keeps pictures; `CROP=dir` keeps a strip of every new movement, `MOVES=1` lists them.

## Movement (0.3)

`hook.py` (after `gen_rs.py`) hands the skating of the ten men to `rs/game/src/skate.rs`: pushes, glide, edges and brakes
after measurements of a later hockey game; switched off, the game still equals the original. The figures are drawn while playing
by a jointed skater (`rs/look/src/doll.rs`, `body.rs`; keys from `art/poses.py`), and `layers.rs` keeps every picture in
parts with positions finer than a dot, which `Game.java` puts together for each picture of the screen (60, 90, 120 or 144 a second).

## Goalkeepers and turning (0.4)

`rs/game/src/keeper.rs` keeps goal for both sides: it stands between puck and net, reads a shot a little late, picks a save
that suits where the puck will cross, smothers loose pucks and passes on. Players no longer steer the goalkeeper; with the
smooth movement switched off the game still equals the original. `rs/look/src/keeper.rs` draws the figure and its saves.
`tr/keep.py` counts saves in matches, `tr/lab.py` on a shooting range, `tr/kstrip.py` shows the movements as strips.

## Arena, glass, puck and shots (0.5)
- `art/bowl.py`, `art/stands.py`: the stands follow the bend of the rink, the stairs slope with the view, glass all round; chapter 13 holds the stairs, chapter 14 which pane each dot belongs to and what is behind it.
- `rs/game/src/puck.rs`: height of the puck (bounce, bar, boards, glass), shots at nine places of the goal, passes to the mate the pad points at, body checks and hits at the boards as events for picture and sound. Only active in the smooth mode; with it switched off the game stays identical to the original.
- `rs/look/src/boards.rs`: trembling and breaking glass, a man who goes through it, a puck in the stands, shadow, aim marks.
- `tr/hits.py` counts such events per minute, `tr/rnd.py` plays with random buttons, `tr/ev.py` shows a piece of the rink over time.

## Gates, benches and light boards (0.6)
- `rs/look/src/show.rs`: what the players do when the game does not need them, seen only (the match itself is untouched): in through the open gate, warming up over the whole rink, line-up, off at the end of a period, the team that let one in goes to its bench and coach, changes over the boards. Before every face-off each man is back where the game has him. Also benches, coaches and the ice machine, whose two pictures (`zam.npy`) come from the game.
- `rs/look/src/led.rs`: the boards as white screens with moving words, small pictures and seven ways from one to the next; `rs/look/src/lines.rs`: all the lines, to be added to freely.
- `art/stands.py`, `art/rink.py`: long benches, tunnels, gates; chapter 15 tells which lamp each dot of the boards is, chapter 16 holds the ice machine.
- `tr/leds.py` shows the boards over time, `tr/wide.py` whole pictures side by side; `JUMP=1` in the bench reports anybody who moves too far in one picture.

## Fight, dressing room, passes and shots (0.7)
- `rs/game/src/brawl.rs`: the fight with jab, cross, hook, uppercut, haymaker, high and low block, leaning back, taking hold of each other and pulling the shirt over the other man's head. It takes over from `e_a3ab` in the generated `fights.rs` in the smooth mode only; without it the game stays identical to the original. `rs/look/src/brawl.rs` draws it.
- `art/bigdoll.py` cuts head, shirt, shorts and boot out of the game's own big fighter (not here) and adds jointed arms and legs; `art/brawl.py` holds the twenty-four movements as poses (chapter 17).
- `rs/look/src/room.rs`, `art/room.py`: all menus as a dressing room - the coach's board, a door to the rink, eight lockers with the shirts of the teams (chapters 18 and 19). The game's own menus run underneath, only their cursor is read. Up and down now choose on the title too.
- `rs/game/src/puck.rs`: a tap is a wrist shot, holding a slap shot, the shot button before the pass arrives a one-timer; quicker passes that bend a little towards the mate.
- `rs/look/src/net.rs` nets one can see through, `rs/look/src/sky.rs` the camera on its cables and the reflection of the big screen, dither in `art/rink.py`, `art/stands.py`, `art/near.py`.
- `tr/slick.py` passes and shots in numbers, `tr/duel.py` how fights end at each level, `tr/fight.py` and `tr/sheet.py` contact sheets.

## 0.8
* `look/pix.rs`: the last hand on every figure (skaters, goalkeepers, referee, benches, fight, penalty shot). Flat colours, shadows as a chequered pattern counted from the place he stands on so that it goes with him, a dark line that breaks where the light falls, square corners.
* `look/net.rs`: goals of ice hockey again, as the console had them: a roof of two round bows with a bar between, red pipes with a dark side, the net hanging down to a round foot. `art/near.py` (`front_net`): the same goal from the front for the penalty shot.

## The trailer
81 seconds, 1920x1080, 60 pictures a second, cut on the bars of the game's own tunes. Film, clips and sound are not in the repository; they come out of your own copy of the game.
1. `LONG=2400 PART=0/1 TUNES=trl/t blades_bench` plays every tune and sound by its number into a file, `trl/beat.py` measures the bars; `WAV=trl/v.f32 blades_bench 256x240 v/zz_ "0:" 230` for the voice of the title.
2. `LOG=1` in the bench tells phases, saves, goals and broken glass of a match; `trl/look.py` shows moments.
3. `trl/plan.py [draft] [names]` says what is seen when and films it (`trl/film.py`: a camera that follows, captions on tape from `trl/sign.py`, before and after, slow motion, old television), `trl/sound.py` mixes, `trl/join.sh OUT.mp4` puts it together; `trl/sheet.py` to look it over.

# Floodlight Eleven

An original football game for the Mega Drive / Genesis, written in 68000 C and assembly. Teams, players, art, music and
code were all made for this project; nothing comes from another game.

- 11 v 11, 16 invented teams, one or two players, an eight-team knock-out cup, demo matches
- passes, charged shots with bend, headers, slides, fouls, cards, penalties, corners, throw-ins, golden goal in the cup
- 512 KB ROM, no save memory, no mapper, NTSC timing, runs at 60 frames a second

| | With the ball | Without it | Keeper holding it |
|---|---|---|---|
| A | pass | switch player | throw |
| B or C | hold for power, let go to shoot; Up/Down picks a corner | sliding tackle | kick long |

Start pauses. There is no offside.

## Build

`PYTHON=python3 ./build.sh BUILD_DIR` needs `m68k-linux-gnu-gcc` and Python with numpy and Pillow. It draws the art, builds
`BUILD_DIR/floodlight-eleven.bin` and fails if the code could touch a word at an odd address.

## Test scripts (MAME, `tools/`)

`run.sh` plays scripted buttons and takes pictures. `play.lua` is its script; `human.lua` (a simple player) and `pens.lua` load
after it. `soak.lua` leaves demo matches running and reports faults, late frames and stuck matches; `late.lua` says when a
frame was late. `prof.lua` with `prof.py` shows where the time goes. `wav.py` summarises a sound recording.

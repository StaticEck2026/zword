#!/bin/sh
# From nothing to the app. PY: a Python with bpy, numpy and Pillow; GODOT: Godot 4.4.1 with the Android templates.
# GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER and _PASSWORD name the key the app is signed with.
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; GODOT=${GODOT:-godot}; mkdir -p tex out
$PY paint.py                 # ice, net, big screen, LED band
$PY arena.py                 # the arena: out/arena.blend, out/seats.json
$PY bake.py 100              # its light: out/arena.glb, seat.glb, seatfar.glb, seats.bin
$PY marks.py 17; $PY lineup.py build   # number and crest, the skaters: out/skater_*.glb
cp out/skater_*.glb out/arena.glb out/seat.glb out/seatfar.glb out/seats.bin tex/net.png tex/screen.png tex/ribbon.png app/; cp tex/ice4k.png app/ice.png
$GODOT --headless --path app --import
$GODOT --headless --path app --export-release Android "$PWD/out/rink-3d.apk"

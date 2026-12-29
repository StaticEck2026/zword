#!/bin/sh
# From nothing to the app. PY: a Python with bpy, numpy, scipy, scikit-image and Pillow; GODOT: Godot 4.4.1 with the Android templates.
# GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER and _PASSWORD name the key the app is signed with.
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; GODOT=${GODOT:-godot}; mkdir -p tex out
$PY paint.py                 # ice, net, big screen, LED band
$PY arena.py                 # the arena: out/arena.blend, out/seats.json
$PY bake.py 100              # its light: out/arena.glb, seat.glb, seatfar.glb, seats.bin
$PY marks.py 17; $PY shirts.py; $PY letters.py; mkdir -p app/snd; $PY noises.py   # numbers and crests, lettering, sounds
[ -d tex/human ] || { echo "tex/human is missing, see README.md"; exit 1; }
$PY figure.py; $PY suit.py pants sock jersey shirt trousers; for w in player referee keeper driver; do $PY wear.py $w; done; $PY fists.py; $PY machine.py; $PY frost.py; $PY crowd.py; $PY cup.py   # the players: app/skater.bin, keeper, referee, driver; the ice machine, the scratches; the people in the seats, the cup
(cd rules/core && cargo test --release)   # does it still move like it should?
cp out/arena.glb out/seat.glb out/seatfar.glb out/seats.bin tex/net.png tex/screen.png tex/ribbon.png app/; cp tex/ice4k.png app/ice.png
TARGETS="x86_64-unknown-linux-gnu aarch64-linux-android" sh rules/build.sh   # needs NDK=…, the folder of Google's Android NDK
mkdir -p app/lib/linux app/lib/arm64; cp rules/target/x86_64-unknown-linux-gnu/release/librink_rules.so app/lib/linux/; cp rules/target/aarch64-linux-android/release/librink_rules.so app/lib/arm64/
$GODOT --headless --path app --import
$GODOT --headless --path app --export-release Android "$PWD/out/rink-3d.apk"

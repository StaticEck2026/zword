#!/bin/sh
# tools/run.sh ROM OUTDIR SECONDS [mame options]: runs the ROM in MAME without a window
R=$(realpath "$1"); O=$2; S=$3; shift 3; L=$(realpath "$(dirname "$0")/play.lua"); mkdir -p "$O"; cd "$O"; rm -rf snap
timeout 110 /usr/games/mame genesis -cart "$R" -video none -sound none -nothrottle -seconds_to_run "$S" -autoboot_script "$L" -autoboot_delay 0 -snapshot_directory snap -cfg_directory cfg -nvram_directory nv -skip_gameinfo "$@" 2>&1 | grep -v "^Average\|^$"

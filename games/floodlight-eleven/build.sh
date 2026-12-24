#!/bin/sh
# Builds floodlight-eleven.bin. Needs m68k-linux-gnu-gcc, python3 with numpy and Pillow.
set -e
cd "$(dirname "$0")"; B=${1:-build}; mkdir -p "$B"
[ -f "$B/players.bin" ] && [ "$B/art.h" -nt tools/art.py ] || ${PYTHON:-python3} tools/art.py "$B"
F="-m68000 -mstrict-align -O2 -fno-store-merging -ffreestanding -fno-builtin -fno-strict-aliasing -fomit-frame-pointer -nostdlib -fno-pic -no-pie -Wall -Wno-misleading-indentation -Wno-parentheses -Wno-unused-parameter -I$B -Isrc"
m68k-linux-gnu-gcc $F -Wa,-I"$B" -Wl,-T,src/link.ld,--no-warn-rwx-segments,--build-id=none -o "$B/game.elf" src/boot.S src/md.c src/sound.c src/game.c src/main.c "$B/pal.c"
m68k-linux-gnu-objcopy -O binary "$B/game.elf" "$B/game.bin"
${PYTHON:-python3} - "$B/game.bin" "$B/floodlight-eleven.bin" <<'PY'
import sys, struct
b = bytearray(open(sys.argv[1], "rb").read()); n = 1 << max(17, (len(b) - 1).bit_length()); b += b"\xff" * (n - len(b))
b[0x1A4:0x1A8] = struct.pack(">I", n - 1); b[0x18E:0x190] = struct.pack(">H", sum(struct.unpack(">%dH" % ((n - 512) // 2), bytes(b[512:]))) & 0xFFFF)
open(sys.argv[2], "wb").write(b); print("ROM", n // 1024, "KB")
PY
if m68k-linux-gnu-objdump -d -j .text --stop-address=$(m68k-linux-gnu-nm "$B/game.elf" | awk '$3=="ground_t"{print "0x"$1}') "$B/game.elf" | ${PYTHON:-python3} tools/odd.py; then :; else exit 1; fi
m68k-linux-gnu-size "$B/game.elf"

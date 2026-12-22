#!/usr/bin/env python3
"""Rebuild rom.bin from rom.s with ca65 and ld65 (cc65 2.19) and write the
header's checksum."""
import os
import pathlib
import subprocess

here = pathlib.Path(__file__).resolve().parent
os.chdir(here)
subprocess.run(["ca65", "-g", "rom.s", "-o", "rom.o"], check=True)
subprocess.run(["ld65", "-C", "rom.cfg", "rom.o", "-o", "rom.bin", "-Ln", "rom.lbl"], check=True)
rom = bytearray((here / "rom.bin").read_bytes())
# The sum counts the four checksum bytes as $ff, $ff, $00, $00.
total = sum(rom) & 0xFFFF
rom[0x7FDC:0x7FE0] = (total ^ 0xFFFF).to_bytes(2, "little") + total.to_bytes(2, "little")
(here / "rom.bin").write_bytes(rom)
print((here / "rom.lbl").read_text(), end="")
(here / "rom.o").unlink()
(here / "rom.lbl").unlink()

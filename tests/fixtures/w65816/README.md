# 65816 fixture

Everything here was written for zword's tests. Nothing is derived from an existing ROM or program, and the tests only read the bytes.

| File | What it is |
| --- | --- |
| `rom.s` | A 64 KiB image in the layout of a LoROM Super Nintendo cartridge: a reset routine, a table of handlers, routines that return in the carry and that save and restore the register widths, an NMI handler and one routine in the second bank. |
| `rom.cfg` | The linker configuration. |
| `rom.bin` | The assembled image, with a valid header checksum. |
| `build.py` | Rebuilds `rom.bin` with `ca65` and `ld65` (cc65 2.19) and prints the symbol addresses. |

Addresses, from the linker, in the canonical form zword uses (bank `$00` is `$80`): `reset` 0x808000, `main` 0x808016, `clear` 0x80802b, `handler0` 0x808039, `handler1` 0x808040, `handler2` 0x80804a, `handlers` (table) 0x808050, `shared` 0x808058, `below` 0x808060, `narrow` 0x808069, `vblank` 0x80807c, `unused` 0x808084, `mode` (data) 0x808085, `scale` 0x818000.

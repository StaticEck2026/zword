# Super Nintendo and the 65816

Zword reads Super Nintendo / Super Famicom ROMs, which it recognizes by their header, and disassembles and decompiles their WDC 65816 code. It finds functions by following the code from the interrupt vectors through calls and pointer tables.

The sections below say what is supported, what is assumed and what is not there yet.

## Opening a ROM

```sh
# The header says how the ROM is mapped. No options needed.
zword firmware inspect game.sfc
id=$(zword firmware select game.sfc | jq -r .binary_id)

zword decompile "$id" 0xc0f000
zword callers "$id" 0xc0f123
zword sweep-prepare "$id"

# A ROM without a usable header, and code nothing calls directly.
zword firmware select proto.sfc --arch snes-lorom --entry 0x818000
```

| Option | Meaning |
| --- | --- |
| `--arch snes-lorom` | Read the file as LoROM: 32 KiB banks at `$8000`. |
| `--arch snes-hirom` | Read it as HiROM: 64 KiB banks from `$C0`. |
| `--arch snes-exhirom` | Read it as ExHiROM: 64 KiB banks from `$C0`, then from `$40`. |
| `--entry ADDRESS` | An address of code. Repeat it for several. Each becomes a function start. |

A 512-byte copier header in front of the ROM is skipped. `inspect` reports the header fields, whether the checksum is right, the interrupt vectors, and how much code following the ROM reached.

## Addresses

Most ROM bytes are visible at several addresses. Zword uses one for each byte, the one with the high bank number:

| Mapping | Address of file offset 0 | Next bank |
| --- | --- | --- |
| LoROM | `$80:8000` | `$81:8000` |
| HiROM | `$C0:0000` | `$C1:0000` |
| ExHiROM | `$C0:0000`, then `$40:0000` for the bytes after the first 4 MiB | `$C1:0000` |

A call to `$00:8123` in a LoROM game is a call to `$80:8123` in graphs, callers and C-like output. The instruction text keeps the operand as it is encoded: `jsl $008123`. The code of the vectors, which the processor enters in bank `$00`, is shown the same way.

## Register widths

The length and meaning of many 65816 instructions depend on two status bits, M and X, that other instructions change. `A9 34 12` is one instruction with a 16-bit accumulator, and the start of two with an 8-bit one.

Zword follows the whole ROM once from its entry points and carries the two bits (and the decimal bit) through branches, calls, returns, `sep`, `rep`, `php` and `plp`. The text of each instruction that depends on them says which it was read under:

```
sep #$20
lda #$12 ; a8
sta $0202 ; a8
rep #$20
ldx #$1234 ; x16
```

- A callee that returns in more than one state, or never returns, is taken to return in the state it was called in.
- If an instruction is reached with different widths on different paths, the first is used and the function carries a warning.
- An address the trace did not reach is read under a guess: the widths under which its code runs on cleanly. `inspect` lists the addresses in `assumed_widths_at`.
- `jmp (table,x)` and `jsr (table,x)` do not say how long their table is. Zword reads one up to the first of its own targets that lies after it, a zero, an entry that does not point at code, code it already followed, or 256 entries. Every graph that uses a table says that the length is inferred. The targets are functions of their own.
- Code that only a jump reaches is part of the function that jumps to it. When it lies before every function start of its bank, it is a function of its own.

## C-like output

All documented instructions are lifted except the ones listed under [Not supported](#not-supported). Registers print as `w65_a`, `w65_x`, `w65_y`, `w65_s`, `w65_d` and `w65_db`. `w65_db` is the data bank as the address it stands for, so `lda $1f8b` reads `*(uint16_t *)(w65_db + 0x1f8b)`.

### Calls

65816 programs written in assembly follow no common calling convention. Zword assumes the following, and names the convention `w65816` in its results:

- The stack pointer, direct page and data bank come back unchanged.
- A, X and Y may be inputs. A small callee's own code decides which of them it reads.
- A is the result. A value the caller reads from X, Y or a flag after the call is shown as `__result_w65_x()`, `__result_w65_c()` and so on.
- If a small callee's code shows that it leaves A, X or Y alone, or saves it on the stack and restores it, the caller's value is kept.

A function that leaves something of its own in X, Y, the direct page or the data bank, or that ends with a carry it set with `clc` or `sec`, says so after its return and is `partial` for that reason:

```c
return w65_a; /* c = 1: left for the caller, may be a result */
```

A carry left by a compare or by arithmetic is not reported. It may be a result all the same.

## Not supported

- `adc` and `sbc` in decimal mode, and the block moves `mvn` and `mvp`: shown by name, with the registers they change unknown afterwards.
- `brk`, `cop` and `stp`: shown by name.
- Code that pushes an address and returns to it (`pea` ... `rts`) is shown as a return.
- Names for hardware registers. A read of one is an ordinary memory read, so a loop that waits for one looks like a loop over memory.
- Memory mirrors: `$00:0010` and `$7E:0010` are the same byte of work RAM, and Zword treats them as different ones.
- Other processors: the SPC700 sound program, the Super FX, the SA-1's second processor and the DSP chips. SA-1 and other special mappings are not recognized.
- Compressed code or data, and code copied to work RAM and run there.
- `emulate`.
- NES ROMs.

## Correctness

Two checks outside the repository were made when this was written:

- All 256 opcodes, in all four combinations of the M and X bits with three operands each, were disassembled, assembled again with `ca65` (cc65 2.19), and compared byte for byte.
- The lifted form of each modelled instruction was evaluated on 91,641 recorded processor states (native mode) from the SingleStepTests project, and agreed on all of them. Left out are the instructions that are not modelled, and states outside these limits: the stack pointer and the direct page do not run past `$FFFF`, and the index of a jump table, or of a long operand that names ROM through a mirror, stays in its bank.

To repeat the second one, set `ZWORD_65816_VECTORS` to a file with one case a line and run `cargo test --release --lib recorded_processor_states -- --ignored`. The fields of a line are separated by `|`: the opcode; `pbr pc p s a x y d dbr e` before; the memory cells as `address:value` separated by commas; the registers after; and the cells that changed, or `-`. Every number is hexadecimal.

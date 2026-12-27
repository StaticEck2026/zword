# Tools for a native port of a 2005 PC game

`lift` turns the game's own 32 bit program into Rust, one function for each routine; `rs/host` is everything around it
(files straight from the disc image, windows, Direct3D 8 on OpenGL ES 3, DirectSound, DirectInput); `rs/desk` runs it without a screen;
`rs/probe` and `tools/check.py` compare every routine with an emulator.

You need your own disc image. No part of the game is here: `lift` writes `rs/gen` from the program on the disc.

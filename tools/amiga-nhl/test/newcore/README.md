Tests on a newer, WinUAE-based Amiga core (npm: `@emulatorjs/core-puae` with `@emulatorjs/emulatorjs`), run in a headless browser.
It shows faults that FS-UAE 3.1 hides, such as the `FMODE` 2 pictures. `mkdir.sh` builds a test folder, `srv.js` serves it, `run.js` takes
pictures, `sw.py` checks every scroll position (build with a camera sweep). In `GameManager.js` wrap `res.data` in `new Uint8Array()`.

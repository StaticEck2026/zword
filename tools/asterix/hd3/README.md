# The new look for the things in the game and for everything outside of the rounds

- `cap.py 0|1|2` plays the original to the title, menu, map, cards, score and ending and keeps what the console holds then (`cap*.pkl`)
- `scr.py` reads such a moment; `masks.py` finds the people in the old pictures; `scenes.py` (cards before a round), `screens2.py` (title, map),
  `screens3.py` (story, score, game over, ending) draw the new surroundings; all of those shapes come from these scripts
- `pack4.py` packs them with the marks by which each picture is recognised into `game/data/screens.dat`; `../rs/game/src/screens.rs` shows them
- `pack3.py` packs the new pictures of the things in the rounds into `game/data/objects.dat`; `../rs/game/src/objects.rs` shows them; `seen.py` checks them
- `../rs/hdtest/src/bin/screens.rs` is the bench for title, menu, map, cards, score and ending; `sheet.py` shows what it writes; `clip4.py` makes a film

Pictures taken from the game and the packed files are not in the repository.

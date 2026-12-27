# The trailer of Castle of Illusion HD

50 seconds, 1920x1080, 60 pictures a second, cut on the bars of the game's own tunes. The film, the clips and the sound orders are not in the repository; they come out of your own copy of the game.

Work in a folder of its own with the benches `ht`, `soft` and `hear` of `../hd/rust/hdtest` and the `letters.txt` of the signs.

1. `orders.py 81 82 8a` writes the sound orders of the tunes, `mus.py` measures their bars
2. `search.py SEEDS ROOMS` looks for runs worth filming in which Mickey is never hit (`LEN` pictures long, `TO=n` for the names used in `plan.py`); `bosses.py`, `wsearch.py` and `wpick.py` do so for the bosses and the witch. The dragon is filmed in its own hall: `dsearch.py 1000 1250` finds a way in from the room above, `dpick.py 0 420` the best throw (jumping there with `poke:200:23f:80` puts the camera wrong and the dragon has no head)
3. the story, the gate and the rainbow: `ht start 3700 st.raw - deep orders:st.o`, `ht scene:3 1300 h3.raw 0x100000 wait:1 deep`, `ht scene:4 500 h4.raw 0x100000 wait:1 deep`
4. `plan.py` says what is seen when; `film.py` films the clips four at a time (needs `st.raw`, as does `make.py`); `sound.py`, then `make.py OUT.mp4 [draft]`
5. `seen.py`, `blink.py`: is Mickey there in every picture; `over.py`: does a sign cover him; `look.py`, `big.py`: moments to look at

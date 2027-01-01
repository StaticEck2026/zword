# Blade 3D

The basis of a new 3D ice hockey game: an arena and players modelled in Blender by script, rules in Rust, picture by Godot 4.
For now: whole matches of three periods with a clock, sudden-death overtime and a cup for the winners; five skaters and a goalkeeper a side (or 4, 3, or you
alone), two lines that change on the fly over the boards, a crowd of about 9,500 that follows the puck and jumps up at goals, a referee who skates along, whistles, signals and drops the puck, offside, icing, penalties
with the penalty box, power plays and penalty shots, an ice machine in the intervals, a red lamp and a siren at goals. 22 invented players with names, countries and
twelve qualities each. After hard checks tempers rise and two of them may fight. Not yet: instant replay.

How it plays: movement, turning, stopping, passing and shooting are tuned to times and distances measured in a 16-bit hockey classic
(`rules/core/tests/feel.rs` compares them). None of its code or art is in here.

| | with the puck | without |
|---|---|---|
| A | flip; held down: shield the puck | hook |
| B | pass | switch player (poke if you are the nearest) |
| C | shoot – hold for a slap shot, aim with the stick, B fakes | burst / check, one-timer while a pass is coming |
| D | held: shield the puck; a tap: toe drag, a second tap: spin-o-rama | block a shot; fight, when there is a reason to |

Face-off: point the stick and press any button as the puck drops. Nobody steers the goalkeepers.

**Shielding:** he turns his hip or his back to the nearest opponent and keeps the puck on the far side, on the backhand with one hand on the stick and
the other arm out. Sticks hardly get through his body and an ordinary check only pushes him, a hard one still knocks him down, and he can be hooked or held.
He is slower meanwhile, and it costs breath. Pass and shot go straight out of it. The computer does the same when it is pressed and has nowhere to go.

**Moves** (menu, CONTROLS, HOW TO DO THE MOVES; `rules/core/src/tricks.rs`):

| | | |
|---|---|---|
| toe drag | tap D | the puck is pulled across; whoever has just poked or lunged is left standing |
| spin-o-rama | tap D twice | a whole turn round a man, and away with a push |
| drop pass | stick back, B | the puck stays for the mate behind |
| saucer pass | B, or A held and B | over a stick or a leg in the lane; by itself when the lane is barred |
| wraparound | C behind the goal | round the post and tucked in, if the goalkeeper is late |
| tip-in | shoot, and C again while it flies | the mate before the goal gets his blade to it |
| shot block | D without the puck | on a knee or flat on his side |
| diving poke check | B twice | long reach, but he lies there afterwards, and it may trip |
| hip check | C near the man with the puck at the boards | the biggest hit there is; a miss leaves him beaten |

The buttons say so when one is on offer (DROP, WRAP, TIP, DIVE, HIP). The computer does all of them too.

**After a goal** (`rules/core/src/party.rs`): hug at the glass, gloves along the bench, point to the passer and hug, both arms up, on one knee, into the glass, asking the crowd;
rarely, or for a hat-trick or a late winner, one arm up gliding, "who, me?", a fist on one knee; the belly slide only wins overtime. Any button ends it.

**Fights** (menu, THE MATCH: on or off, or start one at once): sticks and gloves are thrown down and stay on the ice. A button appears when there is a reason to fight.

| | apart | holding each other |
|---|---|---|
| A | grab, with the stick away from him duck | throw him down |
| B | jab, stick away: to the body | pull his jersey over his head, or yours back |
| C | hook, cross (stick towards him) or uppercut (away) | punch |

The referee parts them when one is down; both sit two and a half times as long as for a small penalty, and the teams go on with a man less each.

## The computer's men

They were tuned to habits measured in the classic, two computers against each other (`rules/core/tests/habits.rs` prints both):

* The man with the puck makes up his mind about six times a second. He heads for a spot before the goal, shoots often from within ten metres, half as often through somebody, hardly ever from far, and winds up the longer the further away he is. With nobody but the goalkeeper before him he shoots from a distance and passes no more.
* He passes when somebody is in his way, else now and then, to a mate further up or in the zone whom nobody covers, and never across the front of the goal. A pass that comes to a man in the zone is often hit straight on.
* Without the puck one man goes to it: straight, or giving ground between the puck and his goal. The others keep their places. A team behind by one or two goals in the last minute decides faster.
* Running into the man with the puck does not take it off him. That needs a check, a poke, a hook or a stick right on the puck, and for a third of a second after he has got it hardly any stick helps. One who stands still is robbed easily, unless he shields the puck.

## The puck

`rules/core/src/puck.rs` moves the puck as a rigid disc: it has a place, a speed, a turn and a spin, and nothing about its path is played back.

- On the ice it touches with four points of its rim. Flat it glides, on its edge it bites, rolls in a curve and falls over in the end.
- Boards, posts, bar and net each give back their own share. The net is a cloth and bulges where it is hit.
- Blades, skates, legs and bodies are where the drawn players have them, so a shot goes off what you see. A puck too hard to be caught goes off the stick instead.
- The goalkeeper's pads, blocker, glove and body give rebounds of different kinds.
- The debug mode has a page PUCK: how high it bounces, how wild it is, and the rebounds off the goalkeeper.

`rules/core/tests/puck.rs` checks that it gains no more than a trace of energy from nothing (0.4 J per kg at most), stays inside the boards and the net, and comes to lie flat; `touches.rs` counts what happens to it in whole matches.

## The evening (0.26)

The menu (THE MATCH, PRESENTATION) chooses between NEW and CLASSIC; CLASSIC is what 0.25 showed. In the debug mode (page EXTRAS) each of the nine parts has a switch of its own.

| | |
|---|---|
| arena sound (`app/gala.gd`, `noises2.py`) | the hall gets louder the nearer the puck comes to a goal; chants, organ and stamping go with the play; a horn and a song of their own for the home side; your own skates; every sound comes from where it happens |
| replays (`rules/src/film.rs`) | the last nine seconds are kept bone by bone. A goal is shown again in slow motion from two or three of six places: sky camera, behind the net, in the net, the corner, beside the scorer, from above. Any button ends it |
| television (`app/tv.gd`) | score with shots, power play and the marks of a shoot-out; cards for goals, penalties and periods; numbers now and then before a face-off |
| celebrations (`party.rs`) | everybody has his own; the mates come in one after the other; afterwards glove against glove along the bench |
| before the match (`parade.rs`) | the hall goes dark, four spotlights and smoke at the gate, the home side comes out one by one and lines up |
| living ice (`app/scars.gd`) | every cut of a skate and every heap of snow stays where it was made till the ice machine comes |
| cloth, breath, visors | jerseys ripple with the speed, breath in the cold near the camera, visors catch the lamps |
| level after three periods (`duel.rs`) | five minutes more, then a shoot-out: three each, then pair by pair; or until somebody scores; or a draw. SHOOT-OUT NOW is in the menu |
| on a tablet | different short buzzes for hits, posts, shots, saves and goals; a softer stick, a larger reach for the buttons |

`tests/show.rs` and `tests/party.rs` look after the rules of it, parts `w` and `x` of `app/try.gd` after all of it on the screen.

## What the players think (0.25)

The menu (THE MATCH, PLAYER LOGIC) chooses between NEW and CLASSIC. CLASSIC is the play of 0.24, number for number: `cargo run --release --example same` prints
a fingerprint of whole matches, and with every part switched off it is the one 0.24 had. In the debug mode (page LOGIC) each of the ten parts has a switch of its own (`mind.rs`).

| | |
|---|---|
| team systems | fore-check 1-2-2, 2-1-2 or a trap, by score and clock; every part of the game (breakout, rush, attack, middle, defence) has its places, and who is nearest to one and suits it fills it |
| off the puck | from his place to where he is free and open to a pass, a man before the goal, one in the slot, three lanes on a rush with the middle one behind; without it: the man who is free, from the goal's side |
| passing | every mate is weighed: how sure it arrives where he will be, over the sticks if need be, how dangerous he is there, what it costs if it is lost; he may miss a man behind him |
| roles | sniper, playmaker, grinder, enforcer, two-way forward; attacking, stay-at-home or two-way defender, from the twelve qualities |
| legs | breath goes with sprints and battles; tired men are slower; lines change when the puck is safe or far up, whoever is finished goes at the first decent chance |
| goalkeepers | out to meet a far shot, deep when it can go across; rebounds steered aside or held when somebody waits for them; later when men stand in the view |
| human | it takes him a moment to see that the play has turned, longest behind his back; whoever is right before a feint may go for it |
| rules | men get back over the line and mend an offside; a box or a triangle a man short, its own places a man up; roughness decides who fouls |
| battles | pinned at the boards: tap for the puck; B beside a man lifts his stick; men are tied up before the goal |
| match state | press when behind, sit when ahead, and late on a side that trails takes its goalkeeper off for a sixth skater |

After a goal the beaten ones clear off and leave the scorer his corner.

`tests/wits.rs` checks each of them; `--example wits` counts what a match looks like with any mix, `--example above` draws the formations from above, `--example lifts` measures how near the sticks come when one is lifted.

## What bodies, sticks, glass, net and ice do to each other (0.24)
Nothing of this is played back; it comes out of weight, speed and angle.

- **Through nothing** (`puck.rs`, `keeper.rs`): the puck is followed along its whole way in every sixtieth of a second, against posts, pads, blades, legs and boards that move themselves. A slapshot cannot jump over what is in its way.
- **Checks** (`bump.rs`): what two men bring along – weight, speed, angle, whether he saw it coming and how he stands – decides between a sway, a stumble, a fall and nothing. Sticks that meet clack and push each other aside.
- **Giving way** (`shock.rs`): one who is hit stays on his feet and in his movement, but the part that was hit gives way, the rest follows, and he takes himself back. Who goes headlong into the boards takes it with forearms and stick.
- **Sticks** (`rod.rs`): the shaft bends with the load of a shot, a slapshot bends it most; it lies along the boards instead of going through them; rarely one breaks, both pieces stay on the ice and he plays on without until he gets another.
- **Edges**: nobody turns tighter than his skates hold, he leans into the bend, a hockey stop throws snow ahead of the blades; very rarely an edge is lost.
- **Glass** (`app/rink.gd`, `app/glass.gdshader`): a pane that is hit bends, swings and catches the light.
- **Nets** (`cage.rs`, `cloth.rs`): the netting is a cloth of threads, tied to the frame and to the skirt, that catches the puck. A man who runs into the goal hard enough takes it off its pegs; play is stopped and the referee pushes or pulls it back.
- **Ice** (`wear.rs`, `chewed.py`): every stride scrapes it. Worn ice is rougher, slower, and lets the puck hop and stand on its edge; one sees where. The ice machine leaves it new.

The debug mode has a page PHYSICS for all of it. `tests/bump.rs`, `cage.rs`, `net.rs`, `wear.rs`, `shock.rs` look after it, part `t` of `app/try.gd` does so in the running game;
`cargo run --release --example bumps` counts what becomes of bumps (`BODIES=1`: with sticks that can meet), `through` how deep the puck gets into anything, `crash` how hard men run into the goals.

## The LED boards
The boards round the rink are one long LED wall (`app/leds.gd`, `led.gdshader`): eight sections, 1328 x 48 lamps each, reflected in the ice and lighting it. Twenty animations bring the texts in, each with its own way of changing over: SLIDE, ROLL, ICE MACHINE, PUCK, SKATER, SLAPSHOT, TYPE, SCRAMBLE, FLIP, DROP, WAVE, ZOOM, GATES, BLINDS, CHEQUER, SNOW, CRACKED ICE, STRIPES, SPIN and RUN. All sponsors are made up. A goal takes the wall over: GOAL! all the way round, then the scorer's number and name, how many he has tonight, who helped, and the score, over stripes, flames, fireworks, confetti, pucks or lamps.

PAUSE, EDITORS, LED BOARDS is the editor: write, copy, move, delete or switch off texts and choose animation, colour, picture and seconds, with a live picture of the wall on top. EXPORT FILE writes a text file that OPEN FILE takes in again; the lines (`board = ON ; BIG / SMALL ; ANIMATION ; COLOUR ; PICTURE ; SECONDS`) also travel in the debug mode's file, so that they can be made the default.

## The icy fog
Off unless switched on in the debug mode, page FOG (`app/fog.gd`): thin sheets of drifting mist over the ice, lit by the house lights, the goal beams, the alarm lamp and the LED wall, with sliders for how thick, high, patchy, fast, bright, blue and fine it is.

## Falls that nobody drew

Whoever is knocked over falls by himself (`rules/core/src/doll.rs`): eighteen solid parts with their weight, joints that
bend only as far as a body does, muscles that hold a little at first and then let go. He slides on the ice, meets the
boards, the glass, the goal, the other players and himself. At the benches there is no glass: there a hard check sends
him over the boards, on to the bench or the floor behind it, and he climbs back over. Then the usual getting up takes
over from however he lies. In the debug mode there is a page RAGDOLL: on or off, limp or tense, how hard hits throw him,
how far he slides, gravity, stiff joints, and a button that knocks one over to try it. The settings go into the text file
like all others. `rules/core/tests/dolls.rs` throws a man about in 140 ways and with every slider at its ends.

## The two editors
PAUSE, EDITORS. The match is put aside meanwhile and stands as it was afterwards.

**ANIMATION EDITOR** (`app/moves.gd`, `rules/core/src/edit.rs`): 92 moves of players, goalkeepers and the referee, frame by frame. Eight dots on the figure (head, chest, hips, hands, blade, skates) are pulled with a finger, sliders do it finely. Each change is a key at its frame; between keys it goes over smoothly. Keys are copied, pasted and deleted; AS IT WAS shows the move without the changes, UNDO takes steps back. Changes are at once in the match too.

**SCENARIO EDITOR** (`app/scenes.gd`, `rules/core/src/scene.rs`): puts twelve men and the puck on the ice, gives them paths, looks and 28 actions (pass, shot, check, save, is knocked down ...) at any frame, and plays the scene with the game's own physics: puck, checks and falls come out as they would in a match. The same scene always runs the same. FROM THE MATCH NOW makes a scene of the moment the match stands in, MATCH FROM HERE plays on out of a scene.

Both save by themselves. FILES writes a text file (EXPORT) and takes one in (OPEN, PASTE). Put into the game for good, the files are `app/moves.txt` and `app/scenes.txt`:

    move = SHOT                          scene = OVER THE BOARDS
    key = 11 ; hips.up -0.125            length = 420
                                         puck = RED 1
                                         man = BLUE 2
                                         at = 45 ; 5.80 ; -6.00          (frame ; x ; y ; looks to)
                                         do = 78 ; CHECKS HIM ; VERY HARD ; -90.0

Sixty frames are a second, places are metres from the centre spot.

## Recorded moves
Since 0.27 everything a man does is a recorded move; the hand-made ones are gone, and so is the switch between the two. `core/src/reel.rs` picks a move for what a man does (a shot, a check, a save, a signal ...), lines up the moment that matters (the blade on the puck, the fist, the glove) with the rules, and lets one move run over into the next. The springs, the puck on the blade, the lean and the falls work on top of them. `core/src/climb.rs` fits climbing and sitting to the boards and the bench. Only the driver of the ice machine and the referee pushing the goal back have no recording and are worked out in `core/src/moves.rs`.

The recordings are not part of this repository. They are read from `app/moves99.bin` when that file is there: a count, then for every move its group and name (16 bytes each), pictures a second, kind (0 with a stick, 1 goalkeeper, 2 bare hands), the number of frames, and for each frame 46 numbers of 16 bits (39 of the pose, 3 of the way, 3 of the puck, one of marks). `core/src/fit.rs` turns joints of another figure into poses of this one. Without the file the game runs just the same, but the men keep to one plain stance, and the viewer (EDITORS) stays away. The tests run with it when `REEL` names the file.

## The goalkeepers

They go down and spread out: everything wide when somebody is close, the splits, across on the knees, a dive to the side with the arm out, the stick flat
on the ice, one knee against the post while the puck is beside or behind the goal. They go along with a pass to somebody before the goal, get up only when
it is over, and hold on to more pucks. In 480 minutes of computer against computer about one shot in twenty goes in (before 0.10: one in eight).
They are beaten by a quick pass across, by going the wrong way, by a rebound and by a man in their sight. The net is solid for sticks and carried pucks.

**How good they are** is a slider in the debug mode (page GOALIES, GOALKEEPER INTELLIGENCE, 0 to 2, `keen` in the text file). At 1 they play exactly as they always did. Below, they see a shot
later, move slower and let one slip now and then; above, they are sooner and quicker. Goals in 15 minutes of computer against computer: 15 at 0, 10 at 0.5, 6.5 at 1, 5.5 at 1.5, 2.6 at 2
(`rules/core/examples/level.rs` counts them).

Cameras: classic, side on, close up, a camera on cables that flies after the play; in the debug mode also through the eyes of the player, from behind the
goalkeeper and from the referee. In the last four the stick is meant as seen by the camera.

**Debug mode** (menu, DEBUG MODE): sliders for camera, lens (depth of field), ice (reflections, the jumbotron's by itself), skate lines and light while the match goes on or is frozen.
FILE: save it on the tablet, export it as a text file into the folder Download, open such a file, copy or paste it as text.
**To make a text file the standard of the game for everybody, put it into `app/tuning.txt` and build the app.** What is not in the file stays as it was.

Controller: X A B = A B C, L1 or R1 the D button, Y camera, START menu. Keys: arrows, Z X C, F, V, Esc.

* `paint.py` draws the pictures: ice with its lines, goal net, big screen, LED band.
* `arena.py` builds the arena with Blender's Python module (1 unit = 1 m): a 60.96 × 25.91 m rink, boards, glass, safety nets,
  team benches, penalty boxes, two goals, two tunnels, a lower and an upper stand with 10,143 seats, suites, roof, lamps, big screen.
  It writes `out/arena.blend` and `out/seats.json`, the place and direction of every seat – that is where the crowd sits.
* `bake.py` works out the light once and keeps it in the corners of the faces, so that a tablet need not calculate any lamps.
* `shot.py NAME WIDTH HEIGHT SAMPLES view…` takes pictures in Blender (tv, wide, ice, bench, goal, top, seat).
* `clay.py` models with distances: forms that melt together, get cut and folded, and become a mesh at the end.
* The people on the ice are made in the order in which one dresses: first the body, then the kit, then the helmet.
  `person.py` mixes a natural, athletic body and puts it into a stance; `figure.py` keeps the one everybody wears (`tex/figure.npz`).
  `suit.py` and `cloth.py` cut jersey, trousers and socks and let them hang on the body as real cloth in Blender; `gear.py` makes helmet, gloves, boots, laces and
  steel, `sticks.py` the sticks. `wear.py player` puts it all together in three finenesses with colour numbers, openness and bones (`app/skater.bin`);
  `crew.py` is the same for the others: `wear.py referee`, `keeper`, `driver`. `fists.py` makes the bare hands (`app/fists.bin`).
  `guard.py` is the goalkeeper's kit: mask with a cat-eye cage and a clear throat guard, trapper with a laced web, blocker, leg pads. The equipment was modelled
  after looking at photographs of real kit; none of them is in here. Visor and throat guard are a clear mesh of their own (`app/visor.gdshader`), the name on a
  man's back is set from the letters in `app/abc.png` (`shirts.py`).
  Height, weight, skin, hair and beard differ from player to player (`app/men.gd`).
* The players in the app are three men of different build made with Tripo (not part of this repository). `trip.py` takes one apart into what he wears and leads him
  into the stance, `grasp.py` closes his gloves, `dress.py a|b|c` puts him right – whole skate blades, slimmer shoulders, folds and seams, clean gloves, wrists, a stick –
  and writes `app/player_*.bin` with its three pictures (light and dark, which colour of the team, folds), drawn by `app/player.gdshader`. It wants `v/tripo/{a,b,c}.glb`,
  `tripo/ras.c` built as `tripo/ras.so` and meshoptimizer for `tripo/lod.mjs`. Every line gets all three builds, by what the cards say. Without these files everybody is the figure of `app/skater.bin`.
* The goalkeeper (0.20) likewise, from `v/tripo/g.glb`: `tripo/old_keeper.py` and `tripo/field.py` measure the own keeper and how thick the new one is, `keepcut.py` cuts him into jersey, trousers, pads, blocker,
  trapper, mask, cage and face, `keepfit.py` leads each piece into the stance and onto the gear the rules know, `keep.py` closes and paints them and writes `app/player_g.*`. Without that file the app shows `keeper.bin`.
  Helpers: `cc -O3 -march=native -shared -fPIC tripo/zb.c -o tripo/zb.so -lm` for the quick pictures of `tripo/look.py`; `app/saves.gd`, every save on one sheet; `app/keepfilm.gd`, saves of real matches from close by.
* The referee (0.21) likewise, from `v/tripo/r.glb`: `judgecut.py` cuts him along his own seams, `judge.py` eases his fingers, gives him a clear visor and skates of our own, and writes `app/player_r.*`.
  His stripes are not painted: each corner of the shirt carries a count and the shader draws them, so that they stay sharp from close by. Without that file the app shows `referee.bin`.
* The crowd (0.22) is four people made with Tripo – a young man, a big one, a woman and a child (`v/tripo/fans/*.glb`, not part of this repository). `fans.py` (`fans.py see` for the poses only) finds their joints, sets them
  sitting, getting up, with their arms in the air and clapping, makes three finenesses of each (about 2700, 780 and 170 triangles), one shared picture per fineness and the masks by which `app/fan4.gdshader` dyes shirt, trim,
  trousers, hair and skin; it writes `app/crowd4.bin` and `app/fans*`. Without them the app shows the one figure of `crowd.bin` in every seat.
* From 20 metres on (0.23) everybody in the stands is a small picture of himself turned to the camera, in eight poses from seven sides and two heights, painted by
  `farfans.py` from the fine people (`app/fansf*`, also not here); nearer than that `crowd.gd` puts the people themselves there. `extra.py` adds two finenesses to the
  players: one for the usual distance of the camera, one that only throws shadows. `app/parts.gd` counts what each part of the picture costs, `app/cost.gd` what the rules do.
* The ice machine and its driver (0.23) are made with Tripo too: `resurfacer.py` and `driver4.py` put wheels, steering wheel and joints in; without those files the app
  takes `machine.glb` and `driver.bin`.
* `rules/core/src/solid.rs` keeps arms, gloves and sticks out of bodies: every man is a set of capsules, arms are bent round his own trunk, other men and the boards.
  `cargo run --release --example solid` counts how often something is still inside something else.
  Helpers: `app/refsigns.gd`, every signal on one sheet; `app/reffilm.gd`, him in real matches from close by.
* `marks.py` and `shirts.py` draw numbers and crests, `letters.py` the lettering, `noises.py` works out the sounds.
* `crowd.py` models a spectator, sitting and jumping, in three finenesses (`app/crowd.bin`); `fan.gdshader` gives each his clothes, head and movement.
  `cup.py` turns the cup.
* `machine.py` makes the ice machine, `frost.py` the scratches in the ice (`app/frost.png`), `chewed.py` what it looks like when it is worn (`app/chewed.png`).
* `rules/core/` is the game itself, plain Rust without Godot: skating, puck, sticks, the other players, who keep their positions (`bot.rs`), the goalkeepers (`keeper.rs`: where they stand, how fast they see a shot,
  eleven kinds of save; what they stop is what the body covers at that moment), what surrounds the play (`extra.rs`: clock, periods, goals and helpers, line changes, what becomes of a check), the referee and his rules (`law.rs`), who plays and how good each one is (`roster.rs`) and the body (`body.rs`:
  every stance is worked out live, so that feet, hands and stick follow what the player does; `moves.rs`: the rarer moves; `climb.rs`: over the boards; right-handers are worked out as in a mirror). `cargo test --release` in there.
* `rules/core/src/fight.rs` is how a fight goes, `punch.rs` how it looks; `rules/src/gear.rs` the falling sticks and gloves, `hood.rs` the jersey over the head.
* `rules/` hands all that to Godot (godot-rust). godot-rust 0.5.6 does not compile for 32-bit tablets, so the app is for 64-bit ones.
* `app/` is the Godot project: `play.gd` the game view, `hud.gd` score board, buttons and menu, `men.gd` the figures, `main.gd` the arena and
  the look round, `crowd.gd` the people, `scrap.gd` fists, thrown gear and pulled jerseys, `cube.gd` the jumbotron with its copy under the ice, `skycam.gd` the camera on the wire, `interval.gd` the ice machine, `beacon.gd` the red lamps, `tune.gd` what can be adjusted and its text, `lab.gd` the board with the sliders, `lens.gdshader` depth of field and colours. `sheet.gd` draws stances, `try.gd` plays the whole app with fingers and checks it, `demo.gd` plays scenes for a film, `still.gd` takes
  single pictures out of a match, `pace.gd` measures, `poke.gd` and `poke2.gd` look for skates and sticks that stick through the boards.
* `build.sh` does everything in a row.

Good to know:

* The body underneath starts from the free base figure of MakeHuman (its figure, shapes and weights are released as CC0). It is not in here: put the folder `mpfb2` with
  `3dobjs`, `targets` and `rigs` (it is inside the Python package `anny` 0.6.2, `anny/data/mpfb2`) at `tex/human`. Only needed to build the figures anew; the finished ones are in `app/`.
* `rules/core/tests/clear.rs` measures how often the stick goes through the body, by move.
* The reflection in the ice is the building itself, upside down below half-transparent ice; how much of it shows depends on the angle, the scratches and how wet the ice is (`ice.gdshader`).
* Godot must not simplify the meshes on import (`generate_lods=false`): it drops the points that hold the light.
* Buttons only hear fingers with `emulate_mouse_from_touch=true`.
* `seats.bin` is only packed because of `include_filter="*.bin, *.txt"`.

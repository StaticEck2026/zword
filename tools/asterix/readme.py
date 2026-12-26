import glob,os,csv,sys,numpy as np,pickle
P="pkg";n=lambda g:len(glob.glob(P+"/"+g));an=list(csv.DictReader(open(P+"/animations.csv")));dm=list(csv.DictReader(open(P+"/data_map.csv")));pl=list(csv.DictReader(open(P+"/levels/placements.csv")));fu=list(csv.DictReader(open(P+"/code/functions.csv")));ti=list(csv.DictReader(open(P+"/graphics/tiles/tiles.csv"))) if os.path.exists(P+"/graphics/tiles/tiles.csv") else []
unk=sum(int(r["bytes"]) for r in dm if r["what"]=="not used in any test run");nl=sum(int(r["bytes"]) for r in dm if "not logged" in r["what"])
X=dict(anim=len(an),fr=sum(int(r["frames"]) for r in an),bo=n("characters/bosses/*"),en=n("characters/enemies/*"),st=n("characters/story/*"),it=n("items_and_effects/items/*"),ef=n("items_and_effects/effects/*"),fi=sum(r["kind"]!="exit" for r in pl),ex=sum(r["kind"]=="exit" for r in pl),f=len(fu),sub=sum(r["name"].startswith("sub_") for r in fu),comp=sum(int(r["comparisons_c_against_original"]) for r in fu),tested=sum(int(r["comparisons_c_against_original"])>0 for r in fu),unk=unk,pct=100*unk/524288,til=n("graphics/tiles/*.png"),scr=sum(len([f for f in fs if f.endswith(".png")]) for _,_,fs in os.walk(P+"/graphics/screens")),**{k:v for k,v in (a.split("=") for a in sys.argv[1:])})
X={k:(f"{v:,}" if isinstance(v,int) else f"{v:.0f}" if isinstance(v,float) else v) for k,v in X.items()}
open(P+"/README.txt","w").write("""ASTERIX (Sega Master System, Europe, revision A)
Everything in the cartridge, taken apart

characters/        Asterix, Obelix and Dogmatix (all their moves, both
                   directions), %(bo)s boss folders, %(en)s enemies and hazards and
                   %(st)s story, title and map figures. Each has single pictures,
                   a sheet and moving GIFs.
items_and_effects/ %(it)s items and %(ef)s effects, in the same form.
animations.csv     All %(anim)s animations with their %(fr)s pictures.
levels/            All 124 rooms of the 8 worlds and the Dogmatix bonus stage:
                   picture, picture with figures, items and exits, map numbers
                   and blocks. placements.csv lists %(fi)s figures and items and
                   %(ex)s exits with their positions.
graphics/          screens (notices, story, title, map, points, game over,
                   ending; %(scr)s pictures) and tiles (%(til)s sheets, 7,708 tiles).
sound/             31 tunes and 32 effects as MP3 and as VGM (the original
                   sound chip commands). sounds.csv lists them.
text/              Every line of text in English and French, with its place in
                   the cartridge.
code/              %(f)s routines as C and as assembly. See code/README.txt.
full_listing.asm   All 524,288 bytes in order: code as assembly, the rest as
                   named data. This is the complete record.
data_map.csv       What each part of the cartridge is.

Checks
- The C code was run beside the original game: %(comp)s comparisons of
  single routines, and %(whole)s pictures of play over all rooms. Memory,
  graphics and sound commands were the same.
- full_listing.asm gives back the exact cartridge file.
- The rooms, characters and screens were looked over by eye.

Limits
- The names of enemies, items, worlds, tunes and routines are mine. The
  cartridge holds none.
- The colours are those of the place where a figure was seen. A few figures
  appear in several places with other colours.
- %(unk)s bytes (%(pct)s%%) were never used in any test; what they are for is not
  known.
- %(sub)s routines have a number instead of a name (sub_...).
- No use was found for 6 tunes (8B, 8C, 8F, 9D, 9E, 9F).
- Some kinds (0E, 59, 61, 6D, 74, 76, A8, B3) are invisible helpers, so they
  have no picture. On the maps they are a pink box with their number. Two
  more, 94 and 96, appeared too briefly to export.
- Tunes that repeat are cut to 3 minutes as MP3. The VGM files are complete.
- The sound was checked by measurement, not by listening.
- The game runs at 50 pictures a second, as on a European console. The GIFs
  and the sound have that speed.

The game is copyrighted. Keep this for personal study; do not republish it.
"""%X)
open(P+"/code/README.txt","w").write("""Asterix (Master System): the code

c/bank_00_main.c       starting up, game states, screens, rooms, main loop
c/bank_01_game.c       blocks, items, map, text, ending
c/bank_02_sound.c      music and sound effects
c/bank_09_enemies_2.c  enemies and bosses, part 2
c/bank_11_player.c     Asterix, Obelix and Dogmatix
c/bank_14_figures.c    figures of the title, map and ending
c/bank_15_enemies_1.c  enemies and bosses, part 1
c/table_jumps.c        which routine belongs to which address
c/machine.c            the console around the game: memory, stack, video chip
c/asterix.h            shared definitions
functions.csv          every routine: name, place, size, number of comparisons
disassembly.asm        the same code as assembly, with the same names

WHAT THIS IS
Not the original source. A cartridge holds no names or comments, so the names
are mine. sub_0A1B2 means the job of that routine was not worked out.

The C compiles (gcc -std=gnu99 -c *.c). It is not yet a game you can start: it
needs a program around it. The playable version is the separate Rust one.

READING THE C
a, b, c, d, e, h, l   the processor's registers; bc, de, hl are pairs of them
ix                    usually the figure being worked on
M(address)            one byte of memory; R() and W() read and write two
zf, cf, sf            last result was zero / had a carry / was negative
skip_caller           the routine that called this one must stop as well

A FIGURE (32 bytes each, from 0xC340; the player is at 0xC200)
+0 kind   +2 animation list   +5 picture number   +8 direction
+0x0A/B height   +0x0C/D across   +0x0E/F speed down   +0x10/11 speed across
+0x18 step

SOME MEMORY PLACES
C060 game state   C090 world   C091 round   C092 room   C087 Asterix or Obelix
C08C keys   C08F lives   C09A energy   C09E items   C08B potions
C0B6 two players   C0B8 language   C20B height   C20D across   DC04 sound to play

WHERE TO START
main_loop runs one game state after another. state_03_play is the game itself.

HOW IT WAS CHECKED
%(tested)s of the %(f)s routines were each run beside the original from many game
situations and gave the same result. The start-up and waiting routines, which
never return on their own, were checked as part of the whole game. The rest
did not come up in play during that test; functions.csv shows which.
"""%X)
print(X)

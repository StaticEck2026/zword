import os,glob,shutil,zipfile,sys
from concurrent.futures import ProcessPoolExecutor
from lib import *
from PIL import ImageDraw,ImageFont
P="out/";C=P+"complete/"
def prep():
    d=C+"screenshots/";shutil.rmtree(d,ignore_errors=True);os.makedirs(d);n=0
    for tag,g in(("intro","o_no"),("game","o_a"),("arena0","o_ar0"),("arena1","o_ar1"),("arena2","o_ar2"),("arena3","o_ar3"),("arena4","o_ar4"),("arena5","o_ar5")):
        k=0;prev=None
        for f in sorted(glob.glob("emu/%s/wcw_/*.png"%g)):
            a=np.asarray(Image.open(f).convert("RGB"))
            if a.mean()<4 or a.mean()>225 or (prev is not None and abs(a.astype(int)-prev).mean()<2):continue
            prev=a.astype(int);k+=1;n+=1;Image.fromarray(a).save(d+"%s_%02d.png"%(tag,k),optimize=True)
    print("screens",n)
    ft=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",12) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
    from wmake import still
    S=Image.new("RGB",(11*130,7*224),BG);q=ImageDraw.Draw(S)
    for i,c in enumerate(CH):
        x,y=i%11*130,i//11*224;me,sc=M_(c);S.paste(Image.fromarray(still(me,sc,130,200,215)),(x,y));q.text((x+65,y+202),c["name"][:20],fill=(255,255,255),font=ft,anchor="ma")
    S.save(P+"roster.png")
    for f in glob.glob(P+"wrestlers/*/done"):os.remove(f)
    COPY="\nThe game, its art, sound, names and likenesses belong to their owners. These\nfiles come from your own ROM, for personal study. Please do not publish them.\n"
    JNT="Part names (pelvis, forearm and so on) are mine; the ROM has only numbers.\n"
    open(C+"README.txt","w").write("""WCW/nWo Revenge (USA, Nintendo 64): everything found in the ROM

code/       c/    C-like code of 1288 functions, made by Zword
            asm/  complete assembly of the three code parts (main, menus, match)
            bin/  the same three parts as raw bytes
            functions.csv  address, size and status of every function
graphics/   images/             menus, logos, portraits, backgrounds
            effects_and_masks/  fire, smoke, lightning, dust (grey, as stored)
            textures/           textures of the 3D models, in the colours used
            fonts/              the two fonts
models/     glb/   all 665 models as 3D files, plus pictures of them
            costumes_*.png  all 147 costumes
scenes/     arenas/           the 6 match arenas, 3D files and pictures
            entrance_stages/  the 6 entrance stages, the intro truck, Sting busts
sound/      in the music and sound-effects zips: 21 songs, 210 effects, 201 samples
text/       all_text.csv, credits.txt, wrestlers.csv
data/       (in revenge-data.zip)
            files/  all 7657 files of the game, unpacked
            file_index.csv  where each file is in the ROM and what it is
            rom_map.csv     what every part of the ROM holds
screenshots/  pictures from the running game

Things to know
- The C-like code is for reading and does not compile. 205 functions are
  marked complete; 1083 are partial, which means Zword is unsure of something in
  them, often floating point. The assembly is complete, so check that when in doubt.
- Functions have no names in a ROM, so they are named by address.
- GLB files open in Blender, Windows 3D Viewer and most 3D programs.
- Arenas were read from the running game, so the crowd is caught in one position.
- Entrance pictures show all pieces, also ones that fly in. _base leaves them out.
- The explosion and smoke textures 1000 to 1024 are grey, because I did not find which
  palette goes with which. In textures.csv, "palette chosen by file order" is a guess.
"""+"- "+JNT+COPY)
    open(C+"code/README.txt","w").write("Zword's C-like code (c/), full assembly (asm/), raw bytes (bin/).\nmain = always loaded at 80000400. menus and match = loaded at 80090000, one at a time,\nso the same address can mean two different functions.\nmips32_r4 to r7 are the first four arguments, r29 is the stack pointer.\nThis is not the original source and does not compile.\n")
    os.makedirs(P+"soundpkg",exist_ok=True)
    open(P+"soundpkg/README.txt","w").write("""WCW/nWo Revenge sound

music/     21 songs, MP3 and MIDI. Looping songs play through at least twice and fade
           out; two are cut at 7 minutes. music.csv lists them.
effects/   210 sound effects as WAV. 12 loop forever in the game and are
           cut at 20 seconds. Number 000 is silent. effects.csv lists them.
samples/   201 raw instrument and effect sounds (54 music, 147 effects). samples.csv has
           loop points. 17 are not used by anything I played; their speed is a guess.

The game has no song or effect names, only numbers. The music was made by my copy of the
game's music player. Against the real one, notes, instruments, stereo and
velocity matched in 7193 of 7193 checks on 4 songs; volume differed in 152
of them, for a moment at the start or end of notes. The game's
echo, if it uses any, is not included. MIDI files hold the notes only, not the sounds.
"""+COPY)
    open(P+"README_animations.txt","w").write("""WCW/nWo Revenge animations

gif/     all 4017 motions as GIF, in 3264 files. A name with a plus, such as
         4652+4653.gif, is a move with attacker and receiver together.
3d/      the same 4017 motions as skeleton animations on a body (GLB, for Blender).
         Each animation has the number of its motion.
animations.csv   length, partner and how many wrestlers use each motion

Motions run at the game's own speed. In the single GIFs the body is a wrestler who uses
the move, or Bret Hart where it is shared. The game has no move names, only numbers.
"""+COPY)
    open(P+"README_wrestlers.txt","w").write("""WCW/nWo Revenge wrestlers: one folder each, 76 in all

NAME.glb            3D model in attire 1 with skeleton and ALL of this character's motions
NAME_attire2-4.glb  the other three attires
attires.png         the four attires, front and back
body_parts.png      every body part alone, front and back
heads_and_masks.png if there is more than one head
textures/           the textures of all four attires
gifs/               moves shared by at most four characters, plus two extra motions
moves.csv           every move: slot, motion number, partner, matching GIF
parts.csv           model and texture of every part
profile.json        name, height, weight, size and settings

GIFs of moves shared by many wrestlers are in the revenge-animations-gif zips. The viewer plays
any motion on any wrestler. Move slots are numbers: the game has no move names. The two
extra motions are the ones stored next to the wrestler's name; I did not confirm their use.
"""+JNT+"Spellings of names are as in the game.\n"+COPY)
def z(a):
    name,items=a
    with zipfile.ZipFile(P+name,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as h:
        for src,dst in items:
            if os.path.isdir(src):
                for r,_,fs in os.walk(src):
                    for f in sorted(fs):p=os.path.join(r,f);h.write(p,os.path.join(dst,os.path.relpath(p,src)),zipfile.ZIP_STORED if f.endswith((".mp3",".gif",".png")) else None)
            else:h.write(src,dst)
    with zipfile.ZipFile(P+name) as h:bad=h.testzip();n=len(h.namelist())
    return name,round(os.path.getsize(P+name)/1e6,1),n,bad
if __name__=="__main__":
    prep();W=sorted(glob.glob(P+"wrestlers/*"));J=[]
    J.append(("revenge-complete.zip",[(C+x,"revenge-complete/"+x) for x in("README.txt","code","graphics","models","scenes","text","screenshots")]))
    J.append(("revenge-data.zip",[(C+"data","revenge-complete/data")]))
    M=sorted(glob.glob(C+"sound/music/*"));sr=[(P+"soundpkg/README.txt","revenge-sound/README.txt")];CS=[(x,"revenge-sound/"+os.path.basename(x)) for x in glob.glob(C+"sound/*.csv")]
    for n,L in(("1",[x for x in M if int(os.path.basename(x)[:2])<12]),("2",[x for x in M if int(os.path.basename(x)[:2])>=12])):J.append(("revenge-music-%s.zip"%n,sr+CS+[(x,"revenge-sound/music/"+os.path.basename(x)) for x in L]))
    J.append(("revenge-sound-effects.zip",sr+CS+[(C+"sound/effects","revenge-sound/effects"),(C+"sound/samples","revenge-sound/samples")]))
    def split(tag,L,head,sub,lim):
        g=[];t=0;n=0;o=[]
        for x in L+[None]:
            s=0 if x is None else sum(os.path.getsize(os.path.join(r,f))*(.42 if f.endswith(".glb") else 1) for r,_,fs in os.walk(x) for f in fs) if os.path.isdir(x) else os.path.getsize(x)
            if x is None or t+s>lim:o.append(g);g=[];t=0
            if x:g.append(x);t+=s
        for g in o:k=[os.path.basename(x)[:2 if sub=="" else 4] for x in g];J.append(("%s-%s-%s.zip"%(tag,k[0],k[-1]),head+[(x,head[0][1].split("/")[0]+"/"+sub+os.path.basename(x)) for x in g]))
    split("revenge-animations-gif",sorted(glob.glob(P+"anim/*.gif")),[(P+"README_animations.txt","revenge-animations/README.txt"),(P+"anim_index.csv","revenge-animations/animations.csv")],"gif/",44e6)
    J.append(("revenge-animations-3d.zip",[(P+"README_animations.txt","revenge-animations/README.txt"),(P+"anim_index.csv","revenge-animations/animations.csv"),(P+"anim3d","revenge-animations/3d")]))
    split("revenge-wrestlers",W,[(P+"README_wrestlers.txt","revenge-wrestlers/README.txt"),(P+"roster.png","revenge-wrestlers/roster.png")],"",44e6)
    for r in ProcessPoolExecutor(4).map(z,J):print(*r)

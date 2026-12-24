import json,os,subprocess,struct,wave,csv,shutil,numpy as np
from concurrent.futures import ThreadPoolExecutor
O="O/pkg/sound/";mk=lambda x:(os.makedirs(O+x,exist_ok=True),O+x)[1]
SONG={("HERO",0):"title_music",("HERO",1):"title_music_version_2",("HERO",2):"title_music_version_3",("HERO",3):"title_music_version_4",("HERO",4):"title_music_version_5",("MENU",0):"menu_music"}
USE={1:"loud_crowd_unused",3:"goal_cheer",4:"after_goal_cheer",6:"match_crowd",7:"match_crowd_2"}
FX={15:"whistle",18:"whistle_2",37:"kick",40:"kick_2",16:"ball_hits_something",44:"ball_hits_something_2",39:"ball_hits_something_3",49:"tackle",38:"player_action",4:"goal_moment",22:"bench",55:"crowd_chant_1",56:"crowd_chant_2",58:"crowd_chant_3",62:"crowd_chant_4"}
J=[];m=mk("music/");c=mk("crowd/");e=mk("effects/")
w=csv.writer(open(O+"sounds.csv","w"));w.writerow("file bank number seconds what_it_does loops_back_to_second".split())
for b,k,n,sec,end,l0,pk,ch in json.load(open("w/snd_song.json")):
    if pk<.003:continue
    src="w/snd/%s_song_%02d.wav"%(b,n);nm=SONG.get((b,n)) or "crowd_%02d%s"%(n,"_"+USE[n] if n in USE else "");d=m if b!="SFX" else c
    fade=["-af","volume=%.2f,afade=t=out:st=%.2f:d=4"%(min(3,.9/pk),sec-4)] if end!="ends" and sec>10 and b=="SFX" else ["-af","volume=%.2f"%min(3,.9/pk)]
    J.append(["ffmpeg","-y","-loglevel","error","-i",src]+fade+["-b:a","192k",d+nm+".mp3"]);w.writerow([os.path.relpath(d+nm+".mp3",O),b,n,sec,end if end!="limit" else "long; cut here",l0 if end=="loops" else ""])
for b,k,n,sec,end,l0,pk,ch in json.load(open("w/snd_fx.json")):
    if pk<.003:continue
    nm="effect_%02d%s.wav"%(n,"_"+FX[n] if n in FX else "");w.writerow(["effects/"+nm,b,n,sec,"held until stopped; cut here" if end=="limit" else end,""])
    if end=="limit":J.append(["ffmpeg","-y","-loglevel","error","-i","w/snd/SFX_fx_%02d.wav"%n,"-t","10","-af","afade=t=out:st=9:d=1",e+nm])
    else:shutil.copy("w/snd/SFX_fx_%02d.wav"%n,e+nm)
with ThreadPoolExecutor(3) as ex:list(ex.map(lambda a:subprocess.run(a,check=True),J))
R=lambda f:open("un/sound/"+f,"rb").read()
q=mk("samples/");iw=csv.writer(open(O+"instruments.csv","w"));iw.writerow("bank instrument sample_file sample_offset volume start_word length_words loop_start_word loop_length_words".split())
for b,sng,ins in(("title",R("HERO.SNG"),R("HERO.INS")),("menu",R("MENU.SNG"),R("MENU.INS")),("effects",R("SFX.SNG"),R("SFX.IN1")+R("SFX.IN2"))):
    n=struct.unpack(">I",sng[8:12])[0]//32;ins=ins[4:];I=[struct.unpack(">3I10H",sng[12+32*i:44+32*i]) for i in range(n)];of=sorted({x[0] for x in I if max(x[6],x[8])>1})+[len(ins)]
    for a,z in zip(of,of[1:]):
        z=min(z,a+2*max(max(x[5]+x[6],x[7]+x[8]) for x in I if x[0]==a));f="%s_sample_%06x.wav"%(b,a)
        v=np.frombuffer(ins[a:z],np.int8).astype(int);ww=wave.open(q+f,"wb");ww.setparams((1,1,16574,0,"NONE",""));ww.writeframes((v+128).astype(np.uint8).tobytes());ww.close()
    for i,x in enumerate(I):
        if max(x[6],x[8])>1:iw.writerow([b,i,"%s_sample_%06x.wav"%(b,x[0]),x[0],x[4],x[5],x[6],x[7],x[8]])
for r,_,f in os.walk(O):print(r,len(f),sorted(f)[:8])

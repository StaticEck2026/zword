import sys,os,csv,subprocess,json
from snd import *
M={0x81:"Dogmatix bonus stage",0x82:"World map",0x83:"Dark caves and cellars",0x84:"Desert and temple",0x85:"Points are counted",0x86:"Boss fight or small room",0x87:"Forest and town walls",0x88:"Ending",0x89:"Snow and sea",0x8a:"Ice water",0x8d:"Time is up",0x8e:"Losing a life",0x90:"Mountain edge",0x91:"Round 7 outside",0x92:"Mountains",0x93:"Forest with Obelix",0x94:"Boss is beaten",0x95:"Round clear",0x96:"Town and ships",0x97:"Forest small room",0x98:"Chariot race",0x99:"Pyramid",0x9a:"Story",0x9b:"Caesars castle",0x9c:"Title"}
E={0xa0:"Asterix jumps",0xa1:"Obelix jumps",0xa2:"Hits a hard block",0xa3:"Player is hurt",0xa4:"Block or pot breaks",0xa5:"Throws a potion",0xa6:"Enemy throws",0xa7:"Jump from a spring",0xa8:"Into a pipe or door",0xa9:"Story picture lands",0xaa:"Dogmatix gets a bone",0xac:"Title letters land",0xae:"Enemy is knocked out",0xb0:"Menu marker",0xb1:"Extra life",0xb2:"Time hurry flash",0xb3:"Food or coin",0xb4:"Points tick",0xb5:"Pick something up",0xb6:"Bubble",0xb7:"Water rises and falls",0xb9:"Next room",0xba:"Potion bursts",0xbb:"Arrow sign",0xbc:"Boss is hit",0xbd:"Time is running out",0xbe:"Title scene humming",0xbf:"Title scene background"}
out=sys.argv[1]+"/sound";job=int(sys.argv[2])
if __name__=="__main__":
    for d in("mp3","vgm"):os.makedirs(out+"/"+d,exist_ok=True)
    ONLY=[int(x,16) for x in sys.argv[3:]]
    L=[0x92,0x87,0x89,0x96]+[n for n in list(range(0x81,0xa0))+list(range(0xa0,0xc0)) if n not in(0x92,0x87,0x89,0x96)];rows=[]
    for n in ONLY or L[job::4]:
        mus=n<0xa0;nm=M.get(n) or E.get(n,"no use found in the game");fr,lp=frames(n,50*1700)
        if not mus and len(fr)>50*20:fr=fr[:50*15];lp=None
        base=("music_%02d_"%(n-0x80) if mus else "effect_%02d_"%(n-0x9f))+nm.replace("'","").replace(",","").replace(" ","_")
        open("%s/vgm/%s.vgm"%(out,base),"wb").write(vgm(fr,lp,nm))
        tmp="tmp%d.wav"%job
        if lp:
            Ln=lp[1]-lp[0];
            if lp[0]+2*Ln>50*200:
                f2=fr[:50*180];t,pk=wav(f2,None,tmp);af=["-af","afade=t=out:st=%.1f:d=5"%(t-5)]
            else:t,pk=wav(fr,lp,tmp,2);af=[]
        else:t,pk=wav(fr,None,tmp);af=[]
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp]+af+["-b:a","128k" if mus else "96k","%s/mp3/%s.mp3"%(out,base)],check=True)
        rows.append([base,"music" if mus else "effect","0x%02X"%n,nm,round(t,1),"" if not lp else round(lp[0]/FPS,2),"" if not lp else round(lp[1]/FPS,2),pk])
    json.dump(rows,open("snd%d.json"%(job+10*bool(ONLY)),"w"));os.path.exists("tmp%d.wav"%job) and os.unlink("tmp%d.wav"%job)

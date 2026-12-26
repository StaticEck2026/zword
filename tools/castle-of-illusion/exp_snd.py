import sys,os,csv,subprocess,json
from snd import *
M={0x81:"Title and story",0x82:"The Enchanted Forest",0x83:"Toyland",0x84:"The Dessert Factory",0x85:"The Library",0x86:"The castle halls",0x87:"The Clock Tower",0x88:"The Castle",0x89:"Credits",0x8a:"Boss fight",0x8b:"Mizrabel's tower",0x8c:"Continue screen",0x8d:"Rainbow gem won",0x8e:"The gems make the rainbow",0x8f:"Mickey loses a try",0x90:"The Castle, room 5",0x91:"Mizrabel is defeated",0x92:"The Library, room 7"}
E={0xa0:"Mickey jumps",0xa1:"Mickey is hurt",0xa3:"Tea splash",0xa4:"Climbing or swimming",0xa5:"Pick something up",0xa6:"Throw",0xa7:"Gate opens",0xa8:"Bounce attack",0xa9:"Door slams",0xaa:"Falling over",0xab:"Door closes",0xac:"Knight falls apart",0xad:"Dragon",0xae:"Heavy thump",0xaf:"Enemy or boss defeated",0xb1:"Dessert boss",0xb2:"Boss is hit",0xb3:"Gems fly off",0xb4:"Gem appears or bubble pops",0xb5:"Door unlocks",0xb6:"Power star",0xb7:"Coin",0xb8:"Cake",0xb9:"Block breaks",0xba:"Pause",0xbc:"Time is running out",0xbf:"Extra try",0xc0:"Points are counted",0xc2:"Boss helper",0xc3:"Menu cursor"}
out=sys.argv[1]+"/sound";job=int(sys.argv[2])
if __name__=="__main__":
    for d in("mp3","vgm"):os.makedirs(out+"/"+d,exist_ok=True)
    L=[0x92,0x87,0x89,0x88]+[n for n in list(range(0x81,0x93))+list(range(0xa0,0xc5)) if n not in(0x92,0x87,0x89,0x88)];rows=[]
    for n in L[job::4]:
        mus=n<0xa0;nm=M.get(n) or E.get(n,"no use found in the game");fr,lp=frames(n,60*1700)
        base=("music_%02d_"%(n-0x80) if mus else "effect_%02d_"%(n-0x9f))+nm.replace("'","").replace(",","").replace(" ","_")
        open("%s/vgm/%s.vgm"%(out,base),"wb").write(vgm(fr,lp,nm))
        tmp="tmp%d.wav"%job
        if lp:
            Ln=lp[1]-lp[0];
            if lp[0]+2*Ln>60*200:
                f2=fr[:60*180];t,pk=wav(f2,None,tmp);af=["-af","afade=t=out:st=%.1f:d=5"%(t-5)]
            else:t,pk=wav(fr,lp,tmp,2);af=[]
        else:t,pk=wav(fr,None,tmp);af=[]
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp]+af+["-b:a","128k" if mus else "96k","%s/mp3/%s.mp3"%(out,base)],check=True)
        rows.append([base,"music" if mus else "effect","0x%02X"%n,nm,round(t,1),"" if not lp else round(lp[0]/60,2),"" if not lp else round(lp[1]/60,2),pk])
    json.dump(rows,open("snd%d.json"%job,"w"));os.path.exists("tmp%d.wav"%job) and os.unlink("tmp%d.wav"%job)

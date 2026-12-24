"""Sound, music, text, code listing, raw files, data map."""
from common import *
from disrec import SND
import csv,os,sys,struct,wave,subprocess,shutil,json,concurrent.futures as cf,pickle
O="O/lion-king-dos/"
SONG=["lion1","lion2","lion3","lion4","lion5","lion6","lion7","lion9","hoohah","lion10","bugtoss","bughunt","continue","death","title"]
def sound():
    d=O+"sound/effects/";os.makedirs(d,exist_ok=True);ids={v:k for k,v in SND.items()};rows=[]
    for f in sorted(os.listdir("raw")):
        if "." in f: continue
        a=open("raw/"+f,"rb").read();w=wave.open(d+f+".wav","wb");w.setnchannels(1);w.setsampwidth(1);w.setframerate(12604);w.writeframes(a);w.close()
        rows.append([ids.get(f,""),f,len(a),round(len(a)/12604,2),"effects/"+f+".wav"])
    csv.writer(open(O+"sound/effects.csv","w")).writerows([["sound_id","name","samples","seconds","wav"]]+sorted(rows,key=lambda r:(r[0]=="",r[0])));print("effects",len(rows),"no id",[r[1] for r in rows if r[0]==""])
def music():
    d=O+"sound/music/";os.makedirs(d,exist_ok=True);F={f.lower():f for f in os.listdir("raw") if f.upper().endswith(".AMF")}
    tb=struct.unpack_from("<11H",D,0x55081-B);use=collections.defaultdict(list)
    for i,s in enumerate(tb[:10]): use[SONG[s]].append(PN[i])
    use["continue"].append("Continue screen");use["death"].append("Game over");use["bugtoss"].append("Bug Toss bonus");use["bughunt"].append("Bug Hunt bonus");use["title"].append("Title and ending")
    def go(f):
        n=f[:-4];s=F[f];shutil.copy("raw/"+s,d+s)
        r=subprocess.run(["ffmpeg","-y","-loglevel","error","-i","raw/"+s,"-t","600","-c:a","libvorbis","-q:a","5",d+n+".ogg"],capture_output=True,text=True)
        q=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",d+n+".ogg"],capture_output=True,text=True).stdout.strip()
        t=open("raw/"+s,"rb").read()[4:36].split(b"\0")[0].decode("latin1");return [SONG.index(n) if n in SONG else "",n,t," / ".join(use.get(n,[])),round(float(q or 0),1),s,n+".ogg",r.stderr[:80]]
    with cf.ThreadPoolExecutor(4) as p: R=sorted(p.map(go,sorted(F)),key=str)
    csv.writer(open(O+"sound/music.csv","w")).writerows([["song_number","name","title_in_file","played_in","seconds","module","ogg"]]+[r[:7] for r in R]);print(*R,tb,sep="\n")
if __name__=="__main__": globals()[sys.argv[1]]()

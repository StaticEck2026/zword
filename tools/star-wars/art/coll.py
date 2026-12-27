"""every screen outside the levels as it really appears: palettes and sprites"""
import os
import subprocess,glob
from concurrent.futures import ThreadPoolExecutor
from st import *
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
def run(q):
    st,n,env=q;d=R+"dump/s%s"%st;os.makedirs(d,exist_ok=True);f="/tmp/cl%s.old.raw"%st;r=subprocess.run([R+"rs/target/release/bench",str(st),str(n),"e1",f,"1000000",""],capture_output=True,text=True,env=dict(os.environ,SURVEY="12",DUMP=d,**env));os.path.exists(f) and os.remove(f);return d,{int(l.split()[0]):l.split()[1:] for l in r.stdout.split("\n") if l}
jobs=[(s,1900,{}) for s in(1,18,30,31,34,38,48,67,69,73)]+[(63,1500,{}),(75,3000,{}),(76,14000,{}),(47,1400,{}),(9999,4950,dict(PASSIVE="2"))]
if __name__=="__main__":
    with ThreadPoolExecutor(4) as p:res=list(p.map(run,jobs))
    _,scr=all_();sig=[(n,np.frombuffer((d+bytes(1024))[:1024],"u1")) for n,_,_,d in scr];found={}
    for d,info in res:
        for f in sorted(glob.glob(d+"/*.bin")):
            k=int(os.path.basename(f)[:6]);
            if k not in info or info[k][0]=="8460" or (d.endswith("9999")==False and k<1300):continue
            s=St(f);
            if not s.lines[60][2]&0x18 or max(s.col[:16])<0x10:continue
            for nt in(0,1):
                m=np.frombuffer(s.map[nt*1024:nt*1024+1024],"u1");best=max(sig,key=lambda q:((m[:960]==q[1][:960])&(q[1][:960]!=0)).sum()/max(1,(q[1][:960]!=0).sum()));sc=((m[:960]==best[1][:960])&(best[1][:960]!=0)).sum()/(best[1][:960]!=0).sum()
                if sc<.85:continue
                L=sum((c>>4)+1 for c in s.col[:16] if c&15<13);key=(best[0],info[k][1] if best[0][:2] in("s0","s1") else "");o,_=s.spr();v=(L,(o>0).sum())
                if key not in found or v>found[key][0]:found[key]=(v,f,nt,sc)
    W=5;im=Image.new("RGB",(W*260,-(-len(found)//W)*254));dr=ImageDraw.Draw(im)
    for i,((n,g_),(v,f,nt,sc)) in enumerate(sorted(found.items())):
        s=St(f);b=s.bg(nt);o,_=s.spr();x,y=i%W*260,i//W*254;im.paste(Image.fromarray(s.rgb(np.where(o>0,o,b))),(x,y+12));dr.text((x,y),"%s %s nt%d %.2f"%(n,g_,nt,sc),fill="yellow");print(n,g_,"nt",nt,"%.2f"%sc,f[-18:],list(s.tiles),s.col.hex(" "),"scroll",s.lines[60][:2],"spr",[(int(y),hex(t),hex(a),int(x)) for y,t,a,x in s.oam if y<239][:12])
    im.save(R+"v/t.png")

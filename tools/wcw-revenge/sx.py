from snd import *
import sys,wave,subprocess,os
b=Bank(M,0xCEC610);e=Bank(SE,0xE3B300);O="sndx/";os.makedirs(O,exist_ok=True)
def wav(p,x,r=RATE,ch=1):
    with wave.open(p,"wb") as w:w.setnchannels(ch);w.setsampwidth(2);w.setframerate(int(r));w.writeframes(x.astype("<i2").tobytes())
def vl(n):
    r=[n&127];n>>=7
    while n:r.insert(0,n&127|128);n>>=7
    return bytes(r)
def midi(p,s):
    T=[]
    for c in sorted({v[0+1] for v in s.ev}):
        E=[];ch=[x for x in range(16) if x!=9][c%15]
        for f,i,n,w,v,l in s.ev:
            if i!=c:continue
            E.append((f,1,bytes([0xc0|ch,w&127])));E.append((f,2,bytes([0x90|ch,min(n,127),max(1,min(v,127))])));ln=l*s.ch[0].rate/256 if 0 else l*256/next(x for x in s.ch if x.i==i).rate
            E.append((f+max(1,int(min(ln,3600))),0,bytes([0x80|ch,min(n,127),0])))
        E.sort(key=lambda q:(q[0],q[1]));t=0;o=b""
        for f,_,m in E:o+=vl(f-t)+m;t=f
        T.append(o+b"\0\xff\x2f\0")
    T.insert(0,b"\0\xff\x51\x03"+(1000000).to_bytes(3,"big")+b"\0\xff\x2f\0")
    open(p,"wb").write(b"MThd"+struct.pack(">IHHH",6,1,len(T),60)+b"".join(b"MTrk"+struct.pack(">I",len(t))+t for t in T))
if __name__=="__main__":
    k,n=int(sys.argv[1]),int(sys.argv[2]);log=open(O+("log%d.csv"%k if len(sys.argv)<4 else "fx%d.csv"%k),"w")
    if k==0:
        for nm,q in(("music",b),("effects",e)):
            os.makedirs(O+"samples/"+nm,exist_ok=True)
            for i,(x,L) in enumerate(q.w):
                r=RATE*2**(q.det[i]+60-60) if 0 else 22050
                wav(O+"samples/%s/%03d.wav"%(nm,i),x)
                print("sample",nm,i,len(x),L[0] if L else "",L[1] if L else "",round(q.det[i],2),sep=",",file=log)
    os.makedirs(O+"effects",exist_ok=True);os.makedirs(O+"music",exist_ok=True)
    F=D[0x1000:0x3c770];pt=0x8002fecc-0x80000400
    for i in range(210)[k::n]:
        a=struct.unpack(">I",F[pt+4*i:pt+4*i+4])[0]-0x80000400
        try:
            def rend(i,dep=0):
                a=struct.unpack(">I",F[pt+4*i:pt+4*i+4])[0]-0x80000400;s=Song(F[a:],e,"fx",0);o,l=s.render(maxs=20,loops=2,fade=1);ev=list(s.ev);nl=0
                for f,j in getattr(s,"link",[]):
                    if dep>4 or not 0<=j<210:print("link?",i,j);continue
                    q,l2,e2,n2=rend(j,dep+1);z=np.zeros((max(len(o),f*TICK+len(q)),2));z[:len(o)]+=o;z[f*TICK:f*TICK+len(q)]+=q;o=z;ev+=e2;nl+=1+n2;l|=l2
                return o,l,ev,nl
            o,l,ev,nl=rend(i);pk=abs(o).max() if len(o) else 0;o=o*min(1,32000/max(pk*1.0,1))
            nz=np.nonzero(abs(o).max(1)>1)[0];o=o[:nz[-1]+200] if len(nz) else o[:10]
            wav(O+"effects/%03d.wav"%i,np.clip(o.mean(1)*2**.5,-32768,32767));print("fx",i,round(len(o)/RATE,2),int(l),int(pk),len(ev)," ".join(map(str,sorted({v[3] for v in ev}))),nl,sep=",",file=log)
        except Exception as x:print("fx",i,"ERR",repr(x),sep=",",file=log)
    for i in range(528,549)[k::n] if len(sys.argv)<4 else []:
        s=Song(get(i),b);o,l=s.render(maxs=420,loops=2);pk=abs(o).max();o*=min(1,30000/pk)
        p=O+"music/%02d"%(i-528);wav(p+".wav",o,ch=2);midi(p+".mid",s)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p+".wav","-b:a","128k","-ar","32000",p+".mp3"],check=True);os.remove(p+".wav")
        print("song",i,round(len(o)/RATE,1),int(l),int(pk),len(s.ev),len(s.ch),sep=",",file=log,flush=True)

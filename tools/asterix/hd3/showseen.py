import pickle,sys,glob,numpy as np;from PIL import Image,ImageDraw
P=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1");import struct,zlib
b=zlib.decompress(open("../hdgame/rs/game/data/objects.dat","rb").read());n=struct.unpack("<H",b[:2])[0];E={}
for i in range(n):w,k,l=struct.unpack("<BHH",b[4+14*i:9+14*i]);E.setdefault((k,l),set()).add(w)
REF=pickle.load(open("refs.pkl","rb"));R={}
for k,v in REF.items():R.setdefault((k[0],v["list"]),v["im"]);R.setdefault((k[0],0),v["im"])
drawn=sys.argv[2]=="new";L=[]
for f in sorted(glob.glob("seen*.pkl")):
    for (kd,li),(W,A,c) in pickle.load(open(f,"rb")).items():
        new=(kd,li) in E or (kd,0) in E
        if new==drawn:L.append((kd,li,W,A,c))
L.sort(key=lambda q:(q[0],q[1],q[2]));seen=set();z=2;C=Image.new("RGB",(1900,2600));D=ImageDraw.Draw(C);x=y=h=0
for kd,li,W,A,c in L:
    key=(kd,li,W if li==0x97cd else 0)
    if key in seen:continue
    seen.add(key);r=R.get((kd,li))
    i=Image.fromarray(P[np.where(c==255,0,c)]).resize((c.shape[1]*z,c.shape[0]*z),0);w=i.width+(r.shape[1]*z+4 if r is not None else 0)
    if x+w>1890:x=0;y+=h+13;h=0
    D.text((x,y),"%x.%x %d.%d"%(kd,li,W,A),fill="yellow");C.paste(i,(x,y+11))
    if r is not None:j=Image.fromarray(r).resize((r.shape[1]*z,r.shape[0]*z),0);C.paste(j,(x+i.width+2,y+11+8*z),j)
    x+=max(w,76)+6;h=max(h,i.height)
C.crop((0,0,1900,min(2600,y+h+13))).save(sys.argv[1]);print(len(seen),"missing:"," ".join("%x.%x"%k for k in sorted(E) if k not in {q[:2] for q in L} and k[1]))

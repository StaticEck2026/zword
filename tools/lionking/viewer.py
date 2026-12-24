from ex2 import *
import io,base64
b64=lambda b:base64.b64encode(b).decode()
F=[n for n in sorted(f[:-4] for f in os.listdir("raw") if f.endswith(".MCH"))];F.sort(key=lambda n:(GROUPS.index(group(n)),n));fi={n:i for i,n in enumerate(F)}
def cut(n,i): f=sp(n)[i];x,y,w,h=trim(n,i);z=(slice(y,y+h),slice(x,x+w));return w,h,0,f[3][z],f[4][z]
pics=[(n,i,cut(n,i)) for n in F for i in range(len(sp(n)))];Wd=2048;X=Y=H=0;pos={}
for n,i,f in sorted(pics,key=lambda q:(-q[2][1],q[0],q[1])):
    if X+f[0]>Wd: X=0;Y+=H;H=0
    pos[n,i]=(X,Y);X+=f[0];H=max(H,f[1])
a=np.zeros((Y+H,Wd,2),"u1")
for n,i,f in pics: x,y=pos[n,i];a[y:y+f[1],x:x+f[0],0]=f[3]*f[4];a[y:y+f[1],x:x+f[0],1]=f[4]*255
b=io.BytesIO();Image.fromarray(a,"LA").save(b,"PNG",optimize=True)
ix={(n,i):k for k,(n,i,f) in enumerate(pics)};an=[]
for n in F:
    for k,v in enumerate(nm.get(n,[])):
        P,lp=play(v);s=[]
        for (tk,r,fx_,fy,x,y,_) in P: hb,at,o,f,i=comp(r);o=(o[0]-trim(f,i)[0],o[1]-trim(f,i)[1]);s.append([ix[f,i],tk,fx_|fy<<1,x,y,*o,*hb])
        an.append(dict(n=full(n)+(f" ({k+1})" if len(nm[n])>1 else ""),g=GROUPS.index(group(n)),l=lp,s=s))
D_=dict(hz=round(HZ,3),atlas="data:image/png;base64,"+b64(b.getvalue()),pal=[b64(p.tobytes()) for p in PAL],pn=PN,g=GROUPS,spr=[[n,full(n),GROUPS.index(group(n)),palno(n)] for n in F],pic=[[fi[n],i,*pos[n,i],f[0],f[1]] for n,i,f in pics],an=an)
h=open("viewer.tpl.html").read().replace("__D__",json.dumps(D_,separators=(",",":"),ensure_ascii=False));open("O/lion-king-animation-viewer.html","w").write(h);print(a.shape,len(an),len(pics),len(h))

# pictures with figures at the edges or too many in a line: original left, with the fixes right
import sys,time;job=int(sys.argv[1]);SD=int(sys.argv[2]);sys.argv=["x"];os_=__import__("os");os_.environ["FIXES"]="1"
exec(open("fixcheck.py").read().split("if __name__")[0])
from PIL import Image
buf=np.zeros(256*192,"u1");pal=np.array([((c&3)*85,(c>>2&3)*85,(c>>4&3)*85) for c in range(64)],"u1")
J=[j for j in alljobs(SD) if j[0] in "or"];t0=time.time();out=[];cnt=Counter();seen=Counter()
L=s.l;ALL=C.c_int.in_dll(L,'draw_all');M=[(C.c_uint8*n_).in_dll(L,k_) for k_,n_ in (('ram',8192),('vram',16384),('cram',32),('vreg',16))];L.rs_draw.argtypes=[C.c_void_p]
for k,j in enumerate(J):
    if k%3!=job:continue
    if time.time()-t0>50:break
    rnd=random.Random(k);s.load(b);restore(s);p=j[3];W,A=j[1],j[2]
    if j[0]=="o":enter(s,W,A,j[4][0]+rnd.choice([-60,60]),max(24,min(j[4][1]-8,150)),p)
    else:enter(s,W,A,j[4],rnd.choice([32,64,96]),p)
    if not L.g_start():continue
    pad=0
    for f in range(240):
        if f%17==0:pad=rnd.choice(CH)
        alive(O);alive(RR);r=frame(pad)
        if r<0:cnt[r]+=1;break
        if f%4 or (O[0x200:0x220]!=RR[0x200:0x220]).any():continue
        ALL.value=1;L.rs_draw(buf.ctypes.data);B=pal[buf.reshape(192,256)].copy();ALL.value=0
        keep=[bytes(m) for m in M];L.g_draw(buf.ctypes.data_as(C.c_void_p));A_=pal[buf.reshape(192,256)].copy()
        for m,q in zip(M,keep):C.memmove(m,q,len(q))
        cnt["pictures"]+=1;d=(A_!=B).any(2)
        if d.sum()>25:
            cnt["different"]+=1;key=(W,A)
            if seen[key]<2:
                seen[key]+=1;out.append((int(d.sum()),W+1,A+1,f,np.concatenate([A_,np.zeros((192,4,3),"u1")+255,B],1)))
out.sort(key=lambda o:-o[0]);print(job,dict(cnt),[(o[0],)+o[1:4] for o in out[:30]])
import pickle;pickle.dump(out,open("edge%d.pkl"%job,"wb"))

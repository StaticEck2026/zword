from lvl import *
import paint
from lvl import _an
OFFB=[0]
v=1;x=1
while x<256:
    for _ in range(x):
        OFFB.append(v);x+=1
        if x==256:break
    v+=1
def pack(d):
    d=bytes(d);n=len(d);out=[];p=0;H=collections.defaultdict(list)
    def w(v,k):
        for i in range(k-1,-1,-1):out.append(v>>i&1)
    def add(i):
        if i+3<=n:H[d[i:i+3]].append(i)
    while p<n:
        b=0;q=0
        for s in H.get(d[p:p+3],()) if p+3<=n else ():
            l=3
            while p+l<n and l<257 and d[s+l]==d[p+l]:l+=1
            if l>b:b,q=l,s
        if p:nb=OFFB[p>>8]+8 if p>>8 else OFFB[p]
        if b>=3 and 1+nb+2*((b-2).bit_length()-1)+1<9*b:
            w(1,1);w(q,nb);l=b-2;k=l.bit_length()
            for i in range(k-2,-1,-1):w(0,1);w(l>>i&1,1)
            w(1,1)
        else:b=1;w(0,1);w(d[p],8)
        for i in range(p,p+b):add(i)
        p+=b
    return np.packbits(np.array(out,np.uint8)).tobytes()
class Rom:
    def __init__(s):
        s.P=bytearray(P[:16*8192]+bytes(14*8192)+P[14*8192:]);s.C=np.concatenate([T,np.zeros((8192,8,8),np.uint8)]);s.bk=16;s.pos=0;s.cb=128;s.free=[]
        s.t13=lambda a:13*8192+(a&8191)
    def space(s,n):
        if s.pos+n>8192:s.bk+=1;s.pos=0;assert s.bk<30,"program space"
        a=(s.bk,0xa000+s.pos);s.pos+=n;return a
    def put(s,d):
        b,a=s.space(len(d));o=b*8192+(a&8191);s.P[o:o+len(d)]=d;return b,a
    def b1(s,t,l,v):s.P[s.t13(t+l)]=v
    def w2(s,t,l,v):o=s.t13(t+2*l);s.P[o]=v&255;s.P[o+1]=v>>8
    def aliases(s,l):
        k=lambda m:(lv(0xd9f5,m),lw(0xd9a5,m),lv(0xda1d,m),lw(0xdb85,m),lw(0xdae5,m),lv(0xda6d,m),lw(0xdcc5,m))
        return [m for m in range(1,40) if m not in(7,20) and k(m)==k(l)]
    def add(s,S_,fixed=None):
        """tileset + levels into new banks. fixed: tile slots that must keep their old picture (animated)"""
        S_.compact();n=len(S_.I);t=S_.I.reshape(n,4,8,4,8).transpose(0,1,3,2,4).reshape(-1,8,8);cnt=np.zeros(n)
        for l in S_.ls:
            for m in S_.map[l].ravel():
                if m<n:cnt[m]+=1
        used=cnt>0;old=np.concatenate([T[c*64:c*64+64] for c in S_.w]);ft={old[i].tobytes():i for i in (fixed or [])};new=np.zeros((256,8,8),np.uint8);lock=set(fixed or [])
        for i in lock:new[i]=old[i]
        W=np.repeat(np.minimum(cnt,60)+.2,16);N={}
        for i,x in enumerate(t):
            k=x.tobytes()
            if k in ft or not used[i//16]:continue
            N[k]=N.get(k,0)+W[i]
        slots=[i for i in range(256) if i not in lock];ks=list(N);nt=np.array([np.frombuffer(k,np.uint8).reshape(8,8) for k in ks]);w=np.array([N[k] for k in ks]);f=len(ks);to=list(range(f));worst=0;merged=0
        if f>len(slots):
            F=feat(nt);D=((F[:,None]-F[None])**2).sum(-1);D[np.arange(f),np.arange(f)]=1e9;C=D*w[:,None];al=np.ones(f,bool);to=np.arange(f)
            while al.sum()>len(slots):
                i,j=np.unravel_index(np.argmin(C),C.shape);worst=max(worst,D[i,j]);merged+=1;to[to==i]=j;al[i]=False;w[j]+=w[i];C[i]=1e18;C[:,i]=1e18;C[j]=np.where(al,D[j]*w[j],1e18)
        sl={};
        for i in range(f):
            if to[i]==i:sl[i]=slots[len(sl)];new[sl[i]]=nt[i]
        g={ks[i]:sl[to[i]] for i in range(f)};g.update(ft);tid=np.array([g.get(x.tobytes(),0) for x in t],np.uint8);cb=s.cb;s.cb+=4;assert s.cb<=256
        s.C[cb*64:cb*64+256]=new;s.report=(S_.ls,"blocks",n,"different tiles",f,"room",len(slots),"merged",merged,"worst %.1f"%worst,"bank",cb);print(*s.report)
        at=bytes(int(p[0,0])|int(p[0,1])<<2|int(p[1,0])<<4|int(p[1,1])<<6 for p in S_.p);A=s.put(pack(at));C_=s.put(pack(bytes(S_.col)))
        need=16*n+20*len(S_.ls)
        if s.pos+need>8192:s.space(8193-s.pos-1+0) if 0 else None
        if s.pos+need>8192:s.bk+=1;s.pos=0
        B=s.put(tid.tobytes())
        for l in S_.ls:
            L=S_.lv[l];sz=s.put(bytes([L["w"]>>8,L["w"]&255,L["h"]>>8,L["h"]&255]));pl=s.put(bytes(S_.pal[l]));assert sz[0]==pl[0]==B[0];S_.at=getattr(S_,"at",{});S_.at[l]=(sz,pl)
        for l in S_.ls:
            L=S_.lv[l];mm=S_.map[l].astype(np.uint8).tobytes()+L["map"][L["w"]*L["h"]:];M=s.put(pack(mm));sz,pl=S_.at[l]
            for m in s.aliases(l):
                s.b1(0xd9f5,m,B[0]);s.w2(0xd9a5,m,B[1]);s.w2(0xdb35,m,sz[1]);s.w2(0xdae5,m,pl[1]);s.b1(0xdabd,m,cb)
                s.b1(0xda95,m,A[0]);s.w2(0xdd65,m,A[1]);s.w2(0xddb5,m,n);s.w2(0xdbd5,m,len(mm));s.b1(0xda6d,m,C_[0]);s.w2(0xdcc5,m,C_[1]);s.w2(0xdd15,m,n);s.b1(0xda1d,m,M[0]);s.w2(0xdb85,m,M[1])
        return cb
    def anim(s,cb,frames,table,imm):
        """copies of the first 2 KB for each animation step; table = list of banks in bank 13, imm = where the code names the second half"""
        an=_an(frames);s.P[s.t13(table)]=cb
        for k,f in enumerate(frames[1:]):
            c=s.cb;s.cb+=2;s.C[c*64:c*64+128]=s.C[cb*64:cb*64+128]
            for i in an:s.C[c*64+i]=T[f*64+i]
            o=s.t13(table+1+k);assert s.P[o]==f;s.P[o]=c
        o=3*8192+(imm&8191);assert s.P[o] in(0x2c,0x2e);s.P[o]=cb+2
    def bytes(s):
        lo=np.packbits(s.C&1,axis=2)[:,:,0];hi=np.packbits(s.C>>1,axis=2)[:,:,0];h=bytearray(open(S+"nes/sw.nes","rb").read()[:16]);h[4]=16;h[5]=32
        return bytes(h)+bytes(s.P)+np.concatenate([lo,hi],1).astype(np.uint8).tobytes()
def selftest():
    import nesl
    for l in(1,4,22):
        d=level(l)["map"];q=pack(d);nesl.P=q+bytes(20000);r=nesl.unpack(0,0xa000,len(d))[0];nesl.P=P;assert r==d;print("pack ok",len(d),len(q),level(l)["packed"][0])

# packed moves (.4da): 73 channels per frame; 4 bit width + 10 bit start value each, then differences in groups of four frames
import glob,os,struct
def moves(f):
    d=open(f,'rb').read(); g=lambda o,n:int.from_bytes(d[o:o+n],'big'); n=g(4,4); D=[]
    for i in range(n):
        o=12+20*i; D.append((d[o:o+8].split(b'\0')[0].decode(),g(o+8,4),g(o+12,2),d[o+14],d[o+15],g(o+16,2),g(o+18,2)))
    for i,(nm,o,fl,fr,x,sp,y) in enumerate(D):
        end=D[i+1][1] if i+1<n else len(d); yield nm,fl,fr,x,sp,y,*unpack(d[o:end],fr)
def unpack(b,fr):
    b+=b'\0'*8; w=struct.unpack('>%dI'%(len(b)//4),b[:len(b)//4*4]); big=0
    for i,v in enumerate(w): big|=v<<(32*i)
    p=0
    def bits(n):
        nonlocal p; v=big>>p&((1<<n)-1); p+=n; return v
    V=[[0]*73 for _ in range(fr)]; W=[0]*73; B=[0]*73
    for g in range(0,fr,4):
        for c in range(73):
            if g==0: W[c]=bits(4); v=bits(10); v-=(v&512)*2; B[c]=bits(W[c]); V[0][c]=v; k=1
            else: v=V[g-1][c]; k=0
            for j in range(g+k,min(g+4,fr)): v+=bits(W[c])-B[c]; V[j][c]=v
    return V,p,(len(b)-8)*8
if __name__=="__main__":
    import collections; G=collections.Counter(); n=0; mx=[0]*73; tf=0
    for f in sorted(glob.glob('un/files/zzgame.viv/*.4da')):
        for nm,fl,fr,x,sp,y,V,p,L in moves(f):
            n+=1; tf+=fr; G[(L-p)//8]+=1
            for r in V:
                for c in range(73): mx[c]=max(mx[c],abs(r[c]))
    print(n,tf,sorted(G.items())); print(mx)

# where things stand in each room: read from the game's lists
from visit import *
def w16(b,a):return w(B(b,a))
def cnt(b,t,A):   # is there a list for this room
    q=t;lo=1<<17
    while q<lo and q<=t+2*A:lo=min(lo,w16(b,q));q+=2
    return q>t+2*A
def objs(W,A):
    "list of (list, x, y, type, param)"
    o=[]
    t=w16(11,0x9891+2*W)
    if w16(11,t) and cnt(11,t,A):
        q=w16(11,t+2*A);n=ROM[B(11,q)];q+=1
        for i in range(n):p=B(11,q+5*i);o.append(("m",w(p),ROM[p+2],ROM[p+3],ROM[p+4]))
    t=w16(11,0x88b9+2*W);q=w16(11,t+2*A);n=ROM[B(11,q)] if cnt(11,t,A) else 0
    for i in range(n):p=B(11,q+1+7*i);o.append(("f",ROM[p+5]|ROM[p+6]<<8,ROM[p+4],ROM[p+2],ROM[p+3],w(p)))
    q=w16(16,0xa852+2*W)+3*A;p=B(16,q);n=ROM[p];q=w(p+1)
    if not(0x8000<=q<0xc000 and n<100 and B(16,q)+6*n<B(16,0xc000-1)):n=0
    if (W,A)==(4,20):print('s-list',n,hex(q)) if __name__=='__main__' else 0;n=0
    for i in range(n):p=B(16,q+6*i);o.append(("s",w(p),ROM[p+5],ROM[p+4],0,w(p+2)))
    return o
def zones(W,A):
    t=w16(11,0x8d75+2*W);q=w16(11,t+2*A);n=ROM[B(11,q)] if cnt(11,t,A) else 0;z=[]
    for i in range(n):p=B(11,q+1+6*i);z.append((ROM[p]&127,ROM[p+1],ROM[p+4]|ROM[p+2]<<8,ROM[p+5],ROM[p]>>7))
    return z
if __name__=="__main__":
    T={}
    for W in range(9):
        for A in range(NR[W]):
            o=objs(W,A);z=zones(W,A);print(W,A,WID[W,A]*16,"zones",z,"objs",[(l,x,y,hex(t),p)+tuple(hex(c) for c in r) for l,x,y,t,p,*r in o])
            for q in o:T.setdefault(q[3],[]).append((W,A)+q)
    print("types",len(T),[hex(t) for t in sorted(T)]);print("never placed",[hex(t) for t in range(1,0xb8) if t not in T])

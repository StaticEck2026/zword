"""chapter 11: the twenty new movements. The puck is left out: the game's own is there."""
from moves import *
def add(CH,u16,fig=None):
    b=bytes([len(MOVES)])
    for name,_,loop,F in MOVES:
        b+=bytes([loop,len(F)])
        for t,q in F:
            b+=bytes([t]);q=dict(q);fx=[e for e in q.get("fx",[]) if e[0]!="puck"]
            for a in(0,pi/4,pi/2,-pi/2,-pi/4):
                g=Doll({**q,"fx":fx},a).picture(112,92,56,64);bare=Doll({**q,"fx":[]},a).picture(112,92,56,64)
                Y,X=np.where(g>0);y0,y1,x0,x1=Y.min(),Y.max()+1,X.min(),X.max()+1;foot=np.where(bare>0)[0].max()+1
                assert y0>0 and x0>0 and y1<92 and x1<112,(name,a,y0,y1,x0,x1)
                b+=u16(x1-x0,y1-y0,x0-56,y0-64,foot-y0)+g[y0:y1,x0:x1].astype("u1").tobytes()
    CH[11]=b

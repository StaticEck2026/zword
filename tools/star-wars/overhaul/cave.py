from tex import *
def cave(final=True):
    s=Set([2,8,9,10,11,17]);q=rockbg(3,6,sy=.8,warp=5,sub=22,jit=.16);fg=rockfg(21,14,warp=4,sub=40,jit=.1)
    bg=[i for i in range(s.n) if (s.I[i]>=2).mean()<.035 and i not in(80,131)];c0=collections.Counter(s.col[i] for i in bg).most_common(1)[0][0];bg=[i for i in bg if s.col[i]==c0]
    solid=[4,94,99,98,86]
    # rock behind mixed blocks: only well clear of anything drawn
    for i in range(s.n):
        if i in bg or i in(80,131,0):continue
        b=s.I[i];f=nd.uniform_filter((b>=1).astype(float),5,mode="nearest");k=nd.binary_dilation((f>.42)|(b>=2),iterations=2)
        t=tile_at(q,i//16,i)
        for u in range(2):
            for v in range(2):
                a=(slice(u*16,u*16+16),slice(v*16,v*16+16))
                if s.p[i,u,v] and (b[a]>=2).sum()<4:s.p[i,u,v]=0;s.I[i][a]=t[a]
                elif s.p[i,u,v]==0:s.I[i][a]=np.where(k[a],b[a],t[a])
    for l in s.ls:
        m=s.map[l];o=m.copy()
        for y,x in zip(*np.nonzero(np.isin(o,bg))):m[y,x]=s.add(tile_at(q,y,x),[[0,0],[0,0]],c0)
        for y,x in zip(*np.nonzero(np.isin(o,solid))):
            if y and o[y-1,x] in solid+[5,96,95]:m[y,x]=s.add(tile_at(fg,y,x),[[0,0],[0,0]] if 0 else s.p0[o[y,x]],s.col[o[y,x]])
    return s
if __name__=="__main__":
    s=cave();print(len(s.I),[(i,s.col[i]) for i in (0,1,4,5,94,95,96,99)]);show(s,[(2,(0,0,14,9)),(9,(0,0,14,9))])

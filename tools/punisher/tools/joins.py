# which state changes stand between the draws of a picture (calls.txt, written by the desk with COUNT set)
import collections,sys
L=[l.split(' | ') for l in open('calls.txt')]
c=collections.Counter(l[0].split()[0] for l in L); print(c)
st={}; why=collections.Counter(); chg=set(); n=0; runs=0
for a,b in L:
    p=a.split(); f=p[0]
    if f.startswith('Draw'):
        n+=1
        if chg: runs+=1; why[tuple(sorted(chg))]+=1
        chg=set()
    else:
        if f in('SetRenderState',): k,v=(f,p[1]),p[2]
        elif f in('SetTextureStageState',): k,v=(f,p[1],p[2]),p[3]
        elif f in('SetTexture','LightEnable'): k,v=(f,p[1]),p[2]
        elif f in('SetStreamSource','SetIndices','SetVertexShader','SetPixelShader'): k,v=f,' '.join(p[1:3+(f=='SetStreamSource')] if f in('SetStreamSource','SetIndices') else p[1:2])
        elif f=='SetTransform': k,v=(f,p[1]),b.split()[0]
        else: k,v=f,object()
        if st.get(k)!=v: st[k]=v; chg.add(':'.join(map(str,k)) if isinstance(k,tuple) else k)
print(n,runs)
for k,v in why.most_common(25): print(v,k[:9])

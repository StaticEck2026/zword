# every model -> obj + mtl (+ the pictures it uses), players and goalkeepers once per kit
import sys,os,glob,shutil,numpy as np; sys.path.insert(0,'un')
import nor,tex
from PIL import Image
from functools import lru_cache
D='un/files/zzgame.viv/'; O='open/models/'
@lru_cache(None)
def pics(f): return {n.upper():im for n,im,_,_,_ in tex.load(D+f) if im is not None} if os.path.exists(D+f) else {}
def find(t,order):
    for f in order:
        if t.upper() in pics(f): return f,pics(f)[t.upper()]
    return None
ALL=[os.path.basename(p) for p in sorted(glob.glob(D+'*.nsh'))]
def join(a,b):
    nv,nt=len(a['V']),len(a['T']); r=dict(a); r['V']=a['V']+b['V']; r['T']=a['T']+b['T']
    r['G']=a['G']+[dict(g,tris=[tuple((v+nv,u+nt,j) for v,u,j in t) for t in g['tris']]) for g in b['G']]; return r
def export(m,out,order):
    os.makedirs(os.path.dirname(out),exist_ok=True); base=os.path.basename(out); mats={}; V=m['V']; L=['# NHL 99 model '+m['name'],'mtllib %s.mtl'%base]
    L+=['v %d %d %d'%(-x,y,z) for x,y,z in V]; vt={}; body=[]
    for g in m['G']:
        raw=g['raw'][:4]; key=raw.hex()
        if key not in mats: mats[key]=(g['tex'],find(g['tex'],order) if raw[0]<128 and raw[0]>31 else None,raw)
        t,hit,_=mats[key]; body+=['g %s'%(g['name'] if g['name'].isascii() and g['name'].strip() else 'part'),'usemtl m_'+key]
        for tri in g['tris']:
            if len({x[0] for x in tri})<3: continue
            s=[]
            for v,u,_ in tri[::-1]:
                if hit: h,w=hit[1].shape[:2]; a,b=m['T'][u]; uv=(round((a-16)/32/w,5),round(1-(b-16)/32/h,5))
                else: uv=(0,0)
                s.append('%d/%d'%(v+1,vt.setdefault(uv,len(vt)+1)))
            body.append('f '+' '.join(s))
    open(out+'.obj','w').write('\n'.join(L+['vt %g %g'%k for k in vt]+body)+'\n'); M=[]
    for k,(t,hit,raw) in mats.items():
        M+=['newmtl m_'+k,'Ka 1 1 1','Ks 0 0 0']
        if hit:
            p='tex/%s_%s.png'%(hit[0][:-4],t); q=os.path.dirname(out)+'/'+p; os.makedirs(os.path.dirname(q),exist_ok=True)
            if not os.path.exists(q): Image.fromarray(hit[1],'RGBA').save(q)
            M+=['Kd 1 1 1','map_Kd '+p]+(['map_d '+p] if (hit[1][...,3]==0).any() else [])
        else: M+=['Kd %.3f %.3f %.3f'%tuple(x/255 for x in raw[1:4])]
    open(out+'.mtl','w').write('\n'.join(M)+'\n'); return len(body)
def order(f,team='usa',kit='h'):
    n=f[5:7]; U=['uni_%s%s.nsh'%(team,kit),'uni_%sc.nsh'%team,'uni_com.nsh']
    if f[0]=='r' and f[1] in '0.f' and 'roof' not in f: return ['ref.nsh','uni_com.nsh']
    if f[:4]=='roof': return ['roof_%s.nsh'%n,'roof_com.nsh']+[x for x in ALL if x[:5]=='roof_']
    if f[:4]=='scor': return ['scor_%s.nsh'%n,'scor_com.nsh']+[x for x in ALL if x[:5]=='scor_']
    if f in('boards.nor','crowd.nor','net.nor','backboard.nor','ice.nor','puck.nor'): return ['brdcrdnt.nsh','ice_00.nsh','ice_com.nsh']
    return U+ALL
if __name__=="__main__":
    k=0; teams=sorted({x[4:7] for x in ALL if x[:4]=='uni_' and len(x)==12})
    for p in sorted(glob.glob(D+'*.nor')):
        f=os.path.basename(p); m=nor.parse(p); n=f[:-4]; sub='arena' if f[:4] in('roof','scor','boar','crow','net.','back','ice.','line','cent','glas','post') else 'things' if f[:4] in('cup.','puck','digi','v.no') else 'people'
        export(m,O+sub+'/'+n,order(f)); k+=1
        if f in('p3.nor','g1.nor'):
            m=join(m,nor.parse(D+('pglov1.nor' if f[0]=='p' else 'grglov1.nor')))
            for t in teams:
                for kit,w in(('h','home'),('a','away')):
                    if 'uni_%s%s.nsh'%(t,kit) in ALL: export(m,O+'kits/%s/%s_%s'%(t,'player' if f[0]=='p' else 'goalie',w),order(f,t,kit)); k+=1
    print(k,'objs',len(teams),'teams')

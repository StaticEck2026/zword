# every pack of moves -> one .glb: the figure with its bones and all moves by name; plus a list of all moves
import sys,os,glob,json,struct,io,csv,numpy as np; sys.path.insert(0,'un')
import ani,nor; from mod import find,order,D
from pose import *; from PIL import Image
from scipy.spatial.transform import Rotation as Q
S=np.diag([-1.,1,1]); K=.0075
def make(parts,moves,out,title):
    cup=title=='cup' # the cup: turned as the game says, held between the hands (that place is my choice)
    B=bytearray(); BV=[]; AC=[]
    def view(b,target=None):
        while len(B)%4: B.append(0)
        BV.append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**({'target':target} if target else {}))); B.extend(b); return len(BV)-1
    def acc(a,ct,ty,target=None,mm=False):
        a=np.ascontiguousarray(a); d=dict(bufferView=view(a.tobytes(),target),componentType=ct,count=len(a),type=ty)
        if mm: d['min']=np.atleast_1d(a.min(0)).tolist(); d['max']=np.atleast_1d(a.max(0)).tolist()
        AC.append(d); return len(AC)-1
    mats=[]; img=[]; texs=[]; prims={}; key={}
    for f,ordr in parts:
        m=nor.parse(D+f); puck=f=='puck.nor'; jm=[20 if puck else BONES.index(x) for x in m['J']] or [20]
        for g in m['G']:
            raw=g['raw'][:4]; k=(raw,tuple(ordr))
            if k not in key:
                hit=find(g['tex'],ordr) if raw[0]<128 and raw[0]>31 else None; mt=dict(name=g['tex'] if hit else 'colour',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))
                if hit:
                    b=io.BytesIO(); Image.fromarray(hit[1],'RGBA').save(b,'png'); img.append(dict(bufferView=view(b.getvalue()),mimeType='image/png',name=g['tex'])); texs.append(dict(source=len(img)-1,sampler=0)); mt['pbrMetallicRoughness']['baseColorTexture']=dict(index=len(texs)-1)
                    if (hit[1][...,3]==0).any(): mt.update(alphaMode='MASK',alphaCutoff=.5)
                else: mt['pbrMetallicRoughness']['baseColorFactor']=[round((x/255)**2.2,4) for x in raw[1:4]]+[1]
                mats.append(mt); key[k]=(len(mats)-1,hit); prims[len(mats)-1]=([],[],[])
            i,hit=key[k]; P,U,J=prims[i]
            for t in g['tris']:
                if len({x[0] for x in t})<3: continue
                for v,u,j in t[::-1]:
                    P.append(S@np.array(m['V'][v],float)*K); J.append([jm[j] if j<len(jm) else 0,0,0,0])
                    if hit: h,w=hit[1].shape[:2]; a,b=m['T'][u]; U.append(((a-16)/32/w,(b-16)/32/h))
                    else: U.append((0,0))
    pr=[dict(attributes=dict(POSITION=acc(np.array(P,'<f4'),5126,'VEC3',34962,True),TEXCOORD_0=acc(np.array(U,'<f4'),5126,'VEC2',34962),JOINTS_0=acc(np.array(J,'u1'),5121,'VEC4',34962),WEIGHTS_0=acc(np.tile(np.array([1,0,0,0],'<f4'),(len(P),1)),5126,'VEC4',34962)),material=i) for i,(P,U,J) in prims.items() if P]
    rest=[S@(REST[i] if i!=2 else REST[0])*K for i in range(20)]+[np.zeros(3)]
    if cup: rest[1]=S@np.array([-60.,30,0])*K
    IB=np.array([np.array([[1,0,0,-p[0]],[0,1,0,-p[1]],[0,0,1,-p[2]],[0,0,0,1]]).T for p in rest],'<f4')
    nodes=[dict(name=title,children=[1,2,3,22],extras={})]+[dict(name=(BONES+['puck_or_other_man'])[i],translation=(rest[i]-(rest[PAR[i]] if i<20 and PAR[i]>=0 else 0)).tolist()) for i in range(21)]
    nodes[0]['children']=[1,2,21,22]; nodes.append(dict(name='figure',mesh=0,skin=0))
    for i in range(20):
        if PAR[i]>=0: nodes[1+PAR[i]].setdefault('children',[]).append(1+i)
    an=[]
    for nm,fps,V in moves:
        T=acc(np.arange(len(V),dtype='<f4')/fps,5126,'SCALAR',mm=True); ch=[]; sm=[]; q=np.zeros((len(V),20,4)); p0=np.zeros((len(V),3)); p1=p0.copy(); p2=p0.copy()
        for k,f in enumerate(V):
            R,P,pk,J,_=pose(f)
            if cup: R[1]=rot(*f[16:19]); P[1]=(J[16]+J[17]+J[19]+J[20])/4
            p0[k],p1[k],p2[k]=S@P[0]*K,S@P[1]*K,S@pk*K
            for i in range(20): L=R[i] if PAR[i]<0 else R[PAR[i]].T@R[i]; q[k,i]=Q.from_matrix(S@L@S).as_quat()
        for k in range(1,len(V)): s=(q[k]*q[k-1]).sum(1)<0; q[k][s]*=-1
        def add(node,path,a,ty): sm.append(dict(input=T,output=acc(a.astype('<f4'),5126,ty),interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=node,path=path)))
        for i in range(20): add(1+i,'rotation',q[:,i],'VEC4')
        add(1,'translation',p0,'VEC3'); add(2,'translation',p1,'VEC3'); add(21,'translation',p2,'VEC3'); add(21,'scale',np.full((len(V),3),1. if np.ptp(p2,axis=0).max()>0 else 0.),'VEC3'); an.append(dict(name=nm,channels=ch,samplers=sm))
    g=dict(asset=dict(version='2.0',generator='NHL 99 unpacker'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=[dict(primitives=pr)],skins=[dict(joints=list(range(1,22)),inverseBindMatrices=acc(IB.reshape(21,16),5126,'MAT4'))],materials=mats,animations=an,accessors=AC)
    if img: g.update(images=img,textures=texs,samplers=[dict(magFilter=9729,minFilter=9729)])
    while len(B)%4: B.append(0)
    g['bufferViews']=BV; g['buffers']=[dict(byteLength=len(B))]; j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(out,'wb').write(struct.pack('<III',0x46546c67,2,20+len(j)+8+len(B))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(B),0x4e4942)+B)
if __name__=="__main__":
    O='open/animations/'; os.makedirs(O,exist_ok=True); U=lambda f:order(f,'usa','h'); R=[]; only=sys.argv[1:]
    for p in sorted(glob.glob(D+'*.4da')):
        n=os.path.basename(p)[:-4]; mv=[]
        for nm,fl,fr,dist,sp,y,V,*_ in ani.moves(p):
            fps=10000/sp
            if nm!='PSXSKEL': mv.append((nm,round(fps),V)); R.append((n,nm,fr,round(fps),round(fr/fps,2),' '.join(str(i) for i,f in enumerate(V) if f[0])))
        if only and n not in only: continue
        goal=n[:2]=='g_'; ref=n[:3]=='ref'
        P=[(f,order(f) if f in('cup.nor','puck.nor') else U(f)) for f in (['g1.nor','grglov1.nor','gstick.nor'] if goal else ['r.nor'] if ref else ['p3.nor','pglov1.nor']+(['cup.nor'] if n=='cup' else ['s.nor']))]
        if n in('puckh','g_puck','g_ambi','pl_act'): P.append(('puck.nor',order('puck.nor')))
        make(P,mv,O+n+'.glb',n); print(n,len(mv),[x[0] for x in P],os.path.getsize(O+n+'.glb')>>10,'KB')
    if not only:
        w=csv.writer(open(O+'list.csv','w',newline='')); w.writerow(['file','move','frames','frames per second','seconds','event frames']); w.writerows(R); print(len(R))

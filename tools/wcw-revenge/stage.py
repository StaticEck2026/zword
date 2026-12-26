# overlay-a entrance stages straight from ROM tables -> Geo
from mips import *
from wt import *
from geo import *
from w3 import rgba,view
from PIL import Image
b=SEG["a"];A=lambda a,n:D[a-b[0]+b[1]:a-b[0]+b[1]+n];U=lambda a:struct.unpack(">I",A(a,4))[0];H=lambda a:struct.unpack(">H",A(a,2))[0]
def ents(i):
    g=get(i);n=struct.unpack(">I",g[:4])[0];o=[struct.unpack(">i",g[4+4*k:8+4*k])[0] for k in range(n)];e=o[1:]+[len(g)]
    return [g[x:y] for x,y in zip(o,e)]
def stage(k,only=None,extra=True):
    r=0x800c8e84+0x34*k;E=ents(H(r));T=ents(H(r+2));n=H(r+4);pl=U(r+8);pt=U(r+12);tex=[];tk={};V=[];UV=[];C=[];TI=[];GP=[];rep=[]
    parts=[]
    for i in range(n):
        q=U(pl+4*i);f=struct.unpack(">8H",A(q,16));nt,tx,nv,ve,te,pe,w,h=f[0],f[1]&255,f[2],f[3],f[4],f[5],f[6],f[7]
        nt,te,nv,ve,flag,pe,w,h=f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7];ti=flag&255   # tris, tri list, verts, vertex list
        ci8=flag>>15;key=(ti,pe,w,h)
        P=np.frombuffer(T[pe][:512],">u2").astype(int);px=np.frombuffer(T[ti][8:],np.uint8)
        if not ci8:px=np.stack([px>>4,px&15],1).ravel()
        mm=A(q+16,4);
        px=np.concatenate([px,np.zeros(max(0,w*h-len(px)),np.uint8)])[:w*h];P=np.concatenate([P,np.zeros(256,int)])[:256];im=rgba(P[px].reshape(h,w))
        parts.append(dict(nt=nt,nv=nv,ve=ve,te=te,tex=len(tex),q=q,mm=mm.hex(),batch=A(q+20,8).hex(),lv=len(E[ve])//16,lt=len(E[te]),px=len(T[ti])-8,wh=(w,h),ci8=ci8))
        tex.append((im,mm[0],mm[2],i))
    p=pt;pl2=[]
    while H(p+2) and len(pl2)<200:
        pi,on,fl,z,x,y,zz,ro=struct.unpack(">4H4h",A(p,16));pl2.append((pi,on,fl,z,x,y,zz,ro));p+=16
    for (pi,on,fl,z0,x,y,z,ro) in pl2:
        if pi>=len(parts) or (fl&0x8000 and not extra):continue
        P=parts[pi];vb=np.frombuffer(E[P["ve"]],">i2").reshape(-1,8)[:P["nv"]];col=np.frombuffer(E[P["ve"]],np.uint8).reshape(-1,16)[:P["nv"],12:]/255.
        tr=np.frombuffer(E[P["te"]],np.uint8);tr=tr[:P["nt"]*4].reshape(-1,4)[:,:3].astype(int)
        a=np.radians(ro);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);xyz=vb[:,:3]@R+[x,y,z]
        bt=bytes.fromhex(P["batch"]);B=[];sv=0
        for i in range(4):
            if sv<P["nv"]:B.append((bt[2*i],bt[2*i+1]));sv+=bt[2*i]
        sv=0;tr=tr.copy()
        for bi,(cnt,st) in enumerate(B):tr[st:(B[bi+1][1] if bi+1<len(B) else None)]+=sv;sv+=cnt
        P["sum"]=sv;P["maxidx"]=int(tr.max());assert sv==P["nv"] and tr.max()<sv,(B,P["nv"],int(tr.max()))
        V.append(xyz[tr]);UV.append(vb[tr][:,:,4:6]/32.);C.append(np.where(1,col[tr][:,:,3:4]*[[[1,1,1]]],1));TI+= [P["tex"]]*len(tr);GP+=[pi]*len(tr)
    return Geo(np.concatenate(V),np.concatenate(UV),np.concatenate(C),TI,tex,GP),parts,pl2
if __name__=="__main__":
    S=Image.new("RGB",(4*400,2*300),(40,50,80))
    for k in range(8):
        try:g,p,l=stage(k)
        except Exception as e:
            import traceback;print(k,traceback.format_exc()[-400:]);continue
        lo=g.V.min((0,1));hi=g.V.max((0,1));c=(lo+hi)/2;print(k,len(p),len(l),len(g.V),lo,hi)
        sc=280/max(hi[0]-lo[0],hi[1]-lo[1]);im=Image.fromarray(g.draw(400,300,sc,200,150,view(0,8),persp=6000,cen=c));S.paste(im,(400*(k%4),300*(k//4)),im)
    S.save("st.png")

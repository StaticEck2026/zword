"""python extra.py -> two more finenesses at the end of app/player_{a,b,c,g,r}.bin: one for the usual distance of the camera (9000), one that only throws shadows (1500)"""
import numpy as np,struct,os,json,subprocess,sys
D="/dev/shm/lod_extra";os.makedirs(D,exist_ok=True);J=[];K={}
def read(n):
    b=open(f"app/player_{n}.bin","rb").read();c=struct.unpack_from("<I",b)[0];o=4;R=[]
    for _ in range(c):
        a,q=struct.unpack_from("<II",b,o);o+=8;two=a>>30==1;m=a&0x3fffffff;A=[]
        for w,t in((3,"<f4"),(3,"<f4"),(2,"<f4"),*(((2,"<f4"),) if two else ()),(4,"<f4"),(4,"<i4"),(4,"<f4")):A.append(np.frombuffer(b,t,m*w,o).reshape(m,w));o+=m*w*4
        I=np.frombuffer(b,"<i4",q,o).reshape(-1,3);o+=q*4;R.append((two,A,I))
    return R[:3]
def put(two,A,I):return struct.pack("<II",len(A[0])|(two<<30),I.size)+b"".join(np.ascontiguousarray(a).tobytes() for a in A)+np.ascontiguousarray(I.astype("<i4")).tobytes()
for n in "abcgr":
    R=K[n]=read(n)
    for q,(src,want) in enumerate(((1,9000 if n!="g" else 11500),(2,1500))):
        two,A,I=R[src];nm=f"{n}{q}";A[0].astype("f4").tofile(f"{D}/{nm}.pos");np.c_[A[1],A[2]].astype("f4").tofile(f"{D}/{nm}.att");np.zeros(len(A[0]),"u1").tofile(f"{D}/{nm}.lock");I.astype("u4").tofile(f"{D}/{nm}.idx");J.append(dict(name=nm,want=[want],wn=.02 if q==0 else .005,wu=.3 if q==0 else 0.))
json.dump(J,open(D+"/jobs.json","w"));print(subprocess.run(["node","tripo/lod.mjs",D],capture_output=True,text=True).stdout)
for n,R in K.items():
    for q,src in enumerate((1,2)):
        two,A,_=R[src];I=np.fromfile(f"{D}/{n}{q}.0","u4").astype(int);u,i=np.unique(I,return_inverse=True);R.append((two,[a[u] for a in A],i.reshape(-1,3)))
    open(f"app/player_{n}.bin","wb").write(struct.pack("<I",len(R))+b"".join(put(*r) for r in R));print(n,[(len(r[1][0]),len(r[2])) for r in R])

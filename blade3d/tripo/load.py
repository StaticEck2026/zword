import numpy as np,struct,json
from PIL import Image
def glb(f):
    d=open(f,'rb').read();n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);b=d[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];z=np.dtype(t).itemsize*w;s=v.get('byteStride',0) or z
        r=np.frombuffer(b,'u1',(a['count']-1)*s+z,v.get('byteOffset',0)+a.get('byteOffset',0));x=np.ascontiguousarray(r[np.arange(a['count'])[:,None]*s+np.arange(z)]).view(t).reshape(-1,w);return x/np.iinfo(t).max if a.get('normalized') else x
    p=j['meshes'][0]['primitives'][0];im=j['bufferViews'][j['images'][0]['bufferView']];import io
    return [acc(p['attributes'][k]).astype(float) for k in('POSITION','NORMAL','TEXCOORD_0')]+[acc(p['indices']).reshape(-1,3).astype(int),np.asarray(Image.open(io.BytesIO(b[im.get('byteOffset',0):][:im['byteLength']])).convert('RGB'))]
HIGH=1.850
def man(k):
    "the man as Tripo made him, turned to look at -y with his left at +x, standing on 0, as tall as ours"
    P,N,U,I,T=glb(f"v/tripo/{k}.glb");g=lambda q:np.c_[q[:,2],0*q[:,0],0*q[:,0]]
    # glTF: y up; he looks along +x in Blender = +x in glTF, his left is +y in Blender = -z
    f=lambda q:np.c_[-q[:,2],-q[:,0],q[:,1]];P=f(P);N=f(N);s=HIGH/np.ptp(P[:,2]);P=P*s;P[:,2]-=P[:,2].min();return P,N,U,I,T

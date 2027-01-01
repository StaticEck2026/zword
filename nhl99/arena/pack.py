# the arena from blender and its paint, packed for the game: hall.bin
import numpy as np,zlib,struct,os
h=os.path.dirname(os.path.abspath(__file__)); z=np.load(h+'/scene.npz'); V,T,UV,K,Q=[z[k] for k in('V','T','UV','K','people')]
n=len(T); top=np.load(h+'/top.npy') if os.path.exists(h+'/top.npy') else np.zeros(n,bool)
def mesh(sel):
    i=np.repeat(np.where(sel)[0],4)*4+np.tile(range(4),sel.sum()); v=np.zeros(len(i),[('p','<i2',3),('t','<i2'),('uv','<f4',2),('k','<f4')]); v['p']=np.round(V[i]); v['t']=T[i//4]; v['uv']=UV.reshape(-1,2)[i]; v['k']=K.ravel()[i]; return v.tobytes()
q=np.zeros(len(Q),[('p','<i2',3),('a','u1',2),('k','<f4')]); q['p']=np.round(Q[:,:3]); q['a']=Q[:,3:5]; q['k']=Q[:,5]
parts=[mesh(~top),mesh(top),q.tobytes(),open(h+'/tiles.raw','rb').read(),open(h+'/people.raw','rb').read(),open(h+'/light.raw','rb').read()]
d=b''.join(struct.pack('<I',len(p)) for p in parts)+b''.join(parts); open(h+'/../rs/src/hall.bin','wb').write(zlib.compress(d,9)); print([len(p) for p in parts],len(zlib.compress(d,9)))

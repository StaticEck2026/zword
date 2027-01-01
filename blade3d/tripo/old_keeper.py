import sys;sys.path[:0]=[".","tripo"]
import numpy as np,bpy
import wear,crew
bpy.ops.wm.read_factory_settings(use_empty=True)
mk,P=crew.cast("keeper",wear);o=mk(1);d={}
for i,p in enumerate(o):
    w=p.w.mean(0);print(p.name,len(p.t),p.v.min(0).round(3),p.v.max(0).round(3),{wear.BONES[j]:round(float(w[j]),2) for j in np.argsort(-w)[:3] if w[j]>.02},np.unique(p.k)[:6]);d[f"{i}_{p.name}_v"]=p.v;d[f"{i}_{p.name}_t"]=p.t;d[f"{i}_{p.name}_w"]=p.w;d[f"{i}_{p.name}_n"]=p.n
np.savez("v/tripo/old_keeper.npz",**d)

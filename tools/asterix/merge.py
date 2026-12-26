import glob,pickle,numpy as np
c=None;E={}
for f in glob.glob("hv*.pkl"):
    a,e,s=pickle.load(open(f,"rb"));c=a if c is None else c|a;sl=s if f==0 else s
    for k,v in e.items():E.setdefault(k,set()).update(v)
np.save("covall.npy",c);pickle.dump(E,open("edges.pkl","wb"));print("run bytes",int((c&1).sum()),"data",int(((c&4)>0).sum()),"banks",{b:int((c[b*0x4000:b*0x4000+0x4000]&1).sum()) for b in range(32) if (c[b*0x4000:b*0x4000+0x4000]&1).any()})

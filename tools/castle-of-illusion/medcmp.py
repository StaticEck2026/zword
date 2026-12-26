import sys,pickle,subprocess,numpy as np
G=int(sys.argv[1]);me=pickle.load(open("me%d.pkl"%G,"rb"))
raw=subprocess.run(["ffmpeg","-v","error","-i","medh%d/r.mov"%G,"-f","rawvideo","-pix_fmt","rgb24","-vsync","0","-"],capture_output=True).stdout
V=np.frombuffer(raw,"u1").reshape(-1,240,256,3)[:,24:216]
V=V>>6
V=(V[...,0]<<4|V[...,1]<<2|V[...,2]).astype("u1")
idx={}
for i,(J,fr) in enumerate(me):
    for f,x in enumerate(fr):
        y=((x>>22&3)<<4|(x>>14&3)<<2|(x>>6&3)).astype("u1").reshape(192,256);idx.setdefault(y.tobytes(),[]).append((i,f))
    me[i]=(J,[((x>>22&3)<<4|(x>>14&3)<<2|(x>>6&3)).astype("u1").reshape(192,256) for x in fr])
hit={i:set() for i in range(len(me))};seq=[]
for n,v in enumerate(V):
    h=idx.get(v.tobytes());seq.append(h[0][0] if h else None)
    for i,f in h or []:hit[i].add(f)
print(G,"video frames",len(V),"exact match in mine",sum(x is not None for x in seq))
for i,(J,fr) in enumerate(me):print("  ",J,"distinct pictures",len({x.tobytes() for x in fr}),"found",len({fr[f].tobytes() for f in hit[i]}))
np.save("medv%d.npy"%G,V);pickle.dump(seq,open("meds%d.pkl"%G,"wb"))

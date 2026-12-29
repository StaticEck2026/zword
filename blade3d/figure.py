"""The man under the kit, in the stance in which he is dressed (and to which the game's bones belong): joints, corners, weights and how far any point is from his skin.
python figure.py -> tex/figure.npz"""
import numpy as np,sys,os
import person as H
SOLE=.074                                   # what the skate lifts him
A=np.array([.66,0,-.75]);A/=np.linalg.norm(A);c,s=np.cos(.75),np.sin(.75);F=A*c+np.array([0,-s,0])
def make(name="athlete",fist=0.):
    v,G,J=H.body(H.MEN[name]);O,W=H.weights(len(v));p,Q=H.stand(v,J,O,W,A,F,(.085,-.20,-1),(.035,.20,-1),fist=fist)
    d=np.array([0,-(Q["thigh.L"][1]+Q["thigh.R"][1])/2,SOLE-min(p[i][2] for f in G["body"] for i in f)]);p=p+d;Q={k:q+d for k,q in Q.items()}
    B=["hips","spine","chest","neck","head"]+[b+"."+k for k in "LR" for b in("arm","fore","hand")]+[b+"."+k for k in "LR" for b in("thigh","shin","foot")];w=np.zeros((len(p),17))
    for j,o in enumerate(O):
        n,_,k=o.partition(".")
        if n=="clav":w[:,2]+=W[:,j]*.65;w[:,B.index("arm."+k)]+=W[:,j]*.35
        elif n.startswith("finger"):w[:,B.index("hand."+k)]+=W[:,j]
        else:w[:,B.index(o)]+=W[:,j]
    Q["chest"]=(J["spine-1"]+J["spine-2"])/2+d;Q["hips"]=np.array([0,0,Q["thigh.L"][2]+.03]);return p,G,Q,B,w
if __name__=="__main__":
    p,G,Q,B,w=make();b=np.unique(np.array(G["body"]));np.savez("tex/figure.npz",v=p,w=w,bones=B,joints=np.array([Q[b_] for b_ in B]),**{"f_"+k:np.array(f) for k,f in G.items() if len({len(q) for q in f})==1})
    for b_ in B:print(b_,Q[b_].round(3))
    h=p[b][w[b,4]>.6];print("head",h.min(0).round(3),h.max(0).round(3));e=p[np.unique(np.array(G["helper-l-eye"]))];print("eye",e.mean(0).round(3),np.ptp(e,0).round(3))
    f=p[b][w[b,13]>.5];print("foot",f.min(0).round(3),f.max(0).round(3));k=p[b][w[b,7]>.5];print("hand",k.min(0).round(3),k.max(0).round(3));print("arm",[np.linalg.norm(Q[a]-Q[c_]).round(3) for a,c_ in(("arm.L","fore.L"),("fore.L","hand.L"),("thigh.L","shin.L"),("shin.L","foot.L"))])

"""The fighters, seen close: same way as the small figures; skin where the game shows bare hands and faces."""
from men import *
KS={};
for x in pickle.load(open(D+"/../figs.pkl","rb")):
    k,A,p,q,ram=x
    if k[0]==1 and int(ram[0x30])==0x10:KS.setdefault(k[1],A)
BOX={0xd:"10,3,13,7 15,9,22,14",0xe:"8,3,13,7 14,9,21,14 0,14,5,20",0xf:"21,2,26,6 39,3,45,8",0x10:"8,3,14,7 16,8,22,15",0x11:"17,3,22,7 30,13,35,18",0x12:"17,1,28,10",0x13:"19,3,23,6 20,9,26,14",0x1c:"10,3,13,7",0x1d:"17,3,22,7 0,18,5,24",0x1e:"",0x1f:"7,3,12,7 14,8,21,14",0x20:"11,4,15,9 14,12,19,18",0x21:"3,4,8,9 24,0,28,5",0x22:"2,3,7,8 20,0,24,4"}
def fighter(n):
    A=KS[n];ys,xs=np.nonzero(A);x0,y0=xs.min(),ys.min();A=np.pad(A[y0:ys.max()+1,x0:xs.max()+1],1);h,w=A.shape;c=np.where(A>0,A&3,0);o=np.zeros((h,w),int);Y,X=np.mgrid[0:h,0:w]
    out=nd.binary_propagation(np.pad(np.zeros((h-2,w-2),bool),1,constant_values=True),mask=A==0);hole=(A==0)&~out;lab,k=nd.label(hole)
    for i in range(1,k+1):
        if (lab==i).sum()>12:hole&=lab!=i
    a,b,k3=c==1,c==2,c==3;skin=np.zeros((h,w),bool)
    for q in BOX[n].split():l,t,r,u=map(int,q.split(","));skin[t+1:u+2,l+1:r+2]=1
    skin&=b;b=b&~skin
    steel=np.zeros((h,w),bool);lab,k=nd.label(a,S8)
    for i in range(1,k+1):
        q=lab==i;t=nd.binary_dilation(q,S4)&~q
        if n!=0x1e and (Y[q].min()>h*.66 or n==0x22 and X[q].min()>w*.75) and (b&t).sum()==0:steel|=q
    a&=~steel
    for q,m,d,l in((a,"a","ad","al"),(b,"b","bd","bl")):
        o[q]=M[m];r_=lambda dy,dx:sh(q,dy,dx);D_=q&(~r_(-1,0)|~r_(0,-1))&r_(1,0)&r_(0,1);L_=q&(~r_(1,0)|~r_(0,1))&r_(-1,0)&r_(0,-1)&~D_;o[D_]=M[d];o[L_&(r_(-1,-1))]=M[l]
    o[skin]=M["skin"];o[skin&(~sh(skin,-1,0)|~sh(skin,0,-1))&sh(skin,1,0)]=M["skind"];o[hole]=M["w"];o[steel]=M["steel"]
    o[k3]=M["line"];edge=nd.binary_dilation((A==0)&~hole,S4)&k3;ds=nd.distance_transform_edt(~steel) if steel.any() else np.full((h,w),99.)
    block=nd.binary_opening(k3,np.ones((2,2)));boot=block&(ds<11)&(Y>h*.6 if n!=0x22 else X>w*.7)
    for y,x in np.argwhere(k3&~edge&~boot):
        q=o[y-1:y+2,x-1:x+2].ravel();v=[np.isin(q,g).sum() for g in((2,3,4),(5,6,7),(10,11))]
        if max(v)>=2:o[y,x]=(M["ad"],M["bd"],M["skind"])[int(np.argmax(v))]
    o[boot&~edge]=M["boot"];o[boot&~edge&~sh(boot&~edge,1,0)]=M["bootl"]
    return o[1:-1,1:-1],int(x0)-80,int(y0)-80
if __name__=="__main__":
    from PIL import Image
    z=6;S=Image.new("RGB",(7*52*z,2*64*z),(211,233,246))
    for i,n in enumerate(BOX):
        o,_,_=fighter(n);p=palette(0x16,0x12) if i%2 else palette(0x1a,0x28);im=Image.fromarray(p[o]).resize((o.shape[1]*z,o.shape[0]*z),0);S.paste(im,(i%7*52*z,i//7*64*z),Image.fromarray(((o>0)*255).astype("u1")).resize(im.size,0))
    S.save(D+"/../v_m.png")

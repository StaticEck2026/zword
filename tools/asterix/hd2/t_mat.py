from mat import *;from PIL import Image
W=300;S=np.zeros((86,W),bool);S[6:80,8:200]=1;S[40:80,200:290]=1;S[20:36,220:290]=1
L=[("rock",rock,{}),("navy",rock,dict(r="navy")),("brick",brick,{}),("brickmoss",brick,dict(r="olive",moss=.7)),("planks",planks,{}),("up",planks,dict(upright=True,r="ochre")),("ice",ice,{}),("roof",roof,{}),("sand",sand,{}),("plaster",plaster,dict(spots="brown")),("flesh",flesh,{}),("pipes",pipes,{}),("puffs",puffs,{}),("gold",rock,dict(r="gold")),("green",brick,dict(r="green")),("grey",rock,dict(r="stone"))]
C=np.zeros((86*8,W*2,3),"u1");C[:]=(0,85,85)
for i,(n,f,k) in enumerate(L):
    o=f(S,G(i),**k);y,x=i//2*86,i%2*W;m=o[...,3]>0;C[y:y+86,x:x+W][m]=o[m][:,:3]
Image.fromarray(C).resize((W*6,86*24),0).save("a.png")

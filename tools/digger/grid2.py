from inv import *
D=load();G={}
for k,r in sorted(D.items(),key=lambda x:(x[0][1],x[0][2],x[0][0])):
    if k[1]==0:continue
    q=draw(k,r,(52,54,78))
    if q is None:continue
    im,o=q;s=int((im!=np.array([52,54,78])).any(-1).sum())
    if s==0 or im.max()==0:continue
    key=(k[1],k[2],k[3])
    if key not in G or (k[0] not in(0x40,0xf1) and s>G[key][2]):G[key]=(im,o,s,k[0])
def mirror(a,b):return a.shape==b.shape and ((a!=np.array([52,54,78])).any(-1)==(b[:,::-1]!=np.array([52,54,78])).any(-1)).all()
def sheet(L,out,cols=6,z=8,w=40,h=36):
    S=Image.new("RGB",(cols*(w*z+8),-(-len(L)//cols)*(h*z+8)),(20,20,30));d=ImageDraw.Draw(S)
    for i,k in enumerate(L):
        im,o,_,c=G[k];X,Y=i%cols*(w*z+8),i//cols*(h*z+8);x0,y0=(o[0]//4*4-4,o[1]//4*4-4);C=np.zeros((h,w,3),"u1");C[:]=(52,54,78);yy,xx=o[1]-y0,o[0]-x0;q=im[:h-yy,:w-xx];C[yy:yy+q.shape[0],xx:xx+q.shape[1]]=q
        S.paste(Image.fromarray(C).resize((w*z,h*z),0),(X,Y))
        for g in range(0,w,4):d.line([(X+g*z,Y),(X+g*z,Y+h*z)],fill=(150,150,190) if (g+x0)%8==0 else (90,95,130))
        for g in range(0,h,4):d.line([(X,Y+g*z),(X+w*z,Y+g*z)],fill=(150,150,190) if (g+y0)%8==0 else (90,95,130))
        for g in range(0,w,4):
            if (g+x0)%8==0:d.text((X+g*z+1,Y+h*z-10),str(g+x0),fill=(160,255,160))
        for g in range(0,h,4):
            if (g+y0)%8==0:d.text((X+1,Y+g*z),str(g+y0),fill=(160,255,160))
        m=[a for a in G if a[0]==k[0] and a<k and mirror(G[a][0],im)];d.text((X+w*z-150,Y+2),"%d:%04x n%d c%x"%(k+(c,))+(" =m %04x"%m[0][1] if m else ""),fill=(255,255,0))
    S.save(out)
if __name__=="__main__":
    K=sorted(G);print(len(K))
    sheet([k for k in K if k[0]==2 and 0xca63<=k[1]<=0xcb8b],"out/h_yeti.png")
    sheet([k for k in K if k[0]==2 and 0xcbbf<=k[1]<=0xcd37],"out/h_folk.png")
    sheet([k for k in K if k[0]==2 and 0xcdf7<=k[1]<=0xceef],"out/h_skel.png")
    sheet([k for k in K if k[0]==2 and 0xcf0f<=k[1]<=0xd153],"out/h_liz.png")
    sheet([k for k in K if k[0]==2 and 0xd189<=k[1]<=0xd5a9],"out/h_dino.png")
    sheet([k for k in K if k[0]==4]+[k for k in K if k[0]==3]+[(2,0xdd06)+k[2:] for k in K if k[:2]==(2,0xdd06)],"out/h_small.png")
    for a in K:
        if a[0]==2:print("%x"%a[1],G[a][1],G[a][0].shape[:2],"c%x"%G[a][3],[("%x"%b[1]) for b in K if b[0]==2 and b<a and mirror(G[b][0],G[a][0])])

from dg import *
used={};
for k in range(9):
    C=cave(k)
    for b in np.unique(C["map"]):used.setdefault(int(b),set()).add(k)
Q={}
for b in range(NB):
    for j in range(2):
        for i in range(2):
            q=tuple(int(v) for v in BL[b][j*2:j*2+2,i*2:i*2+2].ravel());Q.setdefault(q,[]).append((b,i,j))
L=sorted(Q,key=lambda q:q)
if __name__=="__main__":
    print(NB,"blocks used",len(used),"quarters",len(L))
    S=Image.new("RGB",(20*76,-(-len(L)//20)*84),(40,40,60));d=ImageDraw.Draw(S)
    C0,C3=cave(0),cave(3)
    for n,q in enumerate(L):
        x,y=n%20*76,n//20*84;C=C3 if min(b for b,_,_ in Q[q])>=0x80 else C0
        t=C["tiles"][np.array(q).reshape(2,2)].transpose(0,2,1,3).reshape(16,16);S.paste(Image.fromarray(PAL[np.array(C["pal"][:4])&63][t]).resize((64,64),0),(x,y+18))
        ks=set().union(*[used.get(b,set()) for b,_,_ in Q[q]]);d.text((x,y),"%d:%02x %02x %02x %02x"%(n,*q),fill=(255,255,0));d.text((x,y+9),"x%d "%len(Q[q])+"".join(map(str,sorted(ks))),fill=(150,255,150))
    S.save("out/quart.png")

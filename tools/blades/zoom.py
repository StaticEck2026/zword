import pickle,sys,numpy as np;from PIL import Image,ImageDraw
K=pickle.load(open("figs.pkl","rb"))
def best():
    """one clean picture for each figure of the rink (the first with the players' own tiles)"""
    O={}
    for k,A,p,q,ram in K:
        if k[0]==0 and int(ram[0x18]) in(2,5) and int(ram[0x30]) in(1,2,5,6,7,8,9,13,16):O.setdefault(k[1],[]).append((A,p,q,ram))
    return O
if __name__=="__main__":
    ids=[int(x,16) for x in sys.argv[1:]];O=best();z=9;S=Image.new("RGB",(len(ids)//2*44*z,2*40*z),(120,130,150))
    C=np.array([(120,130,150),(200,40,40),(240,220,120),(0,0,0),(120,130,150),(200,140,60),(120,120,200),(0,0,0)]*2,"u1")
    for i,n in enumerate(ids):
        A=O[n][0][0];c=C[A&7];c[(A>0)&(A&3==1)]=C[1];x,y=i%(len(ids)//2)*44*z,i//(len(ids)//2)*40*z
        S.paste(Image.fromarray(c[80-28:80+12,80-22:80+22]).resize((44*z,40*z),0),(x,y))
        print("%x"%n,len(O[n]),[(hex(int(o[3][0x18])*256+int(o[3][0x30])),o[2].tolist()) for o in O[n]])
    S.save("v_z.png")

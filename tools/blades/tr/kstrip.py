
import sys,os,subprocess,numpy as np;sys.path.insert(0,"art")
import men;from PIL import Image,ImageDraw
P=np.zeros((256,3),"u1");q=np.array(men.palette(0x16,0x12));P[:len(q)]=q;P[0]=(205,228,242)
def strip(rows,out,z=5,n=14):
    e=dict(os.environ,KEEPER=" ".join(rows));b=subprocess.run(["rs/target/release/blades_bench"],env=e,stdout=subprocess.PIPE).stdout;i=0
    I=np.full((len(rows)*52,n*44,3),P[0],"u1")
    for r in range(len(rows)):
        for c in range(n):
            w,h,ox,oy=np.frombuffer(b,"<i4",4,i);i+=16;d=np.frombuffer(b,"u1",w*h,i).reshape(h,w);i+=w*h
            X,Y=c*44+20+ox,r*52+42+oy
            for y in range(h):
                for x in range(w):
                    if d[y,x] and 0<=Y+y<I.shape[0] and 0<=X+x<I.shape[1]:I[Y+y,X+x]=P[d[y,x]]
    I=I[:,:int(os.environ.get("N",14))*44]
    Image.fromarray(I).resize((I.shape[1]*z,I.shape[0]*z),0).save(out)
if __name__=="__main__":strip(sys.argv[3:],sys.argv[1],n=14,z=int(sys.argv[2]))

import sys;sys.path[:0]=["../hd","."]
from figs import *
for run in("run0_2","run1_1"):
    r=pickle.load(open("../hd/rec_%s.pkl"%run,"rb"));n=0;miss=[]
    for i in range(6,len(r)-2,5):
        s=np.frombuffer(zlib.decompress(r[i][1])[0x3f00:],"u1").astype(int);B=[]
        for j in(i-2,i-1,i,i+1):B+=[(x-2,y-2,x+a.shape[1]+2,y+a.shape[0]+2) for x,y,a,_ in figs((r[j][0],r[j+1][1],*r[j][2:]))]
        for k in range(64):
            y=s[k]
            if y==208:break
            if y>=192:continue
            x=s[128+2*k];n+=1
            if not any(a<=x+4<=c and b<=y+9<=d for a,b,c,d in B):miss.append((i,int(x),int(y),int(s[129+2*k])))
    print(run,"pieces on screen",n,"not in my picture",len(miss),miss[:8])

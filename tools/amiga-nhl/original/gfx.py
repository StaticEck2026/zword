import scan,os,sys
from fmt import *
from PIL import Image
def tiles4(d):
    b=np.frombuffer(d,np.uint8);n=len(b)//32;b=b[:n*32].reshape(n,8,4)
    return np.stack([b>>4,b&15],-1).reshape(n,8,8)
def pc(r,g,b):return (r,g,b)
def pal(a,n):return [((W(a+2*i)>>1&7),(W(a+2*i)>>5&7),(W(a+2*i)>>9&7)) for i in range(n)]
LV=[0,52,87,116,144,172,206,255]
def rgb(p):return np.array([[LV[c] for c in x] for x in p]+[[LV[i%16//2]]*3 for i in range(64-len(p))],np.uint8)
def container(a):
    p,q=L(a),L(a+4);d,_=unpack(a+8)
    pl=rgb(pal(a+p,min(64,(q-p)//2))) if p!=0xffffffff else None
    return tiles4(d),pl,a+q
def frames(b,n=None):
    n=n or W(b+2)//2 if W(b)==0 else W(b)//2;r=[]
    for i in range(1,n-1):
        s,e=W(b+2*i),W(b+2*i+2);f=[]
        for k in range(b+s,b+e,8):f.append((SW(k),SW(k+2),W(k+4),W(k+6)&0xf800,R[k+7]&15))
        r.append(f)
    return r
def bbox(f):
    X=[];Y=[]
    for x,y,t,at,sz in f:X+=[x,x+8*((sz>>2)+1)];Y+=[y,y+8*((sz&3)+1)]
    return min(X),min(Y),max(X),max(Y)
def draw(f,T,P,box=None,row=None):
    if not f:return None
    x0,y0,x1,y1=box or bbox(f);o=np.zeros((y1-y0,x1-x0,4),np.uint8)
    for x,y,t,at,sz in f[::-1]:
        w,h=(sz>>2)+1,(sz&3)+1;t+=at&0  # hi bits are attributes
        im=np.zeros((h*8,w*8),np.uint8)
        for i in range(w):
            for j in range(h):
                k=t+i*h+j
                if k<len(T):im[j*8:j*8+8,i*8:i*8+8]=T[k]
        if at&0x800:im=im[:,::-1]
        if at&0x1000:im=im[::-1]
        r=(at>>13&3) if row is None else row
        m=im>0;c=P[r*16+im];s=o[y-y0:y-y0+h*8,x-x0:x-x0+w*8];s[m,:3]=c[m];s[m,3]=255
    return Image.fromarray(o)
def tmap(m,T,P,base=0,w=None,h=None):
    w,h=W(m),W(m+2);o=np.zeros((h*8,w*8,3),np.uint8)
    for j in range(h):
        for i in range(w):
            c=W(m+4+2*(j*w+i));k=(c&0x7ff)-base
            if k<0 or k>=len(T):o[j*8:j*8+8,i*8:i*8+8]=(255,0,255) if k>=0 else 0;continue
            t=T[k]
            if c&0x800:t=t[:,::-1]
            if c&0x1000:t=t[::-1]
            o[j*8:j*8+8,i*8:i*8+8]=P[(c>>13&3)*16+t]
    return Image.fromarray(o)
def tsheet(T,P,cols=32,row=0):
    n=len(T);r=(n+cols-1)//cols;o=np.zeros((r*8,cols*8,3),np.uint8)
    for k in range(n):o[k//cols*8:k//cols*8+8,k%cols*8:k%cols*8+8]=P[row*16+T[k]]
    return Image.fromarray(o)
def montage(ims,cols,bg=(40,60,90),pad=4,scale=1,cell=None):
    w=max(i.width for i in ims);h=max(i.height for i in ims);w,h=cell or(w,h);o=Image.new("RGB",(cols*(w+pad),-(-len(ims)//cols)*(h+pad)),bg)
    for k,i in enumerate(ims):o.paste(i,(k%cols*(w+pad),k//cols*(h+pad)),i if i.mode=="RGBA" else None)
    return o.resize((o.width*scale,o.height*scale),0)
GREY=rgb([])
if __name__=="__main__":
    m=[];f=[]
    for x in scan.out:
        T,P,b=container(x[0])
        if P is None:P=GREY
        if x[5]=="map":m.append(tmap(b,T,P))
        else:
            F=frames(b);print("%x"%x[0],len(F),len(T));f+=[draw(g,T,P) for g in F if g]
    m.sort(key=lambda i:i.height);o=Image.new("RGB",(1600,2400),(90,0,90));X=Y=H=0
    for i in m:
        if X+i.width>1600:X=0;Y+=H+4;H=0
        o.paste(i,(X,Y));X+=i.width+4;H=max(H,i.height)
    o.crop((0,0,1600,Y+H)).save("g1.png");montage(f,24,cell=(64,64)).save("g2.png")

"""Which dots of the game's own pictures belong to its people: they stay as they are."""
from scr import *;from scipy.ndimage import label,binary_dilation,binary_propagation
from PIL import Image
R=load()
def cut(t,boxes,bg,keep=()):
    "in every box: everything that the background colours, coming from the edge of the box, do not reach"
    M=np.zeros(t.shape,bool)
    for x0,y0,x1,y1 in boxes:
        q=t[y0:y1,x0:x1];b=np.isin(q,list(bg));e=np.zeros_like(b);e[0]=e[-1]=1;e[:,0]=e[:,-1]=1
        o=binary_propagation(b&e,mask=b);k=~o;L,n=label(k,np.ones((3,3)))
        if n:
            s=np.bincount(L.ravel());s[0]=0;k=np.isin(L,np.flatnonzero(s>=max(6,s.max()*.004 if not keep else 0)))
        M[y0:y1,x0:x1]|=k
    return M
CARD={0:([(98,64,137,112),(148,70,178,112)],(8,1,10,14,15)),1:([(94,70,122,122),(118,86,146,122)],(14,13,15,3,9)),
2:([(94,60,148,113),(126,76,156,112)],(2,14,1,9,13)),3:([(94,60,121,113),(120,80,146,113)],(2,12)),4:([(78,52,122,113)],(2,3,4,8,9,14)),5:([(86,72,115,120),(122,70,152,120)],(8,9,3,2,1,12)),
6:([(102,64,128,120),(126,80,156,120)],(8,14,15,7)),7:([(100,80,134,120),(134,62,172,120)],(1,10,4,14,12,3,15,13,9,7,8))}
# rows filled between the outlines (box, colours); dots taken away (box, colours or None for all)
FILL={0:[((108,80,136,111),(1,3,9,14))],5:[((124,103,150,120),(1,3))]}
AWAY={2:[((0,112,256,192),None)],3:[((0,112,256,192),None)],4:[((0,112,256,192),None),((120,104,256,113),None),((106,103,124,113),(9,13,14,12,8,1,10)),((90,100,122,113),(14,2)),((96,96,104,112),(9,))],6:[((0,118,256,192),(13,14,7,15,8)),((98,112,107,121),None),((90,119,180,120),(4,))],7:[((98,66,122,86),(7,11,6,5)),((98,84,114,93),(7,6,1,10)),((134,82,142,91),(7,6))],1:[((144,60,160,90),None)]}
def cards():
    o={}
    for i in CARD:
        t=tiles(R["card%d"%i])[0];m=cut(t,*CARD[i])
        for (x0,y0,x1,y1),c in FILL.get(i,()):
            for y in range(y0,y1):
                k=np.flatnonzero(m[y,x0:x1])
                if len(k)>1:q=np.arange(x0+k[0],x0+k[-1]);m[y,q]|=np.isin(t[y,q],c)
        for (x0,y0,x1,y1),c in AWAY.get(i,()):m[y0:y1,x0:x1]&=False if c is None else ~np.isin(t[y0:y1,x0:x1],c)
        o[i]=m
    return o
if __name__=="__main__":
    C=Image.new("RGB",(4*810,1160))
    for i,m in cards().items():
        a=pic(R["card%d"%i]).copy();a[~m]=(255,0,255) if i%2 else (255,90,200);C.paste(Image.fromarray(a[24:120,48:208]).crop((25,25,140,96)).resize((800,494),0),(i%4*810,i//4*580))
    C.save("a.png")

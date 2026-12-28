# the app's icon: a skate on the ice, its blade flashing
import os
import numpy as np;from PIL import Image
n=54;y,x=np.mgrid[:n,:n];B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
o=np.zeros((n,n,3),np.uint8)
# the hall: dark blue with lamps' light, the boards, the ice
o[:]=(18,22,52);L=np.clip(1-np.hypot(x-27,y-8)/34,0,1)*2.4+(B4[y%4,x%4]-.5)*.7;o[L>.6]=(28,36,84);o[L>1.5]=(44,58,124)
o[31:33]=(214,40,58);o[33:37]=(226,232,244);o[37:39]=(240,180,40);o[39:]=(208,234,247);o[39]=(150,190,220)
o[(y>39)&((x+2*y)%31<7)]=(234,247,255)
for a,b,w in((6,46,9),(36,50,10),(24,43,6)):o[b,a:a+w]=(170,206,232)
S='''
.........KKKKKKKKKK...........
........KWWLRRRRRRRK..........
........KWLRRRRRRRRK..........
.........KRRRRRRRRDK..........
.........KbbbbbbbbbK..........
.........KBBBBBBBBcK..........
.........KBBBBBBBWWK..........
.........KBBBBBBBcWWK.........
.........KBBBBBBBWWcK.........
.........KBBBBBBBcWWKK........
.........KBBBBBBBBcWWWKK......
.........KbBBBBBBBBcWcWbKKK...
.........KbBBBBBBBBBBcBBBbbKK.
.........KcbBBBBBBBBBBBBBBBbbK
.........KccccccccccccccccccBK
.........KKKKKKKKKKKKKKKKKKKKK
..........K1K..KK1K.....K1K...
..........K11KK11K.....K11K...
........KKK1111111KKKKK111KKKK
........K22222222222222222222K
........K13333333333333333331K
.........KKKKKKKKKKKKKKKKKKKK.
'''.strip("\n").split("\n")
C=dict(K=(12,14,30),W=(250,252,255),L=(255,150,140),R=(222,44,58),D=(150,24,44),B=(52,84,196),b=(108,146,240),c=(30,46,124))
C.update({'1':(150,170,204),'2':(250,253,255),'3':(186,206,232)})
ox,oy=8,20
for j in range(6):   # what the ice gives back
    for i,k in enumerate(S[-3-j]):
        q=(oy+len(S)+j,ox+i)
        if k!='.' and q[0]<n and (i+j)%2==0:o[q]=(o[q].astype(int)*2+np.array(C[k]))//3
for j,l in enumerate(S):
    for i,k in enumerate(l):
        if k!='.':o[oy+j,ox+i]=C[k]
for i in range(-5,6):   # the flash on the steel
    for q in((0,i),(i,0)):o[oy+19+q[0],ox+27+q[1]]=(255,255,255) if abs(i)<4 else (190,220,250)
o=o[9:53,4:48];n=44
i=Image.fromarray(o)
for q,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):
    d="rs/android/res/mipmap-"+q;os.makedirs(d,exist_ok=True)
    big=Image.new("RGB",(80,80));big.paste(i.resize((80,80),0));w=np.pad(o,((11,11),(11,11),(0,0)),"edge")
    Image.fromarray(w).resize((s*108//48,)*2,0 if s==192 else Image.LANCZOS).save(d+"/puck.png")
    i.resize((880,880),0).resize((s,s),Image.LANCZOS).save(d+"/icon.png")
i.resize((660,660),0).save("v/a.png")

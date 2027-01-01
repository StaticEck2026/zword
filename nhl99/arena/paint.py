# paints everything the arena is covered with: fifteen tiles and the lettering for the light boards
import numpy as np,random,sys
from PIL import Image,ImageDraw,ImageFont
R=np.random.RandomState(99); random.seed(99); N=128
def noise(h,w,a,b=1):
    n=R.rand((h+b-1)//b,(w+b-1)//b); return (np.kron(n,np.ones((b,b)))[:h,:w]-.5)*2*a
def flat(c,a=5,b=2,h=N,w=N): return np.dstack([np.full((h,w),float(k)) for k in c])+(noise(h,w,a,b)+noise(h,w,a*.6))[...,None]
def box(t,x0,y0,x1,y1,c,k=1.): t[y0:y1,x0:x1]=t[y0:y1,x0:x1]*(1-k)+np.array(c,float)*k
def out(t,a=None):
    t=np.clip(t,0,255).astype('uint8'); a=np.full(t.shape[:2],255,'uint8') if a is None else a.astype('uint8'); return np.dstack([t[...,:3],a])
T=[]
# 0 the floor of a row, 1 its front
t=flat((92,94,100)); t[:10]*=.72; t[-8:]*=1.18; t[:,::64]*=.85
for _ in range(26): x,y=R.randint(0,N-6),R.randint(12,N-10); box(t,x,y,x+R.randint(2,6),y+R.randint(1,4),random.choice([(190,190,180),(60,62,70),(150,60,50),(70,90,140)]),.5)
T.append(out(t))
t=flat((78,80,87)); t[:6]*=1.35; t[-20:]*=np.linspace(1,.55,20)[:,None,None]; t[:,::32]*=.8; T.append(out(t))
# 2 backs of the seats, four to a tile, 3 what one sits on
def seats(pan):
    t=flat((20,21,26),3); a=np.zeros((N,N))
    for i in range(4):
        x=i*32+3; h=0 if pan else 4
        for y in range(h,N):
            k=0 if y>h+5 else (5-(y-h))//2; c=np.array((52,66,104) if not pan else (60,75,116),float)*(1.25-.5*(y-h)/N); t[y,x+k:x+26-k]=c; a[y,x+k:x+26-k]=255
            t[y,x+k:x+k+2]*=1.35; t[y,x+24-k:x+26-k]*=.6
        box(t,x+4,h+14,x+22,h+16,(28,36,60),.8); box(t,x+4,h+70,x+22,h+72,(28,36,60),.8)
        if not pan: box(t,x+10,h+22,x+16,h+30,(214,218,226),.9); box(t,x+12,h+24,x+14,h+28,(60,66,80))
    return out(t,a)
T+=[seats(0),seats(1)]
# 4 steps of a stairway: a bright edge on each
t=flat((116,118,122)); box(t,0,N-16,N,N,(226,186,52)); t[N-16:N]+=noise(16,N,18)[...,None]; t[:8]*=.7; box(t,58,0,70,N,(132,134,138),.5); T.append(out(t))
# 5 suites: a lit room behind glass, people inside, a counter in front
t=flat((34,30,30),3); box(t,4,6,124,100,(150,112,66)); t[6:100,4:124]*=np.linspace(1.35,.62,94)[:,None,None]
for x in(18,50,82,112): box(t,x-5,10,x+5,13,(255,244,208)); box(t,x-9,13,x+9,15,(255,226,160),.5)
box(t,14,30,50,54,(24,34,60)); box(t,16,32,48,52,(70,130,196)); box(t,20,44,40,48,(226,234,240)); box(t,70,24,110,26,(90,60,36)); box(t,74,34,108,60,(98,70,44),.7)
for x in range(8,120,11):
    if R.rand()<.78:
        y=60+R.randint(0,9); c=random.choice([(38,40,54),(150,40,44),(210,210,214),(54,84,150),(74,76,82),(128,96,66)]); s=random.choice([(214,164,128),(170,118,84),(112,74,52),(232,188,154)])
        box(t,x,y+8,x+9,100,c); box(t,x,y+8,x+2,100,[k*.7 for k in c]); box(t,x+2,y,x+7,y+8,s); box(t,x+2,y-1,x+7,y+2,random.choice([(40,28,20),(90,60,34),(180,150,90),(20,20,22)]))
for k in range(26): t[8+k:12+k,70-k:84-k]+=12
box(t,0,0,4,N,(58,60,68)); box(t,124,0,128,N,(40,42,48)); box(t,0,0,N,5,(70,72,80)); box(t,0,100,N,104,(150,152,160)); box(t,0,104,N,N,(44,46,54)); t[104:]*=np.linspace(1.15,.7,24)[:,None,None]; T.append(out(t))
# 6 underside of the balcony with lamps
t=flat((46,48,55),3); t[::32]*=.6; t[:,::64]*=.6
yy,xx=np.mgrid[:N,:N]
for x,y in((32,40),(96,40)): d=np.hypot(xx-x,yy-y); t+=np.clip(1-d/30,0,1)[...,None]**2*np.array((150,138,104)); box(t,x-4,y-4,x+4,y+4,(255,250,230))
T.append(out(t))
# 7 an entrance: lit passage seen from the seats
t=flat((70,72,80),3); box(t,10,12,118,N,(196,176,136)); t[12:,10:118]*=np.linspace(1.15,.5,N-12)[:,None,None]
for k in range(16): box(t,10+k,12+k//2,12+k,N,(120,108,88),.45); box(t,116-k,12+k//2,118-k,N,(96,86,72),.45)
box(t,26,20,102,26,(255,250,230)); box(t,28,42,100,N,(92,84,76),.6); box(t,34,0,94,10,(236,240,244)); D=ImageDraw.Draw(i:=Image.fromarray(out(t)))
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; D.text((64,5),"EXIT",font=ImageFont.truetype(B,9),fill=(200,30,36,255),anchor="mm"); D.rectangle([44,66,56,118],fill=(40,44,62,255)); D.rectangle([46,58,54,66],fill=(206,158,124,255)); D.rectangle([70,72,80,118],fill=(150,46,50,255)); D.rectangle([72,64,79,72],fill=(120,80,58,255)); T.append(np.array(i))
# 8 plain dark wall with panels, 9 roof deck
t=flat((40,42,50),3); t[:,::32]*=.7; t[:,1::32]*=1.2; t[::64]*=.7; T.append(out(t))
t=flat((26,28,34),2); t[:,::16]*=.72; t[:,2::16]*=1.25; T.append(out(t))
# 10 lattice of the roof beams
i=Image.new("RGBA",(N,N),(0,0,0,0)); D=ImageDraw.Draw(i)
def bar(p,w,c): D.line(p,fill=(*[int(k*.62) for k in c],255),width=w); D.line([(x-1,y-1) for x,y in p],fill=(*c,255),width=max(1,w-3))
for p in(((0,N),(64,0)),((64,0),(N,N)),((64,0),(64,N))): bar(p,7,(118,124,136))
for y in(5,N-6): bar(((0,y),(N,y)),12,(142,148,160))
for x in(0,64,N): D.rectangle([x-8,0,x+8,12],fill=(96,100,112,255)); D.rectangle([x-8,N-12,x+8,N],fill=(96,100,112,255))
t=np.array(i); t[...,:3]=np.clip(t[...,:3]+noise(N,N,6)[...,None],0,255); T.append(t)
# 11 a bank of lamps, lit
t=flat((50,52,60),3)
for y in(32,96):
    for x in(21,64,107): d=np.hypot(xx-x,yy-y); t+=np.clip(1.25-d/22,0,1)[...,None]**.7*np.array((238,240,250)); t[(d>18)&(d<20)]*=.7
T.append(out(t))
# 12 glass rail with a metal top
t=flat((176,196,210),4); a=np.full((N,N),46.); t[:14]=flat((206,210,216),6)[:14]; a[:14]=255; a[14:18]=150; a[:,60:64]=170; a[:,0:2]=170
for k in range(40): a[20+k,20+k:30+k]=84
T.append(out(t,a))
# 13 casing of the cube, 14 handrail of the stairs
t=flat((36,38,46),3); box(t,0,0,N,6,(104,108,120)); box(t,0,N-6,N,N,(20,22,28)); t[:,::64]*=.6
for x in(8,56,72,120): box(t,x-2,12,x+2,16,(120,124,134)); box(t,x-2,N-18,x+2,N-14,(120,124,134))
T.append(out(t))
t=flat((216,178,56),8); a=np.zeros((N,N)); a[:16]=255; a[56:66]=255; a[:,:12]=255; t[8:16]*=.7; T.append(out(t,a))
open("tiles.raw","wb").write(b"".join(k.tobytes() for k in T)); print(len(T),"tiles")
# the boards of light: white, one message a line, 1024 by 32 each; made-up names and hockey jokes only
M=["NHL 99 REMIX|EA SPORTS|NHL 99 REMIX|EA SPORTS","MAKE SOME NOISE!|LET'S GO!|MAKE SOME NOISE!|LET'S GO!","POCKY CORE|THE DRINK THAT BODYCHECKS BACK","PUCK IT. SHIP IT.|FROZEN RUBBER PARCEL SERVICE","SLAPSHOT SAUSAGES|TOP SHELF, EXTRA MUSTARD","ICING ON THE CAKE|BAKERY - TWO MINUTES FOR BISCUITS","HAT TRICK HATS|BUY TWO, THROW ONE","FIVE HOLE DOUGHNUTS|ALWAYS A GAP IN THE MIDDLE","ZAM & BONEY|SMOOTH OPERATORS SINCE 1949","TOOTH & PUCK DENTAL|WE'LL FILL THE GAP","STICK TOGETHER GLUE|NO MORE BROKEN TWIGS","COLD FEET SKATES|RUN OUT OF THEM"]
C=[(18,40,104),(190,24,38),(214,70,20),(20,92,60),(150,26,30),(120,60,24),(70,30,110),(190,40,110),(24,100,150),(16,120,130),(60,66,80),(20,70,160)]
im=Image.new("RGB",(1024,16*32),(238,241,246)); D=ImageDraw.Draw(im)
def fit(s,w,h,n=27):
    while n>6:
        f=ImageFont.truetype(B,n); b=f.getbbox(s)
        if b[2]-b[0]<=w and b[3]-b[1]<=h: return f
        n-=1
for k,(m,c) in enumerate(zip(M,C)):
    y=k*32; p=m.split("|"); D.rectangle([0,y,1023,y+2],fill=c); D.rectangle([0,y+29,1023,y+31],fill=c)
    if len(p)==4: X=[(0,256),(256,512),(512,768),(768,1024)]
    else: X=[(0,420),(420,1024)]
    for j,(s,(a,b)) in enumerate(zip(p,X)):
        if j%2==0: D.rectangle([a+10,y+6,b-10,y+25],fill=c)
        D.text(((a+b)//2,y+16),s,font=fit(s,b-a-36,19 if j%2 else 16),fill=(255,255,255) if j%2==0 else c,anchor="mm")
for k,(s,b,f) in enumerate((("GOAL!",(200,16,32),(255,255,255)),("GOAL!",(255,255,255),(200,16,32)))):
    y=(12+k)*32; D.rectangle([0,y,1023,y+31],fill=b)
    for j in range(8): D.text((j*128+64,y+16),s,font=ImageFont.truetype(B,26),fill=f,anchor="mm")
# figures and letters for the cube: 0-9, colon, dot, in a grid of 32 by 32
for k,s in enumerate("0123456789:-ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    x,y=k%32*32,(14+k//32)*32; D.rectangle([x,y,x+31,y+31],fill=(0,0,0)); D.text((x+16,y+16),s,font=ImageFont.truetype(B,30),fill=(255,255,255),anchor="mm")
D.rectangle([38%32*32,15*32,1023,16*32],fill=(0,0,0)); im.save("light.png"); open("light.raw","wb").write(im.convert("RGBA").tobytes())
g=Image.new("RGB",(8*132,2*132),(120,0,120))
for k,t in enumerate(T): q=Image.fromarray(t); g.paste(q,(k%8*132,k//8*132),q)
g.save("tiles.png")

"""Puts a recorded run into the new look: compose.py RUN OUT FIRST LAST | -still N"""
import sys;sys.path[:0]=["../hd","."]
import os,subprocess,skia,math,random,numpy as np,pickle
from figs import *
from art import *
import art
H="../hd/";F=dict(clouds=.05,coast=.10,village=.22,woods=.42,thicket=.7)
ST=os.environ.get("STYLE","old");NAME=dict(A="A  HAIRLINE",B="B  FINE PEN",C="C  FINE EDGE, HAIRLINE INSIDE",old="BEFORE")
IM=lambda n:skia.Image.fromarray(np.load(H+n).copy())
class Show:
    def __init__(s,run):
        s.r=pickle.load(open(H+"rec_%s.pkl"%run,"rb"));s.run=run;s.L={n:IM("L_%s.npy"%n) for n in("sky",*F)};
        for n,k in(("village",.1),("woods",.2),("thicket",.08)):
            q=np.load(H+"L_%s.npy"%n).astype("f4");al=q[...,3:]/255;q[...,:3]=q[...,:3]*(1-k)+np.array([200,228,222])*k*al;s.L[n]=skia.Image.fromarray(q.round().astype("u1"))
        s.lev=IM("L_level.npy");s.fg=IM("L_front.npy");s.fc={};s.pens=pickle.load(open(H+"pens.pkl","rb")) if ST!="old" else {};s.smoke=pickle.load(open(H+"smoke.pkl","rb"))
        s.top=np.load(H+"top.npy");s.big=skia.Font(skia.Typeface.MakeFromFile(H+"LuckiestGuy.ttf"),46);s.small=skia.Font(skia.Typeface.MakeFromFile(H+"LuckiestGuy.ttf"),25);s.head=None
        R=random.Random(8);s.birds=[(R.uniform(0,2600),R.uniform(150,420),R.uniform(1.6,2.9),R.uniform(.7,1.25),R.random()*9) for _ in range(9)];s.leaves=[(R.uniform(0,2400),R.uniform(0,1300),R.uniform(1.2,2.6),R.random()*9,R.choice(["8ED04F","E0B13E","D9793A","5DB043"])) for _ in range(11)]
        s.bf=[(R.uniform(300,13500),R.uniform(520,700),R.random()*9,R.choice(["FFD84A","FF9AC0","9AD8FF","FFFFFF"])) for _ in range(22)]
        s.S=skia.Surface(np.zeros((VH,VW,4),"u1")) if 0 else None;s.a=np.zeros((VH,VW,4),"u1");s.S=skia.Surface(s.a);s.near=skia.SamplingOptions(skia.FilterMode.kNearest)
    def fig(s,a,P):
        k=(a.shape,a.tobytes(),P.tobytes())
        if k not in s.fc:s.fc[k]=skia.Image.fromarray(np.ascontiguousarray(s.pens[(ST,)+k] if (ST,)+k in s.pens else np.clip(drawn(a,P,ST),0,255).round().astype("u1")),skia.kRGBA_8888_ColorType)
        return s.fc[k]
    def text(s,x,y,t,f,col="FFFFFF",w=9):
        c=s.S.getCanvas();q=line(INK,w);c.drawString(t,x,y+3,f,q);c.drawString(t,x,y,f,q);c.drawString(t,x,y,f,fill(col))
    def frame(s,i):
        r=s.r[i];n=s.r[min(i+1,len(s.r)-1)];A=np.frombuffer(r[0],"u1").astype(int);c=s.S.getCanvas();gi=int(A[0x71]+256*A[0x72]);gc=gi+A[0x70]/256;cam=min(max(gc-32,0),2304-320);X=round(cam*K);cam=X/K;t=i/49.7
        d=c.drawImage;d(s.L["sky"],0,0)
        x=(X*F["clouds"]+i*.55)%(s.L["clouds"].width());d(s.L["clouds"],-x,0)
        if x>s.L["clouds"].width()-VW:d(s.L["clouds"],s.L["clouds"].width()-x,0)
        for bx,by,v,k,ph in s.birds:
            u=(bx+i*v-X*.12)%2300-150;y=by+math.sin(t*.8+ph)*16;w=26*k;f=math.sin(t*9*(.8+k*.3)+ph)*.8;f=f if math.sin(t*.5+ph)>-.3 else .25;p=smooth([(u-w,y-w*f*.9),(u-w*.45,y-w*f*.75),(u,y),(u+w*.45,y-w*f*.75),(u+w,y-w*f*.9)]);c.drawPath(p,line("3B4A66",5.5*k));
        d(s.L["coast"],-X*F["coast"],0)
        ox=X*F["village"]
        for a,(sx,sy) in enumerate(s.smoke):
            if -200<sx-ox<VW+200:
                for j in range(6):
                    q=((t*.23+j/6+a*.13)%1);c.drawPath(circle(sx-ox+math.sin(q*5+a)*14+q*46,sy-q*165,9+q*25),fill("FFFFFF",int(205*(1-q)**1.2)))
        d(s.L["village"],-ox,0);d(s.L["woods"],-X*F["woods"],0);d(s.L["thicket"],-X*F["thicket"],0);d(s.lev,-X,0)
        for bx,by,ph,co in s.bf:
            u=bx+math.sin(t*.7+ph)*90+math.sin(t*1.9+ph)*30-X;y=by+math.sin(t*1.3+ph*2)*46
            if -30<u<VW+30:
                w=3+11*abs(math.sin(t*11+ph))
                for sg in(-1,1):q=union([circle(u+sg*w*.62,y-5,w*.62,9),circle(u+sg*w*.5,y+6,w*.45,6)]);c.drawPath(q,fill(co));c.drawPath(q,line(INK,2.6))
                c.drawLine(u,y-9,u,y+9,line(INK,4))
        for lx,ly,v,ph,co in s.leaves:
            u=(lx-i*v*.9-X*1.05)%2100-90;y=(ly+i*v)%1240-80;c.save();c.translate(u+math.sin(t*1.5+ph)*34,y);c.rotate(math.sin(t*2+ph)*70);q=skia.Path();q.moveTo(-14,0);q.quadTo(0,-12,15,0);q.quadTo(0,12,-14,0);c.drawPath(q,fill(co));c.drawPath(q,line(INK,3));c.drawLine(-16,0,8,0,line(INK,2.2));c.restore()
        P=pal(r[2])[16:]
        for fx,fy,a,ix in figs((r[0],n[1],*r[2:]))[::-1]:
            b=ix&8191;wx=(fx+A[b+0xc]/256+(gc if b==0x200 else gi)-cam-2)*K;wy=TOP+(fy-32-2)*K
            if -400<wx<VW+100:d(s.fig(a,P),round(wx),wy)
        d(s.fg,-X*1.35,0);s.bar(c,A,r,i)
        if os.environ.get("LABEL"):
            q=NAME[ST];w=s.big.measureText(q);b=skia.Path().addRoundRect(skia.Rect.MakeLTRB(30,VH-104,96+w,VH-22),22,22);c.drawPath(b,fill("1E2A44",225));c.drawPath(b,line("F4D27A",4.5));s.text(62,VH-45,q,s.big)
        return s.a
    def bar(s,c,A,r,i):
        if s.head is None:
            v=np.frombuffer(zlib.decompress(r[1]),"u1");T=np.unpackbits(v.reshape(-1,8,4),axis=2).reshape(-1,8,4,8);T=T[:,:,0]|T[:,:,1]<<1|T[:,:,2]<<2|T[:,:,3]<<3;nt=v[0x3800+(0 if (r[3][2]&14)==14 else -0x800):][:1792].view("<u2").reshape(28,32);o=np.zeros((32,24),"u1");
            for y in range(4):
                for x in range(3):
                    e=int(nt[y,x]);g=T[e&511];g=g[:,::-1] if e&512 else g;g=g[::-1] if e&1024 else g;o[y*8:y*8+8,x*8:x*8+8]=g+(16 if e&0x800 else 0)
            s.bar_im=o;s.head=1;PP=pal(r[2]);import scipy.ndimage as nd
            def icon(h,k):
                lab,_=nd.label(np.isin(h,[q for q in range(32) if PP[q].sum()==0]));edge=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]);h[np.isin(lab,[e for e in edge if e])]=255;return skia.Image.fromarray(np.ascontiguousarray(np.clip(drawn(h,PP,ST,k),0,255).round().astype("u1")))
            s.head=icon(o[0:16,8:24].copy(),5);s.bone=icon(o[16:32,8:24].copy(),4)
        def box(x,w,y=22,h=84):q=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x,y,x+w,y+h),26,26);c.drawPath(q,fill("1E2A44",165));c.drawPath(q,line("F4D27A",4.5));return q
        box(30,196);c.drawImage(s.head,38,12);s.text(136,82,"x%d"%A[0x9d],s.big)
        box(250,64+62*A[0x9b])
        for k in range(A[0x9b]):
            x=312+62*k;y=64;b=1+.05*math.sin(i*.12+k);q=skia.Path();q.moveTo(x,y+23*b);q.cubicTo(x-40*b,y-4,x-22*b,y-32*b,x,y-11);q.cubicTo(x+22*b,y-32*b,x+40*b,y-4,x,y+23*b);on=k<A[0x9a];c.drawPath(q,fill("E8313A" if on else "4A5470"));
            if on:c.drawPath(circle(x-11,y-9,6,5),fill("FFB3AE"))
            c.drawPath(q,line(INK,5))
        x=250+64+62*A[0x9b]+22;box(x,196);c.drawImage(s.bone,x+18,24);s.text(x+100,82,"x%02d"%A[0x9f],s.big)
        sc="".join(str(v&15) for v in A[0xc0:0xc7][::-1]);w=s.big.measureText(sc);box(VW/2-150,300);s.text(VW/2-w/2,82,sc,s.big,"FFE27A")
        box(VW-262,232);x,y=VW-214,64;c.drawPath(circle(x,y,25),fill("FBF6E6"));c.drawPath(circle(x,y,25),line(INK,5));a=i*.02;c.drawLine(x,y,x+17*math.sin(a),y-17*math.cos(a),line(INK,4.5));c.drawLine(x,y,x+10,y+5,line(INK,4.5));s.text(VW-172,82,"%x%02x"%(A[0xa3]&15,A[0xa2]),s.big)
        for k in range(2):box(VW-262-104*(k+1),84)
def front():
    w=int((2304-320)*6*1.35)+VW;L=Layer(w);R=random.Random(77);c=L.c;x=200
    while x<w:
        for j in range(R.randint(5,9)):
            q=x+j*R.uniform(22,30);h=R.uniform(40,92);b=R.uniform(-26,26);p=skia.Path();p.moveTo(q-9,VH+9);p.quadTo(q-5,VH-h*.5,q+b,VH-h);p.quadTo(q+7,VH-h*.45,q+11,VH+9);p.close();c.drawPath(p,fill("16362B"));c.drawPath(p,line("0D241D",3))
        if R.random()<.6:r=R.uniform(34,56);c.drawPath(blob(x-30,VH+14,r*1.6,r,8,R),fill("16362B"))
        x+=R.uniform(420,1100)
    np.save(H+"L_front.npy",L.a)
if __name__=="__main__":
    if sys.argv[1]=="front":front();sys.exit()
    S=Show(sys.argv[1])
    if sys.argv[2]=="-still":
        for n in map(int,sys.argv[3:]):skia.Image.fromarray(S.frame(n).copy()).save(H+"still_%s_%d.png"%(sys.argv[1],n),skia.kPNG)
        sys.exit()
    a,b=int(sys.argv[3]),min(int(sys.argv[4]),len(S.r)-1);p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt",{skia.kN32_ColorType:"rgba"}.get(None,"rgba"),"-s","1920x1080","-r","49.7","-i","-","-c:v","libx264","-preset","veryfast","-threads","1","-crf","20","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(S.frame(i).tobytes())
    p.stdin.close();p.wait();print("done",a,b)

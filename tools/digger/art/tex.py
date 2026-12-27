"""All materials: shade 0..255, kind of colour, way to the middle of the stone (dots)."""
from stone import *;from PIL import Image;import sys
def pack(V,DX,DY,K):
    c=lambda a:np.clip(np.round(a),-120,120).astype(np.int8)
    return dict(v=(np.clip(V,0,.999)*256).astype("u1"),k=K.astype("u1"),dx=c(DX),dy=c(DY))
def rock(seed,sizes,flat=1.12,edgy=.5,corners=(6,9),gap=.68,crk=70,rough=.10,moss=.0,kinds=3,bed=(9,5)):
    r=np.random.default_rng(seed)
    P0=scatter(N,[(bed[0],.55),(bed[1],.2)],r,flat=1.1,gap=.62);A=stones(N,P0,r,flat=1.1,corners=(6,9),edgy=.4,high=.8);V0=shine(*A[:4],A[6],r,.10)*.62
    P=scatter(N,sizes,r,flat=flat,gap=gap);B=stones(N,P,r,flat=flat,corners=corners,edgy=edgy);V=shine(*B[:4],B[6],r,rough)
    I=B[3];on=I>=0;each=r.normal(0,.05,len(P)+1);V=np.where(on,V+each[I],V0)
    d=nd.distance_transform_edt(np.tile(~on,(3,3)))[N:2*N,N:2*N];V=np.where(on,V,V*np.clip(.45+d*.09,0,1))
    c=cracks(N,r,crk);V-=c*.16*on;V+=np.roll(c,1,0)*.06*on;V+=tnoise(N,3,r,2)*.03
    kind=r.integers(0,kinds,len(P)+1);K=np.where(on,kind[I],0)
    if moss>0:  # grows on what looks upwards
        m=(-B[2]*1.1+tnoise(N,22,r)*.5+tnoise(N,4,r,2)*.35)>1.05-moss;m&=on;K=np.where(m,3,K);e=m&~np.roll(m,1,0);V=np.where(m,V*.92+.05+tnoise(N,2,r,1)*.07,V);V-=(np.roll(m,1,0)&~m)*.10
    return pack(V,np.where(on,B[4],A[4]),np.where(on,B[5],A[5]),K)
def soil(seed):
    r=np.random.default_rng(seed);P=scatter(N,[(9,.16),(6,.16),(3.6,.10)],r,flat=1.55,gap=.80);B=stones(N,P,r,flat=1.55,corners=(5,8),edgy=.62,high=.9);V=shine(*B[:4],B[6],r,.10)
    on=B[3]>=0;b=tnoise(N,26,r)*.10+tnoise(N,6,r)*.10+tnoise(N,2,r,1)*.07;d=nd.distance_transform_edt(np.tile(~on,(3,3)))[N:2*N,N:2*N];e=.33+b-np.clip(.22-d*.07,0,1);g=r.random((N,N));e+=(g>.985)*.22-(g<.02)*.12
    V=np.where(on,V*.90,e);f=cracks(N,r,40,40);V-=f*.10*~on;K=np.where(on,1+(np.random.default_rng(5).integers(0,2,len(P)+1))[B[3]],0);return pack(V,np.where(on,B[4],0),np.where(on,B[5],0),K)
def sand(seed):
    r=np.random.default_rng(seed);y,x=np.mgrid[0:N,0:N];w=tnoise(N,70,r)*14+tnoise(N,24,r)*4
    p=(y*2+x+w*3.2)*2*np.pi/ (N/24);s=np.sin(p);v=.60+.13*np.where(s>0,s**.7,-(abs(s)**1.4))+tnoise(N,46,r)*.08;g=r.random((N,N));v+=(g>.93)*.12-(g<.09)*.13+tnoise(N,2,r,1)*.05
    P=scatter(N,[(4.2,.018),(2.6,.02)],r,gap=2.2);B=stones(N,P,r,corners=(5,8),high=.9);on=B[3]>=0;S=shine(*B[:4],B[6],r,.05);sh=np.roll(np.roll(on,2,0),1,1)&~on;v=np.where(on,S*.9,v-sh*.2);return pack(v,np.zeros((N,N)),np.zeros((N,N)),np.where(on,1,0))
def ice(seed):
    r=np.random.default_rng(seed)
    P0=scatter(N,[(20,.5),(11,.35)],r,flat=1.05,gap=.52);A=stones(N,P0,r,flat=1.05,corners=(5,8),edgy=.94,high=.6);V0=shine(*A[:4],A[6],r,.02,bumps=9)*.66+.04
    P=scatter(N,[(26,.42),(17,.40),(10,.30),(6,.12)],r,flat=1.05,gap=.56);B=stones(N,P,r,flat=1.05,corners=(5,8),edgy=.94,high=1.0);V=shine(*B[:4],B[6],r,.022,bumps=9)
    I=B[3];on=I>=0;each=r.normal(0,.05,len(P)+1);V=np.where(on,V+each[I],V0);y,x=np.mgrid[0:N,0:N]
    # light inside: slanted streaks and trapped bubbles
    st=np.sin((x+y*.6+tnoise(N,60,r)*22)*2*np.pi/(N/16))>.90;V+=st*on*.10;c=cracks(N,r,60,34);V+=c*.20*on;g=r.random((N,N));V+=(g>.994)*.35*on;rim=on&(B[6]>.90);V+=rim*np.where((B[1]+B[2])<-.2,.34,-.10)
    kind=r.integers(0,3,len(P)+1);return pack(V,np.where(on,B[4],A[4]),np.where(on,B[5],A[5]),np.where(on,kind[I],0))
def crystal(seed):
    t=rock(seed,[(23,.24),(15,.30),(10,.24),(6,.10)],edgy=.9,corners=(5,7),crk=30,rough=.03,kinds=3);return t
def hewn(seed,bw=40,bh=24):
    "blocks cut by hand, laid in courses, worn"
    r=np.random.default_rng(seed);bh=N//(N//bh);rows=N//bh;V=np.zeros((N,N));DX=np.zeros((N,N));DY=np.zeros((N,N));K=np.zeros((N,N),int);y,x=np.mgrid[0:N,0:N].astype(float);wb=tnoise(N,14,r)*1.6;wc=tnoise(N,14,r)*1.6
    b=tnoise(N,5,r,3)
    for j in range(rows):
        cuts=[0];
        while cuts[-1]<N-bw*.8:cuts.append(cuts[-1]+int(r.uniform(.62,1.35)*bw))
        cuts=np.array(cuts[:-1]) if N-cuts[-1]<bw*.6 else np.array(cuts);off=int(r.integers(0,N))
        ww=np.diff(np.append(cuts,N))
        for c,w in zip(cuts,ww):
            u=((x-off-c+N/2)%N)-N/2-w/2+wb;v=y-(j*bh+bh/2)+wc;hw=w/2-1.2;hh=bh/2-1.2;q=((abs(u)/hw)**7+(abs(v)/hh)**7)**(1/7);k=q<1
            if not k.any():continue
            ex=np.clip((abs(u)-hw+5)/5,0,1)*np.sign(u);ey=np.clip((abs(v)-hh+5)/5,0,1)*np.sign(v)
            l=.50+r.normal(0,.05)-ex*.16-ey*.26+b*.07;V=np.where(k,l,V);DX=np.where(k,-u,DX);DY=np.where(k,-v,DY);K=np.where(k,r.integers(0,3),K)
    on=V>0;gx=np.roll(b,-1,1)-np.roll(b,1,1)+np.roll(b,-1,0)-np.roll(b,1,0);V=np.where(on,V-gx*.28,.08+b*.03);c=cracks(N,r,60,30);V-=c*.2*on;V+=np.roll(c,1,0)*.09*on;g=r.random((N,N));V-=(g>.985)*.12*on
    return pack(V,DX,DY,K)
def snow(seed):
    r=np.random.default_rng(seed);v=.80+tnoise(N,40,r)*.10+tnoise(N,9,r)*.05;g=r.random((N,N));v+=(g>.985)*.18-(g<.03)*.10;return pack(v,np.zeros((N,N)),np.zeros((N,N)),np.zeros((N,N)))
ALL=dict(round=lambda:rock(3,[(25,.26),(17,.30),(11,.22),(7,.10)],moss=.55),blunt=lambda:rock(8,[(31,.30),(20,.32),(12,.22),(7,.10)],flat=1.3,edgy=.78,corners=(5,8),crk=130,rough=.13,moss=.2),soil=lambda:soil(4),sand=lambda:sand(5),ice=lambda:ice(6),crystal=lambda:crystal(7),hewn=lambda:hewn(8),snow=lambda:snow(9))
RAMPS=dict(green=["0a0d0a 11180f 1a2417 28321c 383f22 4a4e29 5f5f30 766f38 8f8243 aa9852 c4b066 dcca84 efe3ab","0a0d0a 121710 1c2316 2a301d 3a3e26 4e4f30 64613b 7b7448 958a58 afa26c c7bb85 ddd3a2 f0e9c6","0a0c0a 14160f 211f14 322b18 45381c 5b4822 735b2a 8c7033 a6873f bd9f50 d2b868 e4cf86 f4e6b0","0a0f0a 0f1b0e 162a12 1f3b16 2a4e1a 386320 487a27 5c9130 74a83c 8ebd4c a9d060 c4e07e deefa4"])
if __name__=="__main__":
    out=[];R=[hexs(s) for s in RAMPS["green"]]
    for n in sys.argv[1:] or ALL:
        t=ALL[n]();v=t["v"]/256.;im=np.zeros((N,N,3),"u1");i=tone(v,13,.55)
        for k in range(4):m=t["k"]==k;im[m]=R[k][i[m]]
        Image.fromarray(im[:240,:320]).resize((960,720),0).save("out/t_%s.png"%n);out.append(Image.fromarray(im[:240,:320]).resize((640,480),0));print(n,v.mean())
    S=Image.new("RGB",(640*3,480*-(-len(out)//3)))
    for i,o in enumerate(out):S.paste(o,(i%3*640,i//3*480))
    S.save("out/tex.png")

"""Figures and lettering of the game's own screens, cut out of the captured pictures."""
from scr import *
from scipy.ndimage import label,binary_fill_holes,binary_dilation,binary_erosion
import os
from PIL import Image
def H_(s):return tuple(int(s[i:i+2],16) for i in(0,2,4))
def isin(p,cs):return np.any([(p==H_(c)).all(2) for c in cs],0)
def out(p,m):
    ys,xs=np.nonzero(m);a=np.dstack([p,m.astype("u1")*255])[ys.min():ys.max()+1,xs.min():xs.max()+1].copy();a[a[...,3]==0]=0;return a,(xs.min(),ys.min())
def biggest(m,n=1,least=0):
    l,k=label(m,np.ones((3,3)));s=np.bincount(l.ravel());s[0]=0;o=np.argsort(s)[::-1][:n];return np.isin(l,[q for q in o if s[q]>least])
def title():
    p=pic(load("start")[160],False);R={}
    def part(n,y0,y1,x0,x1,cs):
        m=np.zeros(p.shape[:2],bool);m[y0:y1,x0:x1]=isin(p[y0:y1,x0:x1],cs);R[n]=out(p,m)
    part(1,3,62,20,234,("FFFFFF","FFFFAA","FFFF55","FFFF00","FFAA00","FFAA55","AA5500","000000","AAAAAA"))
    part(2,78,98,76,172,("FFFFFF",));part(3,126,152,100,160,("FFFFFF",));part(4,150,176,60,184,("FFFF00","FF0000"));part(5,176,192,50,200,("FFFFFF",))
    return R,p
def pair():
    p=pic(load("start")[38]);P=p[40:152,40:210];m=~isin(P,("FFFFFF","AAFFFF","00AAFF","00AA00","00FF00","005500"));m[:46]=0;m[92:]=0;m[:,:40]=0;m[:,121:]=0
    return P,m
def help_():
    p=pic(load("start")[75]);P=p[40:152,40:210];return P
def kiss():
    p=pic(load("end")[7]);return p[40:152,40:210]
from PIL import ImageDraw
def poly(P,*pts):
    im=Image.new("1",(P.shape[1],P.shape[0]));ImageDraw.Draw(im).polygon([(x/8.,y/8.) for x,y in pts],fill=1);return np.array(im)
def near(m,P,cs,area):return m|(area&isin(P,cs))
BRIGHT=("FFFFFF","AAAAAA")
def grow(m,P,cs):
    "takes in small spots of the ground's colours that are enclosed"
    h=binary_fill_holes(m)&~m;l,k=label(h);s=np.bincount(l.ravel());s[0]=0;return m|(np.isin(l,np.flatnonzero((s>0)&(s<26)))&h)
def pair():
    p=pic(load("start")[38]);P=p[40:152,40:210];box=poly(P,(440,430),(960,400),(960,740),(955,800),(440,800),(430,560))
    m=box&~isin(P,("FFFFFF","AAFFFF","00AAFF","00AA00","00FF00","005500","AAAAAA"));m=biggest(m,3,20)
    m=near(m,P,BRIGHT,poly(P,(620,600),(660,580),(716,585),(722,640),(700,645),(716,690),(650,712),(615,690),(625,640)))
    m=near(m,P,("FFFFFF","00AAFF","0055FF","AAAAAA"),poly(P,(745,670),(840,620),(885,625),(912,680),(880,700),(860,725),(770,725))|poly(P,(785,475),(840,465),(850,520),(820,525)))
    m=near(m,P,("AAAAAA",),poly(P,(460,450),(640,450),(640,620),(460,620))|poly(P,(720,450),(890,450),(890,620),(720,620)));m=grow(m,P,None)&~isin(P,('00AA00','00FF00','005500'));return out(P,biggest(m))[0]
def scene2():
    p=pic(load("start")[75]);P=p[40:152,40:210]
    fr=np.zeros(P.shape[:2],bool);fr[9:103,17:159]=1
    fig=("000000","AA0000","FF0000","FFAA00","FFFF00","AA5500","5500AA","0055FF","0000AA")
    a=poly(P,(210,390),(500,390),(500,700),(210,700));m=biggest(a&isin(P,fig[:6]),6,3);m=near(m,P,BRIGHT,poly(P,(210,520),(300,520),(300,600),(210,600))|poly(P,(400,520),(490,520),(490,600),(400,600)));mickey=grow(m,P,None)
    b=poly(P,(440,60),(900,60),(900,190),(880,250),(780,250),(700,262),(560,300),(440,310));m=b&isin(P,("000000","FFFF00","FFAA00","0055FF"));words=biggest(m&fr,8,8)
    c=poly(P,(610,440),(605,380),(680,330),(760,280),(840,255),(880,260),(880,220),(960,110),(1130,110),(1290,400),(1290,560),(1080,760),(900,770),(670,720),(690,700),(510,690),(510,580),(640,600),(640,540),(700,440))
    c&=fr&~poly(P,(480,570),(560,650),(690,692),(690,800),(480,800))|poly(P,(520,580),(690,596),(696,690),(640,690),(520,640));m=biggest(c&isin(P,fig),4,10);e=poly(P,(880,190),(1060,190),(1070,380),(880,330))|poly(P,(960,390),(1080,390),(1080,500),(960,500))|poly(P,(700,440),(810,440),(810,560),(700,560))|poly(P,(520,580),(700,580),(700,690),(520,690))|poly(P,(730,340),(840,340),(810,470),(720,470))
    m=near(m,P,BRIGHT,e&binary_dilation(m,iterations=3));sk=poly(P,(775,345),(822,350),(805,470),(735,470),(735,395));m=near(m,P,("00AAFF","FFFFFF"),sk);witch=grow(m&~isin(P,("AAFFFF","00AA00","005500","00FF00")),P,None)&~isin(P,("AAFFFF","00AA00","005500","00FF00"))
    w=witch&~isin(P,("00AAFF",))|(witch&sk);witch=biggest(w,1)
    return out(P,mickey)[0],out(P,words)[0],out(P,witch)[0]
def kiss():
    p=pic(load("end")[7]);P=p[40:152,40:210];f=("000000","FFAA00","AA0000","FFFF00","FF0000","AA5500")
    h=poly(P,(840,265),(940,265),(940,350),(890,362),(840,330));heart=h&isin(P,("000000","FF0000"));box=poly(P,(660,340),(940,364),(945,300),(1100,300),(1110,780),(700,780),(660,640))
    m=biggest(box&isin(P,f),5,4);m=near(m,P,("FFFFFF","AAAAAA","0055FF","00AAFF","0000AA"),poly(P,(785,535),(885,540),(885,605),(790,600))|poly(P,(890,575),(975,575),(975,660),(890,650))|poly(P,(960,535),(1000,540),(1050,575),(1050,640),(1020,680),(960,672),(970,600))|poly(P,(940,405),(1000,405),(1000,455),(940,455)))
    return out(P,grow(m,P,None))[0],out(P,heart)[0]
if __name__=="__main__":
    F=[pair(),*scene2(),*kiss()];C=np.zeros((90,470,3),"u1");C[:]=(200,60,200);x=4
    for a in F:v=C[4:4+a.shape[0],x:x+a.shape[1]];q=a[...,3]>0;v[q]=a[q][:,:3];print(a.shape);x+=a.shape[1]+6
    Image.fromarray(C).resize((1880,360),0).save("v/cuts.png")

from gfx import *
from anim import anims
TP=[L(0x30e+4*i) for i in range(28)]
def s(a):return R[a+2:a+W(a)].rstrip(b"\0").decode("latin1")
RAT=[(15,"jersey_tens"),(14,"jersey_units"),(13,"weight"),(12,"agility"),(11,"speed"),(10,"off_awareness"),(9,"def_awareness"),(8,"shot_power"),(7,"checking"),(6,"handed"),(5,"stick_handling"),(4,"shot_accuracy"),(3,"endurance"),(2,"unnamed_bit2"),(1,"pass_accuracy"),(0,"aggressiveness")]
GN={8:"puck_control",6:"glove_hand",3:"stick_right",2:"stick_left",1:"glove_right",0:"glove_left"}
def ovr(st,g):
    m=0x130f if g else 0x1fba;w=0xfab2c if g else 0xfab1c;t=0
    for b in range(16):
        if m>>b&1 and b not in(13,6):
            v=st[b];k=R[w+b];t+=v if k==2 else v*k//2
    return min(t,99)
def team(k):
    t=TP[k];n=t+W(t+4);nm=[]
    for _ in range(4):nm.append(s(n));n+=W(n)
    g=W(t+W(t+10));ng=0
    while g:ng+=1;g=(g<<4)&0xffff
    p=t+W(t);P=[]
    while W(p)>2:
        e=p+W(p);b=R[e:e+8];st={15-2*i-j:(b[i]>>4 if j==0 else b[i]&15) for i in range(8) for j in(0,1)}
        P.append(dict(name=s(p),num=st[15]*10+st[14],st=st,goalie=len(P)<ng,ovr=ovr(st,len(P)<ng)));p=e+8
    ln=t+W(t+6);lines=[list(R[ln+8*i:ln+8*i+8]) for i in range(8)]
    pp=t+W(t+2);return dict(city=nm[0],abbr=nm[1],nick=nm[2],arena=nm[3],players=P,lines=lines,home=pal(pp,16),away=pal(pp+32,16),ptr=t,logo=L(0xf86f2+4*k),ice=L(0xfea74+4*k))
TM=[team(k) for k in range(28)]
def slug(x):
    import re;return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
def tslug(k):
    t=TM[k];return slug((t["city"]+" "+t["nick"]).strip())
def upal(k,away=False):
    P=rgb([(0,0,0)]*32+[tuple(c) for c in TM[k]["away" if away else "home"]]*2);return P
def logo(k):
    a=TM[k]["logo"];d,_=unpack(a+8);p=0xff462+32*k
    P=rgb(pal(p,16)*4);return tmap(a+L(a+4),tiles4(d),P)
def ice(k,cont=0x5605a):
    T,P,b=container(cont);T=T.copy();d,_=unpack(TM[k]["ice"]+8);n=len(d)//32;T[len(T)-24:len(T)-24+n]=tiles4(d);P=P.copy();P[32:48]=upal(k)[32:48];P[48:64]=upal(10 if k!=10 else 11,True)[32:48];return tmap(b,T,P)
def photo_tiles(a):
    n=W(a+8);b=np.frombuffer(R[a+10:a+10+n*24],np.uint8).reshape(n*8,3).astype(int);v=b[:,0]<<16|b[:,1]<<8|b[:,2]
    return (np.stack([(v>>(21-3*x))&7 for x in range(8)],-1)+5).astype(np.uint8).reshape(n,8,8)
def photo(a):
    D=0xc63f8;p=a+L(a) if L(a) else D+L(D);m=a+L(a+4) if L(a+4) else D+L(D+4);return tmap(m,photo_tiles(a),rgb(pal(p,64)))
def photos():
    r=[]
    for k in range(28):
        q=L(0xf92f4+4*k)
        while L(q):r.append((k,W(q+4),L(q)));q+=6
    return r
SK=0x5de7a;ST=tiles4(R[0x5de84:0x5de84+0x2041*32]);SF=frames(SK+L(SK+4))
if __name__=="__main__":
    print(len(TM),[len(t["players"]) for t in TM],sum(len(t["players"]) for t in TM))
    m=TM[11];print([(p["num"],p["name"],p["ovr"],p["goalie"]) for p in m["players"]]);print([[m["players"][x-1]["name"].split()[-1] if x else "-" for x in l[:7]] for l in m["lines"][:3]])
    o=montage([logo(k) for k in range(28)],14,scale=2);i=montage([ice(k).crop((140,325,250,405)) for k in range(28)],14)
    q=Image.new("RGB",(max(o.width,i.width),o.height+i.height+230));q.paste(o,(0,0));q.paste(i,(0,o.height))
    x=0
    for k in range(28):
        for a in(0,1):
            im=draw(SF[0],ST,upal(k,a),row=2);q.paste(im,(k%14*100+a*40+5,o.height+i.height+10+k//14*45),im)
    q.save("s.png")
    seen=set();print([ (TM[k]["abbr"],n) for k,n,a in photos() if n not in{p["num"] for p in TM[k]["players"]}])

import sys,csv,io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from otypes import *
    from obj import objs,en
import rooms as R,fmt
from names import *
from PIL import ImageDraw
OUT=sys.argv[1]+"/levels";os.makedirs(OUT,exist_ok=True)
LN=["1_Enchanted_Forest","2_Toyland","3_Dessert_Factory","4_Library","5_Clock_Tower","6_Castle","practice_1_Forest","practice_2_Toyland","practice_3_Dessert_Factory","7_Mizrabels_tower"]
CH=["small coin","big coin","slice of cake","whole cake","Mickey's hat (extra try)"]
T=anims();memo={}
def pic(t,f=0):
    if (t,f) in memo:return memo[t,f]
    r=None
    for p in sorted(T.get(t,{}),key=lambda p:-max(OB[k]["n"] for k in OB if k[0]==t and k[1]==p)):
        c=sorted(T[t][p]);r=frame(t,p,c[0],f) or frame(t,p,c[0],1-f)
        if r:break
    memo[t,f]=draw(r[0],r[1],r[2],None,True) if r else None;return memo[t,f]
def paste(im,t,x,y):
    g=pic(t)
    if g is None:
        d=ImageDraw.Draw(im);d.rectangle((x-7,y-14,x+7,y),outline=(255,0,255));d.text((x-6,y-13),"%02X"%t,fill=(255,0,255));return
    a,b=g;P=Image.fromarray(a);im.paste(P,(x+b[0],y+b[1]),P)
def nm(t):return N[t][1].replace("_"," ") if t in N else NOPIC.get(t,"?")
B7_=lambda a:a-0x8000+7*0x4000
al=[];ov=[]
def save_blocks(d,bp,bl,pre):
    n=len(bp);W=16;im=np.zeros(((n+W-1)//W*17+1,W*17+1,3),"u1")+40
    for i in range(n):im[i//W*17+1:i//W*17+17,i%W*17+1:i%W*17+17]=bp[i]
    Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save("%s/%s_blocks.png"%(d,pre))
    with open("%s/%s_blocks.csv"%(d,pre),"w",newline="") as f:
        c=csv.writer(f);c.writerow(["block","top_left","top_right","bottom_left","bottom_right"]);[c.writerow([i]+["0x%04X"%e for e in b]) for i,b in enumerate(bl)]
def save_map(path,m):
    with open(path,"w",newline="") as f:csv.writer(f).writerows([[int(v)&127 if v<128 else "%d*"%(v&127) for v in r] for r in m])
for L in range(10):
    d="%s/%s"%(OUT,LN[L]);os.makedirs(d,exist_ok=True);seen={}
    for A in range(fmt.NR[L]):
        im,m,bp=R.room(L,A);pre="room_%d"%(A+1);Image.fromarray(im).save("%s/%s.png"%(d,pre));save_map("%s/%s_map.csv"%(d,pre),m)
        h=bp.tobytes()
        if h not in seen:seen[h]=pre;save_blocks(d,bp,R.blocks(L),"blocks" if not len(seen)>1 else pre)
        g=Image.fromarray(im);O=[]
        for t,q,x,y in objs.get((L,A),[]):
            if not t:continue
            if t==0x16 or t==5 or t==0x81:note="contains: "+CH[q]
            else:note=""
            O.append(("object",t,x,y,note))
        for t,x,y,s in en.get((L,A),[]):O.append(("enemy or moving object",t,x,y,""))
        if L in(0,3,6):
            q=w(B7_(0xa952)+2*L);n,ty,ptr=ROM[B7_(q)+4*A],ROM[B7_(q)+4*A+1],w(B7_(q)+4*A+2)
            for i in range(n):
                e=B7_(ptr)+6*i;O.append(("appears again and again",ty,ROM[e+5],ROM[e+4],"while the camera is between x=%d and x=%d (x, y are screen positions)"%(w(e+2),w(e))))
        ex=[];t=w(B7_(0xa254)+2*L);q=w(B7_(t)+2*A)
        for i in range(ROM[B7_(q)]):
            e=ROM[B7_(q)+1+6*i:B7_(q)+7+6*i];ex.append((e[0],e[1],e[2]<<8|e[4],e[5],e[3]))
        for k,t,x,y,note in O:
            if k[0]!="a":paste(g,t,x,y)
            al.append([LN[L],A+1,k,"0x%02X"%t,nm(t),x,y,note])
        D=ImageDraw.Draw(g)
        for k,s,x,y,r in ex:
            y=min(max(y,14),178);D.rectangle((x-12,y-12,x+12,y+12),outline=(255,255,0));D.text((x-10,y-6),"EXIT",fill=(255,255,0))
            al.append([LN[L],A+1,"exit","0x%02X"%k,"special exit (own routine %d)"%(k&127) if k&128 else "up" if k==1 else "down",x,y,"start point %d, room code %d"%(s,r)])
        g.save("%s/%s_with_objects.png"%(d,pre));ov.append((LN[L],A+1,m.shape[1]*16,len(O)))
# boss rooms with their own pictures (Library, Clock Tower) and the castle rooms of the story
def special(name,pal,tl,blk,mp):
    v=bytearray(0x4000)
    for (bk,a),o in tl:t,_=fmt.rle(fmt.phys(bk,a),4);v[o:o+len(t)]=t
    t,_=fmt.rle(fmt.phys(*blk),2);bl=np.frombuffer(t[:len(t)//8*8],"<u2").reshape(-1,4)
    t,_=fmt.rle(fmt.phys(*mp),12);m=np.frombuffer(t,"u1").reshape(-1,12).T
    p=ROM[fmt.phys(*pal):][:16];bp=R.blkpix(v,bl,R.pal(p+p))
    im=np.zeros((192,m.shape[1]*16,3),"u1");bad=0
    for y in range(12):
        for x in range(m.shape[1]):
            k=m[y,x]&127
            if k<len(bp):im[y*16:y*16+16,x*16:x*16+16]=bp[k]
            else:bad+=1
    d=OUT+"/"+name.split("/")[0];os.makedirs(d,exist_ok=True);n=name.split("/")[1]
    Image.fromarray(im).save("%s/%s.png"%(d,n));save_map("%s/%s_map.csv"%(d,n),m);save_blocks(d,bp,bl,n);print(name,m.shape,len(bl),"bad",bad)
for L in(3,4):
    p=0x1f80+6*L;c=w(p);special(LN[L]+"/boss_room",(15,c),[((15,c+16),0x900)],(15,w(p+2)),(15,w(p+4)))
SC=["1_castle_gate","2_hall_with_doors_1_to_3","3_hall_with_doors_4_to_6","4_rainbow_bridge","5_tower_gate","6_practice_ending","7_castle_wall"]
for k in range(7):
    special("castle_story_rooms/"+SC[k],(13,0xb26c) if k==3 else (12,0xa440 if k==4 else 0xa450),[((12,0xa460),0x900)]+([((13,0xb27c),0x1280)] if k==3 else []),(13,0xb87e if k==3 else 0xa309),(13,w(0x1d67+2*k)))
with open(OUT+"/placements.csv","w",newline="") as f:
    c=csv.writer(f);c.writerow("level,room,kind,type,name,x,y,note".split(","));c.writerows(al)
print(len(al),len(ov),sum(o[3] for o in ov))

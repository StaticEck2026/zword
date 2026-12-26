# the rooms as pictures, maps, blocks and lists of what is in them
from exp_spr import *
from rooms import *
import lev as L_
OUT="pkg/levels";shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
LN=["1_Forest","2_Blue_caves_town_and_castle","3_Snow_and_dungeon","4_Dark_forest_fort_and_ruins","5_Temple_city_and_mine","6_Sea_and_ship","7_Desert_and_pyramid","8_Chariot_race","9_Dogmatix_bonus_stage"]
exec(open("wnames.py").read()) if os.path.exists("wnames.py") else None
T=anims();memo={}
def pic(t,k):
    if (t,k) in memo:return memo[t,k]
    r=None;P=T.get(t,{})
    here=lambda p:sum(i[0] for q in OB if q[0]==t and q[1]==p for i in OB[q]["img"].values() if i[4][1:3]==k)
    for p in sorted(P,key=lambda p:(-here(p),-sum(OB[q]["n"] for q in OB if q[0]==t and q[1]==p))):
        if (t,p)==(1,0xa0c5):continue
        c=[i[4] for q in OB if q[0]==t and q[1]==p for i in OB[q]["img"].values() if i[4][1:3]==k];cx=collections.Counter(c).most_common(1)[0][0] if c else ctx_of(t,p)
        fs=sorted(P[p]);r=frame(t,p,fs[len(fs)//2] if t in(0x41,0x6c,0x52) else fs[0],0,cx) or frame(t,p,fs[0],1,cx)
        if r and draw(*r[:3])[0].any():break
        r=None
    memo[t,k]=draw(*r[:3]) if r else None;return memo[t,k]
def nm(t):return NOPIC.get(t) or N[t][1].replace("_"," ")
al=[];tot=0
for W in range(9):
    d=OUT+"/"+LN[W];os.makedirs(d);seen={}
    for A in range(NR[W]):
        im,m,bad=L_.room(W,A);pre="room_%d"%(A+1);R=rnd_of(W,A)
        assert not bad,(W,A,bad)
        Image.fromarray(im).save("%s/%s.png"%(d,pre))
        with open("%s/%s_map.csv"%(d,pre),"w",newline="") as f:csv.writer(f).writerows([[("%d*"%(v&127) if v&128 else int(v)) for v in r] for r in m])
        if R not in seen:
            seen[R]=1;o,_=L_.blkpix(W,R);c,_=L_.tset(W,R);bp=L_.rgb(c+c)[o];bl=L_.blocks(W,R);g=np.zeros((8*17+1,16*17+1,3),"u1")+40
            for i in range(128):g[i//16*17+1:i//16*17+17,i%16*17+1:i%16*17+17]=bp[i]
            Image.fromarray(g).resize((g.shape[1]*2,g.shape[0]*2),0).save("%s/blocks_round_%d.png"%(d,R+1))
            with open("%s/blocks_round_%d.csv"%(d,R+1),"w",newline="") as f:c=csv.writer(f);c.writerow("block,top_left,top_right,bottom_left,bottom_right".split(","));[c.writerow([i]+["0x%04X"%e for e in b]) for i,b in enumerate(bl)]
        g=Image.fromarray(im);D=ImageDraw.Draw(g)
        for l,x,y,t,p,*r in (objs(W,A) if (W,A)!=(7,2) else []):   # that room has no list of its own; the pointer runs on into the next world
            q=pic(t,(W,A)) if t in N else None
            if q is None or t in NOPIC:D.rectangle((x-8,y-14,x+8,y),outline=(255,0,255));D.text((x-6,y-13),"%02X"%t,fill=(255,0,255))
            else:P=Image.fromarray(q[0]);g.paste(P,(x+q[1][0],y+q[1][1]),P)
            al.append([LN[W],R+1,A+1,{"m":"collectable","f":"pot or block","s":"figure"}[l],"0x%02X"%t,nm(t),x,y,"contents code %d"%p if l=="f" else ""])
        for k,s,x,y,fl in zones(W,A):
            y=min(max(y,14),148);D.rectangle((x-14,y-12,x+14,y+12),outline=(255,255,0),fill=(0,0,0));D.text((x-11,y-6),"EXIT",fill=(255,255,0))
            al.append([LN[W],R+1,A+1,"exit","0x%02X"%(k|fl<<7),"special exit %d"%k if fl else "up, to the next room" if k==1 else "down, to the room before" if k==2 else "exit %d"%k,x,y,"size class %d"%s])
        g.save("%s/%s_with_objects.png"%(d,pre));tot+=1
with open(OUT+"/placements.csv","w",newline="") as f:c=csv.writer(f);c.writerow("world,round,room,kind,type,name,x,y,note".split(","));c.writerows(al)
print("Z rooms",tot,"entries",len(al),collections.Counter(a[3] for a in al),collections.Counter(a[5] for a in al if a[3]=="exit"),"without picture",collections.Counter(a[4] for a in al if a[3]!="exit" and (int(a[4],16) in NOPIC or int(a[4],16) not in N)))

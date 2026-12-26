from spr import *
def ptiles(rec):
    """the player's tiles as they are copied while playing: bank, how many, from where"""
    bank=rec[0];n=(0x600-(rec[1]|rec[2]<<8))//2;src=rec[3]|rec[4]<<8;p=bank*0x4000+(src&0x3fff);return untile(ROM[p:p+n//32*32]),p,n
def state(who,st):
    p=(0x2e6b7 if who else 0x2e59f)+8*st;return w(p),ROM[p+2],ROM[p+3],ROM[p+4],ROM[p+5],w(p+6)
def pframe(mp,tp,f,c,maxn=[0]):
    r=B7(w(B7(tp)+4*f+2*c));rec=ROM[r:r+5];tl,p,n=ptiles(rec);T=np.zeros((256,8,8),"u1");m=w(B7(mp)+4*f+2*c)
    parts=smap(m)[1];T[:len(tl)]=tl[:256];return T,parts,(p,n,m)
PALS=[None,None]
def pal(who):
    if PALS[who] is None:PALS[who]=rgbpal(max((e for k,e in PL.items() if k[7]==who and e[3][0]==3),key=lambda e:e[0])[1])
    return PALS[who]
if __name__=="__main__":
    C=Image.new("RGB",(1900,2400),(110,110,130));D=ImageDraw.Draw(C);y=0
    for who in(0,1):
        x=0;h=0
        for st in range(1,36):
            mp,last,start,spd,cnt,tp=state(who,st)
            if not(0x8000<=tp<0xc000 and 0x8000<=mp<0xc000):print(who,st,hex(mp),hex(tp));continue
            ims=[]
            for c in(0,1):
                for f in range(min(last,5)+1):
                    try:T,pa,_=pframe(mp,tp,f,c);ims.append(draw(T,pa,pal(who))[0])
                    except Exception as e:print(who,st,f,c,repr(e)[:60])
            if not ims:continue
            ww=sum(i.shape[1]+3 for i in ims)+8
            if x+ww>1900:x=0;y+=h+16;h=0
            D.text((x,y),"%s%d l%d s%d %d"%("AO"[who],st,last,spd,cnt),fill=(255,255,0));xx=x
            for i in ims:C.paste(Image.fromarray(i),(xx,y+12),Image.fromarray(i[...,3]));xx+=i.shape[1]+3
            x+=max(ww,80);h=max(h,max(i.shape[0] for i in ims))
        y+=h+20
    C.crop((0,0,1900,y)).save("plr.png");print(y)

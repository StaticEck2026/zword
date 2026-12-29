"""python shirts.py -> app/numbers.png (red: outer stroke, green: inner one; thirty-two numbers: two lines), app/crests.png"""
from PIL import Image,ImageDraw,ImageFont
D={"0":[[(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0),(0,1)]],"1":[[(1,1.2),(2,.1),(2,6)],[(.8,6),(3.2,6)]],"2":[[(0,1.4),(0,1),(1,0),(3,0),(4,1),(4,2.2),(0,5),(0,6),(4,6),(4,5.4)]],"3":[[(0,1),(1,0),(3,0),(4,1),(4,2),(3,3),(1.5,3)],[(3,3),(4,4),(4,5),(3,6),(1,6),(0,5)]],"4":[[(4,4.2),(0,4.2),(0,3.6),(3,0),(3,6)]],"5":[[(4,0),(0,0),(0,2.6),(3,2.6),(4,3.6),(4,5),(3,6),(1,6),(0,5)]],"6":[[(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,3.7),(3,2.8),(0,2.8)]],"7":[[(0,.9),(0,0),(4,0),(4,1),(1.8,6)]],"8":[[(1,3),(0,2),(0,1),(1,0),(3,0),(4,1),(4,2),(3,3),(1,3),(0,4),(0,5),(1,6),(3,6),(4,5),(4,4),(3,3)]],"9":[[(4,3),(1,3),(0,2),(0,1),(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5)]]}
N=[17,9,24,31,4,88,12,77,5,16,27,44,66,71,3,20, 6,26,14,19,91,22,55,10,18,13,28,37,21,29,47,33];w,h=256,192;S=Image.new("RGB",(w*4,h*8))
for n,num in enumerate(N):
    t=str(num);im=[]
    for r in(52,33):
        L=Image.new("L",(w*4,h*4),0);d=ImageDraw.Draw(L);s=82;gw=4*s;gap=165;tw=len(t)*gw+(len(t)-1)*gap;x0=(w*4-tw)/2;y0=(h*4-6*s)/2
        for i,c in enumerate(t):
            for q in D[c]:
                P=[(x0+i*(gw+gap)+x*s,y0+y*s) for x,y in q];d.line(P,255,r*2,joint="curve")
                for x,y in P:k=r;e=k*.42;d.polygon([(x-k,y-e),(x-e,y-k),(x+e,y-k),(x+k,y-e),(x+k,y+e),(x+e,y+k),(x-e,y+k),(x-k,y+e)],255)
        im.append(L.resize((w,h),1))
    S.paste(Image.merge("RGB",(im[0],im[1],Image.new("L",(w,h)))),(n%4*w,n//4*h))
S.save("app/numbers.png",optimize=True)
A=Image.open("tex/crest.png").convert("RGB").resize((512,512),1);k=4;n=512*k;c=n/2;B=Image.new("RGB",(n,n),(0xc2,0x1f,0x30));d=ImageDraw.Draw(B)
for r,q in((.47,(0xf2,0xf5,0xfa)),(.435,(0x15,0x1a,0x2a)),(.40,(0xf2,0xf5,0xfa))):d.ellipse((c-r*n,c-r*n,c+r*n,c+r*n),fill=q)
# a bolt over a puck
d.ellipse((c-.29*n,c+.05*n,c+.29*n,c+.27*n),fill=(0x15,0x1a,0x2a));d.rectangle((c-.29*n,c+.06*n,c+.29*n,c+.16*n),fill=(0x15,0x1a,0x2a));d.ellipse((c-.29*n,c-.05*n,c+.29*n,c+.17*n),fill=(0x3a,0x42,0x5c))
d.polygon([(c+x*n,c+y*n) for x,y in((.10,-.36),(-.17,.02),(-.02,.02),(-.10,.30),(.18,-.08),(.02,-.08))],fill=(0xc2,0x1f,0x30),outline=(0xf2,0xf5,0xfa),width=int(.012*n))
C=Image.new("RGBA",(1024,512));k=Image.new("L",(2048,2048),0);ImageDraw.Draw(k).ellipse((2048*.03,)*2+(2048*.97,)*2,fill=255);k=k.resize((512,512),1);A.putalpha(k);B=B.resize((512,512),1);B.putalpha(k);C.paste(A,(0,0));C.paste(B,(512,0));C.save("app/crests.png",optimize=True)
# the letters of the names: A to Z, - ' . in 8 x 4 fields, narrow
q=open("letters.py").read();T={};exec(q[q.index("D={"):q.index("def alphabet")],{},T);T=T["D"];a,b=44,64;k=4;S=Image.new("L",(a*8*k,b*4*k),0);d=ImageDraw.Draw(S)
for n,c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ-'."):
    P=T[c];wd=max(p[0] for l in P for p in l);x0=(n%8*a+a/2)*k-wd*7.0*k/2;y0=(n//8*b+b/2)*k-3*8.0*k;r=3.6*k;e=r*.42
    for l in P:
        l=[(x0+x*7.0*k,y0+y*8.0*k) for x,y in l];d.line(l,255,int(r*2),joint="curve")
        for x,y in l:d.polygon([(x-r,y-e),(x-e,y-r),(x+e,y-r),(x+r,y-e),(x+r,y+e),(x+e,y+r),(x-e,y+r),(x-r,y+e)],255)
S.resize((a*8,b*4),1).save("app/abc.png",optimize=True)

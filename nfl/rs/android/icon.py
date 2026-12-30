# draws the app's icon: a football of coarse dots on the turf
import os,math
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
N=54;U=2;G=[[None]*N for _ in range(N)]
for y in range(N):
    for x in range(N):
        G[y][x]="#1f6b2b" if (x+4)//12%2 else "#1a5d25"
        if (x+4)%12==0:G[y][x]="#e8efe0"
        if (x+4)%12 and y%4==1 and (y<9 or y>=45):G[y][x]="#a9c4a6" if (x+4)%3==0 else G[y][x]
A=-math.radians(32);c,s=math.cos(A),math.sin(A)
def ball(x,y,grow=0):
    a=(x-26.5)*c+(y-26.5)*s;b=-(x-26.5)*s+(y-26.5)*c;L=17+grow;H=9.6+grow
    t=1-(abs(a)/L)**1.75
    return (a,b,H*t) if t>0 and abs(b)<=H*t else None
for y in range(N):
    for x in range(N):
        if ball(x-1.5,y-2.5,1):G[y][x]="#123f1a"
for y in range(N):
    for x in range(N):
        if ball(x,y,1.2):G[y][x]="#2a1208"
        q=ball(x,y)
        if not q:continue
        a,b,h=q;v=b/max(h,1);col="#9a4a1c"
        if v<-.45:col="#c06a30"
        if v<-.72 and (x+y)%2:col="#dc8c4c"
        if v>.35:col="#7a3512"
        if v>.68:col="#5c260c"
        if 10.2<abs(a)<12.2:col="#f4efe0" if v<.4 else "#c9c2ac"
        if abs(b+1.6)<.62 and abs(a)<6.2:col="#fffdf2"
        if abs(b+1.6)<2.3 and min(abs(a-k) for k in(-5.1,-1.7,1.7,5.1))<.6:col="#fffdf2"
        G[y][x]=col
runs=[]
for y in range(N):
    x=0
    while x<N:
        e=x
        while e<N and G[y][e]==G[y][x]:e+=1
        runs.append((G[y][x],x,y,e));x=e
P={}
for col,x,y,e in runs:P.setdefault(col,[]).append("M%d,%dh%dv%dh-%dz"%(x*U,y*U,(e-x)*U,U,(e-x)*U))
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
for col,p in P.items():v+='<path android:fillColor="%s" android:pathData="%s"/>\n'%(col,"".join(p))
for d in("drawable","mipmap-anydpi-v26","values"):os.makedirs("res/"+d,exist_ok=True)
open("res/drawable/ball.xml","w").write(v+"</vector>\n")
open("res/mipmap-anydpi-v26/icon.xml","w").write('<?xml version="1.0" encoding="utf-8"?><adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/turf"/><foreground android:drawable="@drawable/ball"/></adaptive-icon>\n')
open("res/values/values.xml","w").write('<?xml version="1.0" encoding="utf-8"?><resources><string name="name">NFL Challenge</string><color name="turf">#1f6b2b</color></resources>\n')
Z=16;im=Image.new("RGBA",(N*Z,N*Z));d=ImageDraw.Draw(im)
for col,x,y,e in runs:d.rectangle([x*Z,y*Z,e*Z-1,y*Z+Z-1],fill=col)
m=Image.new("L",im.size,0);ImageDraw.Draw(m).rounded_rectangle([7*Z,7*Z,47*Z,47*Z],7*Z,fill=255);im.putalpha(m);im=im.crop((7*Z,7*Z,47*Z,47*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)

"""The film of the twenty: every movement in all eight directions, and a picture with all of them"""
import sys,subprocess;sys.path.insert(0,"art")
from moves import *;from font_ui import words
W,H=320,180;ICE=np.array([(211,233,246),(222,240,250),(196,222,238)],"u1")
def ice():
    y,x=np.mgrid[:H,:W];o=np.broadcast_to(ICE[0],(H,W,3)).copy();o[((x+2*y)%97<14)]=ICE[1];g=np.random.default_rng(5)
    for _ in range(46):
        a,b,t=g.uniform(0,W),g.uniform(30,H),g.normal(0,.35)
        for i in range(int(g.uniform(8,30))):
            if 0<=int(a)<W and 24<=int(b)<H:o[int(b),int(a)]=ICE[2] if _%3 else (244,250,255)
            a+=cos(t);b+=sin(t);t+=.02
    return o
def word(o,s,x,y,c,big=True,k=1,mid=False,sh=None):
    m=np.kron(words(s,big),np.ones((k,k),bool));h,w=m.shape;x=int(x-w/2) if mid else x
    if sh is not None:o[y+k:y+k+h,x+k:x+k+w][m]=sh
    o[y:y+h,x:x+w][m]=c;return w
SHORT=["DIGS IN SIDE-ON, SNOW FLIES","CROSSES OVER INTO THE CORNER","DEFENDER GLIDES BACKWARDS","FULL CIRCLE WITH THE PUCK","PUCK SIDE TO SIDE, SHOULDERS FAKE","FLICKED OFF THE BACK OF THE BLADE","HITS THE PASS FIRST TIME OFF ONE KNEE","QUICK SNAP FROM BEHIND THE HIP","PUCK BACK BETWEEN THE SKATES","ONE-HANDED LUNGE FOR THE PUCK","DRIVES THROUGH WITH THE SHOULDER","NEARLY GOES DOWN, SAVES IT","ON HIS BACK, STICK GONE","SITS UP, STICK, ONE KNEE, ON HIS FEET","DROPS TO ONE KNEE, PUCK BOUNCES OFF","ONE SKATE, KNEE UP, FIST GOING","JUMPS WITH THE STICK OVER HIS HEAD","BOTH KNEES, SNOW BEHIND HIM","BREAKS IT ON THE ICE","BENT OVER, BREATH IN THE COLD"]
FACE_={1:-pi/2,2:pi/2,4:pi/2,15:pi/4,19:pi/4,14:pi/4}
CELL={"NW":(0,0),"N":(1,0),"NE":(2,0),"W":(0,1),"E":(2,1),"SW":(0,2),"S":(1,2),"SE":(2,2)}
PAL_=[palette(0x12,0x16),palette(0x16,0x00),palette(0x1a,0x28),palette(0x0f,0x28)]
def base(i,m):
    o=ice();o[:23]=(24,28,46);o[23]=(240,180,40);o[24]=(170,112,22);n="%d"%(i+1);o[3:20,4:28]=(206,38,54);word(o,n,16,5,(250,252,255),True,2 if 1 else 1,True,(120,16,30));word(o,m[0],34,4,(250,252,255));
    t=SHORT[i];word(o,t,34,14,(176,188,214),False);return o
def put(o,g,p,x,y):
    h,w=g.shape;y0,x0=max(0,-y),max(0,-x);a=g[y0:max(0,H-y),x0:max(0,W-x)];q=o[y+y0:y+y0+a.shape[0],x+x0:x+x0+a.shape[1]];k=a>0
    q[k]=p[a[k]]
def film():
    D={}
    out=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(W,H),"-r","30","-i","-","-vf","scale=1920:1080:flags=neighbor","-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart","v/moves.mp4"],stdin=subprocess.PIPE)
    n=0
    for i,m in enumerate(MOVES):
        F={a:[Doll(q,a).picture(96,80,48,58) for t,q in m[3]] for a in(0,pi/4,pi/2,-pi/2,-pi/4)}
        B=base(i,m);word(B,"%d"%(i+1),160,92,(150,190,214),True,4,True)
        T=[t for t,_ in m[3]];L=sum(T);seq=np.repeat(range(len(T)),T);loops=max(2,int(np.ceil(200/L)));pics=loops*L//2
        for k in range(pics):
            t=(2*k);j=seq[t%L];p=PAL_[0 if t<L*((loops+1)//2) else 1];o=B.copy()
            for d,a,mir in ORDER:
                c,r=CELL[d];g=F[a][j];g=g[:,::-1] if mir else g;put(o,g,p,[54,160,266][c]-48+(1 if mir else 0),[70,121,172][r]-58)
            for d,(c,r) in CELL.items():pass
            out.stdin.write(o.tobytes());n+=1
    out.stdin.close();out.wait();print("seconds",n/30)
def sheet():
    z=3;cw,ch=8*46+8,64+12;S=np.zeros((10*ch,2*cw,3),"u1");S[:]=ICE[0]
    for i,m in enumerate(MOVES):
        x,y=i%2*cw,i//2*ch;S[y:y+11,x:x+cw]=(24,28,46);word(S,"%d"%(i+1),x+4,y+2,(240,184,44));word(S,m[0],x+20,y+2,(250,252,255))
        F=m[3];n=len(F);idx=[round(k*(n-1)/7) for k in range(8)] if n>8 else list(range(n));
        for k,j in enumerate(idx[:8]):
            a=FACE_.get(i,0);g=Doll(F[j][1],a).picture(96,80,48,58)
            g=g[6:68,22:78];yy,xx=y+12,x+2+k*46;q=S[yy:yy+62,xx:xx+56];g=g[:q.shape[0],:q.shape[1]];h=g>0;q[h]=PAL_[0][g[h]]
    Image.fromarray(S).resize((S.shape[1]*z//1,S.shape[0]*z//1),0).save("v/sheet20.png");print(S.shape)
if __name__=="__main__":
    (film if sys.argv[1]=="film" else sheet)()

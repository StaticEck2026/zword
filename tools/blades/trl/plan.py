"what is seen when; 60 pictures a second; the bars of the tunes are 112, 80, 96 and 176 pictures long. plan.py [draft] [names...]"
import sys,os;sys.path.insert(0,"trl")
C=(240,135)
def T(a,b):return [x for t in(440,462,700) for x in("%d:2a=%x"%(t,a),"%d:2b=%x"%(t,b))]
FIGHT="0: 60:b 64: 84:rb 88: 110:db 114: 140:ub 146: 200:a 216: 230:ab 234: 262:b 266: "+" ".join("%d:a %d:"%(t,t+4) for t in range(284,470,8))+" 480:b 484: 500:b 504: 520:rb 524: 545:b 549: 566:ub 570: 600:rb 604: 625:b 629: 650:rb 654: 680:db 684: 710:b 714: 735:rb 739: 760:lb 764: 800:b 804: 830:rb 834: 860:b 864: 890:rb 894:"
F=dict(run="b21",env=dict(CPU="1",FIGHT=FIGHT))
MENU="0: 330:s 334: 460:d 464: 530:u 534: 600:s 604: 700:d 704: 740:d 744: 790:u 794: 850:s 854: "+" ".join("%d:%s %d:"%(960+28*i,"d",964+28*i) for i in range(5))+" 1110:s 1114:"
CUP="0: 330:s 334: 440:d 444: 500:s 504: 620:s 624: 800:s 804: 1000:s 1004:"
PEN=["2600:%x=%x"%(a,v) for a,v in [(0x30,17),(0x31,0),(0x7a,0),(0x74,0),(0x33,0),(0x6d,0),(0x70,0),(0xb1,0x90),(0xb0,1),(0xaf,0x90)]+[(a,0) for a in range(0x80,0x90)]]
END=["2600:%x=%x"%(a,v) for a,v in((0xc0,0),(0xc1,0),(0xc2,0),(0xc3,1))]
S=[]
def add(name,n,at,run,signs=(),z=1,to=C,**o):S.append((name,dict(dict(n=n,at=at,run=run,signs=list(signs),cam=o.pop("cam",[(0,z,to)])),**o)))
def s(t,a,b,y=226,x=240,z=2,ink="n",small=None,seed=None):return ((t,z,seed or len(t),ink,small),a,b,x,y)
# the tune with bars of 112
add("a1",392,2293,"b22",[s("THE NES CLASSIC",14,104,214,x=182),s("REDRAWN, STILL 8-BIT",178,268,214)],wipe=(112,168),fade_in=12,cam=[(0,1,C),(308,2,(110,135))])
TITLE="0: "+" ".join("%d:d %d:"%(300+90*i,304+90*i) for i in range(6))
add("a2",168,216,"t",keys=TITLE)
add("a3",168,440,"t",[s("NEW MENUS",20,150,226,small="ON THE COACH'S BOARD")],keys=MENU)
add("a4",112,690,"t",keys=MENU)
add("a5",168,945,"t",[s("PICK YOUR SHIRT",20,150,234,small="EIGHT TEAMS, EIGHT LOCKERS")],keys=MENU)
add("a6",112,556,"b22",[s("THROUGH THE GATES",24,104,244)],z=2,to=(240,66))
add("a7",153,664,"b22",fade_out=8)
# bars of 80
add("b1",80,2246,"b22",z=2,to=(240,130),flash=1)
add("b2",160,2400,"b21",[s("NEW SKATING",16,146,226,small="TURNS, STOPS, DEKES")],z=2,to="me")
add("b3",160,3098,"k7",[s("QUICK PASSES, HARD SHOTS",10,100,226)],z=1.5,to="puck")
add("b4",160,6975,"k5",[s("REAL HOCKEY GOALS",70,152,226)],z=2,to="k1",slow=1,flash=1)
add("b5",80,2510,"b25",[s("NEW GOALKEEPERS",8,76,226)],z=2,to="k0",poke=[],flash=1)
add("b6",80,3066,"b25",z=2,to="k1",flash=1)
add("b7",80,6900,"b22",z=2,to="k0",flash=1)
add("b8",80,3978,"b23",z=2,to="k1",flash=1)
add("b9",80,2500,"b41",[s("THE GLASS BREAKS",30,78,226,ink="r")],z=2,to="puck",flash=1)
add("b10",160,5574,"b42",z=2,to="m7",slow=1)
add("b11",160,2560,"b22",[s("LIVE LIGHT BOARDS",50,150,226)],poke=T(4,7),flash=1)
add("b12",80,2790,"b22",[s("TEAM BENCHES",6,76,176)],z=2,to=(290,70),poke=T(4,7))
for i,(r,a) in enumerate((("b22",5150),("b25",3075),("b32",12105),("b22",4335))):add("b13%s"%"abcd"[i],40,a,r,z=2.5,to=((250,50),(200,50),(240,50),(262,50))[i])
add("b14",80,3690,"b32",[s("CABLE CAMERA",6,76,240)],z=3,to=(184,62))
add("b16",80,2590,"b22",[s("BIG SCREEN MIRRORED IN THE ICE",6,76,240)],z=2,to=(350,190),poke=T(4,7))
add("b15",80,4130,"b22",[s("MIND THE ICE MACHINE",6,76,30)],poke=END,z=2,to=(110,190))
# the fight, bars of 96
add("c1",96,3722,**F,signs=[s("DROP THE GLOVES",16,90,30,z=3,ink="r")])
add("c2",96,3786,**F,z=2,to=(240,150),signs=[s("SEVEN PUNCHES",10,90,196)])
add("c3",96,3946,**F,z=2,to=(240,150),signs=[s("GRAB HIM",16,90,196)])
add("c4",192,4066,**F,z=2,to=(240,150),signs=[s("SHIRT OVER HIS HEAD",50,170,196,ink="r")])
add("c5",96,4262,**F,z=1.5,to=(240,140))
add("c6",192,4388,**F,z=2,to=(240,150),slow=1,signs=[s("KNOCKED OUT",76,184,232,ink="r")],fade_out=8)
# bars of 176
add("d1",176,3284,"b22",[s("PENALTY SHOTS",10,80,226)],poke=PEN,flash=1)
add("d2",88,1010,"t",[s("TOURNAMENT",8,82,232)],keys=CUP)
add("d3",88,2500,"b22",[s("EIGHT TEAMS",8,82,226)],poke=T(1,6),z=1.5,to="puck")
add("d4",88,3190,"b25",[s("ONE OR TWO PLAYERS",8,82,226)],poke=T(2,5),z=1.5,to="puck")
add("d5",176,2570,"b42",[s("OLD TV MODE",54,160,200)],tv=36,poke=T(3,0))
add("d6",440,216,"t",keys=TITLE,signs=[s("BLADES OF STEEL HD",88,999,146,small="FOR ANDROID TABLETS, TOUCH OR CONTROLLER")],fade_out=50)
LEN=sum(c["n"] for _,c in S)
if __name__=="__main__":
    from film import make
    from concurrent.futures import ProcessPoolExecutor as P
    import time;d="draft" in sys.argv;w=[a for a in sys.argv[1:] if a!="draft"];t=time.time();os.makedirs("trl/c",exist_ok=True)
    with P(3) as p:
        J=[(n,p.submit(make,c,n,"veryfast" if d else "medium",22 if d else 21)) for n,c in S if not w or n in w]
        for n,j in J:print(n,"held",j.result(),round(time.time()-t),"s",flush=True)

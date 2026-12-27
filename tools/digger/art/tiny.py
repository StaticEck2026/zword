"""Small things set dot by dot."""
import numpy as np
from small import big
def c(s):return [int(q)*85 for q in s]+[255]
def art(rows,pal):
    w=max(map(len,rows));a=np.zeros((len(rows),w,4),"u1")
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in pal:a[y,x]=c(pal[ch])
    return a
def lev(rows):
    w=max(map(len,rows));a=np.zeros((len(rows),w),"u1")
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in "01234":a[y,x]=(2,4,7,9,12)[int(ch)]
    return a
def both(half,mid=""):return [h+mid[i] + h[::-1] if mid else h+h[::-1] for i,h in enumerate(half)]
CAP=["...####...",".##LLMM##.",".#LWWLMMD#","#LLWLMMMMD#"]
S1=["...####....",".##LLMM##..","#LLWWMMMD#.","#LWLMMWMMD#","##MMMMMMD##",".########..","...#PPS#...","...#PPS#...","...#PPS#...","..#PPPSS#.."]
S2=["....####........","..##LLMM##......",".#LLWWMMMD#.....","#LLWLMMWMMD#....","#LMMMMMMMMD#.##.","##DDDDDDDD####M#",".####PP###.#LLMD",'....#PPS#..#LWMMD#'[:17],"....#PPS#..######","....#PPS#...#PS#.","....#PPS#...#PS#.","...#PPPSS#..#PS#."]
S3=["..####....","##LLMM##..","#LWMMMMD#.","##DDDDD##.",".##PPS###.","..#PS#LMD#","..#PS#####","..#PS##PS#","..#PPS#PS#"]
PALS=dict(a=dict(zip("#LMDWPS",("101","313","202","101","333","332","221"))),b=dict(zip("#LMDWPS",("001","133","022","012","333","332","222"))),c=dict(zip("#LMDWPS",("100","321","310","200","333","332","321"))))
SKULL=["...######....","..#WWWWWS#...",".#WWWWWWWS#..",".#WWWWWWWS#..",".#W##WW##S#..",".#W##WW##S#..",".#WWW##WWS#..","..#WWWWWS#...","..#W#W#W#....","..########..."]
RIBS=["....####..####..####..","..##WW#.#WW#..#WW#....",".#WW##.#WW#..#WW#.....","#WW#..#WW#..#WW#...##.","#W#..#WW#..#WW#...#WS#","#W#..#W#...#W#....#WS#","##W###W####W########S#","#WWWWWWWWWWWWWWWWWWSS#",".####################."]
BONE={"#":"000","W":"333","S":"222"}
# wings up, half, level, half down, down, half
BATS=[[
"#................#","##..............##","#M#............#M#","#MD#..#....#..#DM#","#MDD#.######.#DDM#",".#MDD##R##R##DDM#.",".#MDDDD####DDDDM#.","..#MD#DDDDDD#DM#..","...##.#DDDD#.##...",".......#..#......."],[
"..................","##..............##","#M##..#....#..##M#","#MDD#.######.#DDM#",".#MDD##R##R##DDM#.",".#MDDDD####DDDDM#.","..#D##DDDDDD##D#..","...#..#DDDD#..#...",".......#..#......."],[
"......#....#......","..###.######.###..",".#MMM##R##R##MMM#.","#MDDDDD####DDDDDM#","#D##DDDDDDDDDD##D#","#...##DDDDDD##...#","......#DDDD#......",".......#..#......."],[
"......#....#......","......######......","..#####R##R#####..",".#MMDDD####DDDMM#.","#MDDDDDDDDDDDDDDM#","#D#D#DDDDDDDD#D#D#","#.#.#.#DDDD#.#.#.#",".......#..#......."],[
"......#....#......","......######......",".....##R##R##.....","...##DD####DD##...","..#MDDDDDDDDDDM#..",".#MD#DDDDDDDD#DM#.",".#D#..#DDDD#..#D#.",".#.....#..#.....#."]]
BATS.append(BATS[2])
BATP={"#":"000","M":"212","D":"101","R":"310"}
BATS2=[["#..........#","M#..#..#..#M","#D#.####.#D#",".#DD#DD#DD#.","..##DDDD##..",".....##....."],["............","##..#..#..##","#D#.####.#D#",".#DD#DD#DD#.","..#.DDDD.#..",".....##....."],["....#..#....",".##.####.##.","#DDD#DD#DDD#","#.##DDDD##.#",".....##....."],["....#..#....","....####....",".###DDDD###.","#DD#DDDD#DD#","#.#..##..#.#"],["....#..#....","....####....","..##DDDD##..",".#D#DDDD#D#.",".#...##...#."]];BATS2.append(BATS2[2])
SPIDER=[[".#..####..#.","#.##DDDD##.#","#.#DMRRMD#.#",".##DMMMMD##.","#.#DDMMDD#.#","#.##DDDD##.#",".#..####..#."],["#...####...#",".###DDDD###.",".##DMRRMD##.","#.#DMMMMD#.#",".##DDMMDD##.","#.##DDDD##.#","#...####...#"]]
SPIP={"#":"000","D":"101","M":"211","R":"300"}
BEET=[["..####..",".#BLBB##","#BBBBB#H","########",".#.#.#.."],["..####..",".#BLBB##","#BBBBB#H","########","#.#.#..."]]
BEEP={"#":"000","B":"012","L":"133","H":"022"}
FERN=["........4.........","...33...43...33...","..3223..32..3223..",".32..22.32.22..23.","32....22322....223","2..33..222..33...2","..3223..2..3223...",".32..22.2.22..23..",".2.....222.....2..","........2.........","........1........."]
FERN2=["...4.......4...","..43..4....34..","..32..43..3.23.",".32...32..32..3",".2..3.32.32.3.2","2..32..222.32..","..32.3.22.3.22.","..2...222....2.","......121......"]
TUFT=["....4.....4...",".4..3..4..3...",".3..32.3.32..4","..3.32.3.32.3.","..32.23232.32.","...2.2222.32..","...12121212..."]
TUFT2=["..4....4......","..3..4.3...4..",".32..3.32.32..",".3.3.32323.2.4","..32.2323.2.3.","..12121212.2.."]
NEW=set("up_shroom_%s%d"%(q,i) for q in "abc" for i in range(3))|{"up_skull0","up_ribs0"}|{"bat_%s%d"%(q,i) for q in "ab" for i in range(6)}|{"spider0","spider1"}|{"beetle%d"%i for i in range(4)}|{"up_%s%d"%(q,i) for q in("fern","tuft") for i in range(3)}
def add(A):
    "puts these in place of the drawn ones: name -> (picture, x, y, group)"
    o=dict(A)
    def put(n,a,hang=False):
        old,ox,oy,t=A[n];a=big(a);h,w=a.shape[:2];x=ox+(old.shape[1]-w)//2;y=oy if hang else oy+old.shape[0]-h;o[n]=(a,x-(x&1),y+(y&1),t)
    for q in "abc":
        for i,s in enumerate((S1,S2,S3)):put("up_shroom_%s%d"%(q,i),art(s,PALS[q]))
    put("up_skull0",art(SKULL,BONE));put("up_ribs0",art(RIBS,BONE))
    for i in range(6):put("bat_a%d"%i,art(BATS[i],BATP),1);put("bat_b%d"%i,art(BATS2[i],BATP),1)
    for i in range(2):put("spider%d"%i,art(SPIDER[i],SPIP),1)
    for i in range(4):put("beetle%d"%i,art(BEET[i&1],BEEP))
    for i in range(3):put("up_fern%d"%i,lev((FERN,FERN2,FERN)[i]) if i<2 else lev(FERN)[:, ::-1]);put("up_tuft%d"%i,lev((TUFT,TUFT2,TUFT)[i]) if i<2 else lev(TUFT)[:, ::-1])
    return o
# the sign on the gate: a pick over a spade
SIGN=["..000.........000...",".04400......00440...","0440.000..00440.....",".00....0044400......","........044400......",".......0440.440.....","......0440...0440...",".....0440.....0440..","....0440.......0440.","...0440.........0440","..0440...........00.","...00..............."]
def sign(a):
    "the door as it is, but its middle flat with the sign carved in"
    h,w=a.shape;b=a[::2,::2].copy();H,W=b.shape
    b[7:H-7,8:W-8]=7
    s=[r.ljust(20,".") for r in SIGN];y0=(H-len(s))//2;x0=(W-20)//2
    for y,r in enumerate(s):
        for x,ch in enumerate(r):
            if ch in "04":b[y0+y,x0+x]=2 if ch=="0" else 12
    return big(b)

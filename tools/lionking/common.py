"""Shared: which palette, group and bank each sprite file uses, and how an animation plays out."""
from anims import *
from mp import load
from PIL import Image
import numpy as np,collections,re
LEV=["The Pridelands","Can't Wait to be King","The Elephant Graveyard","The Stampede","Simba's Exile","Hakuna Matata","Simba's Destiny","Be Prepared","Simba's Return","Pride Rock"]
PN=[f"Level {i+1}, {n}" for i,n in enumerate(LEV)]+["Bonus stages","Title screens","Credits"]
PAL=[load(f"raw/LEVEL{i}.MAP")[0] for i in range(1,11)]+[load(f"raw/{n}.MAP")[0] for n in("BONUS","TITLES","CREDITS")]
SRC=byb={a:N for a,b,N in LS}
_K={0:[0x5744c],1:[0x5744c,0x5c12c],2:[0x5744c,0x5ce44,0x604bc],3:[0x5744c,0x5d6f0],4:[0x5744c,0x5e344,0x624b8,0x62744],5:[0x5744c,0x5e344,0x5e3d0],6:[0x58a48,0x5f0f8],7:[0x58a48,0x5e344,0x5f0f8,0x604bc,0x5744c],8:[0x58a48,0x604bc],9:[0x58a48,0x604bc,0x6113c],10:[0x58a48,0x62088]}
LOADED={k:{n for a in v+[0x5b01c,0x5a1fc] for n in byb[a]}|{"BARS","GENERAL"} for k,v in _K.items()} # sprite files in memory during each level
def st(n,*p): return n.startswith(p)
def palno(n):
    if st(n,"SYL4","WB1") or n=="ROCKS": return 3
    if st(n,"SY","SA"): return 0
    if st(n,"PUMB","PMEAT","TM"): return 10
    if st(n,"MONKY","OSTR","GIRAF","RHIN","ARROW") or n in("LOGLVL2","BRANCH","LVL2BIRD"): return 1
    if st(n,"BONE","BONTSK","SKIN","VULTR","WALL") or n=="RWDLVL3": return 2
    if st(n,"BOLD_") or n in("RWDLVL4","RWDLVL5"): return 4
    if n in byb[0x5e3d0]: return 5
    if st(n,"BAT"): return 7
    if n in byb[0x5f0f8]: return 6
    if n in byb[0x604bc] or n in("HYEN2AT3",): return 8 if st(n,"HYEN2","DRIP","STALAC","RAFTS","PLUG") else 7
    if n in byb[0x6113c]: return 9
    if n in byb[0x62d18] or n in("INTRO","RAFIKI"): return 11
    if n in("CONTINUE","GAMEOVER","COLLECT","NUMBERS","PAWS_GEN"): return 0
    return 0
def group(n):
    if st(n,"SYL4","WB1") or n=="ROCKS": return "Level 4, the stampede"
    if n in byb[0x5744c] and st(n,"SY") or n in("SYMORPH","SYDSTYBG","SYDSTNY"): return "Young Simba"
    if st(n,"SA"): return "Adult Simba"
    if st(n,"SC") : return "Scar"
    if st(n,"HYEN"): return "Hyenas"
    if st(n,"PUMB","PMEAT","TM","BUGS"): return "Timon and Pumbaa"
    if n in byb[0x5c12c] or st(n,"HIP","LEV2HIPO","FLAMINGO","OSTR","RHIN","TURT"): return "Level 2 animals"
    if n in byb[0x5ce44]: return "Level 3, graveyard"
    if n in byb[0x5e3d0] or st(n,"RAFIKI"): return "Jungle and Rafiki"
    if n in byb[0x5f0f8]: return "Cheetah, bats and marmosets"
    if n in byb[0x604bc] or n in byb[0x6113c]: return "Fire, water and lava"
    if n in byb[0x62d18] or n in byb[0x5bcfc] or n in("LEVELS","BARS","GENERAL","COMPLETE","CONFUSE","DESTINY","CIRCLE","UP1"): return "Titles and signs"
    return "Creatures and items"
GROUPS=["Young Simba","Adult Simba","Timon and Pumbaa","Hyenas","Scar","Creatures and items","Level 2 animals","Level 3, graveyard","Level 4, the stampede","Jungle and Rafiki","Cheetah, bats and marmosets","Fire, water and lava","Titles and signs"]
FULL={}
for l in """SPLASH Splash|SYCHUTE Falling with a leaf parachute|SYDIE Dying|SYEDGEUP Climbing up a ledge|SYFALL Falling|SYFLIPBW Flip backwards|SYFLIPFW Flip forwards|SYHANG Hanging from a ledge|SYIDLE1 Standing 1|SYIDLE2 Standing 2|SYIDLE3 Standing 3|SYJP1RP Jump 1|SYJP2RP Jump 2|SYJPDN Jump down|SYLOOKUP Looking up|SYOHIGH Looking over an edge|SYPRP Preparing|SYREPEL2 Bouncing off|SYROAR Roaring|SYROLL Rolling|SYRUN Running|SYSPLAT Splat|SYSTUN Stunned|SYSWING Swinging|SYTURN Turning|SYCOWER Cowering|SYMORPH Growing up|SYDSTYBG Destiny scene|SYL4FLIP Flip|SYL4JUMP Jump|SYL4JMP2 Jump 2|SYL4RUN Running at the screen|SYL4RUN2 Running at the screen 2|WB1STOP Wildebeest stopping|WB1JUMP Wildebeest jumping|WB1RUN Wildebeest running|ROCKS Rocks|SACROUCH Crouching|SADIE Dying|SAEDGEUP Climbing up a ledge|SAENTER Entering a cave|SAFLIPUP Flip up|SAFPBWRP Flip backwards|SAFPFWRP Flip forwards|SAHANG Hanging from a ledge|SAIDLE Standing|SAJP2RP Jump 2|SAJUMP1 Jump 1|SALOOKUP Looking up|SAMAULRP Mauling|SAMORPH Growing up|SAOUCH Hurt|SAREPEL Bouncing off|SAROAR Roaring|SARUN Running|SASLSHHI High slash|SASLSHJP Jumping slash|SASLSHLO Low slash|SASLSHMD Middle slash|SASPLAT Splat|SASTOP Stopping|SASTUN Stunned|SASWAT Swatting|SASWING Swinging|SATURN Turning|BOMBEXP Beetle exploding|BOMBTURN Beetle turning|BOMBWLK Beetle walking|DUST Dust|LEAF2 Leaf|LIZRDATK Lizard attacking|LIZRDTRN Lizard turning|LIZRDWLK Lizard walking|PORCUTRN Porcupine turning|PORCUWLK Porcupine walking|SPARKLE2 Sparkle|RWDLVL1 Level 1 pick-ups|HYENADIE Hyena dying|HYENAFRZ Hyena frozen|HYENAHIT Hyena hit|HYENAJMP Hyena jumping|HYENAPNT Hyena panting|HYENAWLK Hyena walking|HYENSTUN Hyena stunned|HYENAEYE Hyena eyes|HYEN2BIT Hyena 2 biting|HYEN2BUK Hyena 2 bucking|HYEN2DAM Hyena 2 hurt|HYEN2FLP Hyena 2 flipped|HYEN2FRZ Hyena 2 frozen|HYEN2HIT Hyena 2 hit|HYEN2JMP Hyena 2 jumping|HYEN2PNT Hyena 2 panting|HYEN2RUN Hyena 2 running|HYEN2WLK Hyena 2 walking|BUTTERF Butterfly|BUGS Bugs|PMEAT Pumbaa 'meat'|PUMBAA Pumbaa|PUMBBURP Pumbaa burping|TMBUGTOS Timon tossing bugs|TMWKWAIT Timon waiting|TMIDLE Timon standing|TMJUMP1 Timon jump 1|TMJUMP2 Timon jump 2|TMRUN Timon running|TMSKID Timon skidding|TMTRIP Timon tripping|DESTINY Destiny|CIRCLE Circle|UP1 Extra life|COMPLETE Level complete|CONFUSE Confusion|LEVELS Level names|CONTINUE Continue|GAMEOVER Game over|INTRO Intro|PAWS_GEN Paws|RAFIKI Rafiki|COLLECT Collectables|NUMBERS Numbers|ARROW Arrow|ARROW2 Arrow 2|BRANCH Branch|GIRAF Giraffe|LOGLVL2 Log|LVL2BIRD Bird|MONKYDN Monkey, down|MONKYDN2 Monkey, down 2|MONKYSWG Monkey swinging|MONKYSW2 Monkey swinging 2|MONKYTHW Monkey throwing|MONKYTH2 Monkey throwing 2|MONKYUP Monkey, up|MONKYUP2 Monkey, up 2|OSTRCBOD Ostrich body|OSTRCHDN Ostrich, head down|OSTRCHUP Ostrich, head up|OSTRCJMP Ostrich jumping|RHINOHRN Rhino horn|RHINOSM Rhino|RHINTAL3 Rhino tail|BONE1 Bone 1|BONE2 Bone 2|BONE3 Bone 3|BONE4 Bone 4|BONESPIS Bone pieces|BONTSK1 Tusk 1|BONTSK2 Tusk 2|BONTSK3 Tusk 3|BONTSK4 Tusk 4|RWDLVL3 Level 3 pick-ups|SKINBNCE Skin bouncing|SKINS Skins|SKINSBRK Skin breaking|SKIN_SM Small skin|VULTRCIR Vulture circling|VULTRDIE Vulture dying|VULTRDIV Vulture diving|VULTROFF Vulture taking off|VULTRPER Vulture perched|VULTRRUN Vulture running|WALL2S Wall 2|WALLS Walls|BOLD_LG5 Large boulder|BOLD_SM5 Small boulder|CRUMBLIN Crumbling ledge|FROGJMP Frog jumping|FROGSIT Frog sitting|FROGSPT Frog spitting|GORILEAT Gorilla eating|GORILFAL Gorilla falling|GORILHAM Gorilla hammering|GORILLOK Gorilla looking|GORILSIT Gorilla sitting|GORILSWH Gorilla swipe, high|GORILSWL Gorilla swipe, low|GORILTHR Gorilla throwing|LOGBOB Log bobbing|LOGIN Log arriving|LOGOUT Log leaving|LOGSINK Log sinking|LOGSPIN Log spinning|RAFIKI2 Rafiki 2|SPIDRHNG Spider hanging|SPIDRJMP Spider jumping|SPIDRWEB Spider web|SPIDRWLK Spider walking|SPITFR Frog spit|BATHANG Bat hanging|BATHIT Bat hit|CHETATCK Cheetah attacking|CHETBACK Cheetah backing off|CHETBUCK Cheetah bucking|CHETFLIP Cheetah flipped|CHETPANT Cheetah panting|CHETPRWL Cheetah prowling|CHETSWAT Cheetah swatting|GENER GENER (vines)|LV7SBOLD Level 7 boulder|MARMHANG Marmoset hanging|MARMROCK Marmoset with rock|MARMRUN Marmoset running|MARMTHRW Marmoset throwing|RCKVN7SB Rock and vine|VINEA Vine A|VINEB Vine B|VINEC Vine C|VINED Vine D|MUFASA3 Mufasa's ghost|DRIP Drip|LAVABUBS Lava bubbles|PLUG8S Plug|RAFTS Rafts|STALAC8 Stalactite|8GEYSBTS Geyser base|8GEYSTPS Geyser top|BFIRE1_S Big fire 1|BFIRE2_S Big fire 2|BOLT Lightning bolt|FIRE1 Fire 1|FIRE2 Fire 2|FIRE3 Fire 3|RAIN Rain|SPRKEXP Spark burst|SCBUCK Bucking|SCDEFEND Defending|SCFLIPUP Flip up|SCHITGND Hitting the ground|SCJUMP Jumping|SCPANT Panting|SCSHRED Shredding|SCSLSHMD Middle slash|SCSTUN Stunned|SCTURN Turning|SCWALK Walking|RWDLVL4 Level 4 pick-ups|RWDLVL5 Level 5 pick-ups|TITLE_S Title|SUN Sun|F8X8_S Small letters|1TIMONS Timon icon|BARS Status bars|GENERAL General""".split("|"):
    k,v=l.split(" ",1);FULL[k]=v
full=lambda n:FULL.get(n,n.title())
def play(v):
    """[(ticks, record, flipx, flipy, x, y, [sounds])], index where it loops to"""
    A=anim(v);i=0;fx_=fy=0;x=y=0;out=[];seen={};snd=[]
    while True:
        o=A[i]
        if o[0]=="loop":
            i=o[1]
            key=(i,fx_,fy)
            if key in seen: return out,seen[key]
            if len(out)>600: return out,0
            seen[key]=len(out);continue
        if o[0]=="goto": pass
        if (i,fx_,fy) not in seen: seen[(i,fx_,fy)]=len(out)
        elif o[0]!="loop": return out,seen[(i,fx_,fy)]
        if o[0]=="flipx": fx_^=1
        elif o[0]=="flipy": fy^=1
        elif o[0]=="movex": x+=-o[1] if fx_ else o[1]
        elif o[0]=="movey": y+=o[1]
        elif o[0]=="call":
            snd.append(o[1])
        elif o[0]=="frame": out.append((o[1]+1,o[2],fx_,fy,x,y,snd));snd=[]
        i+=1
def rgba(n,i,p=None):
    f=sp(n)[i];a=np.zeros(f[3].shape+(4,),"u1");a[...,:3]=PAL[palno(n) if p is None else p][f[3]];a[...,3]=f[4]*255;a[~f[4]]=0
    return Image.fromarray(a)

_tr={}
def trim(n,i):
    """x, y, width, height of the part of a picture that has any pixels"""
    if (n,i) not in _tr:
        m=sp(n)[i][4]
        if m.any(): ys,xs=m.nonzero();_tr[n,i]=(int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1))
        else: _tr[n,i]=(0,0,1,1)
    return _tr[n,i]

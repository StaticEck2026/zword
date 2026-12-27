"""What each cave is made of, and its colours."""
from tex import *
def R(*a):return [hexs(s) if len(s.split())>7 else gr(s) for s in a]
def gr(s,n=13,g=1.12):
    "a ramp of n steps through the colours given"
    q=hexs(s).astype(float);t=np.linspace(0,1,n)**g*(len(q)-1);i=np.minimum(t.astype(int),len(q)-2);f=(t-i)[:,None];return np.round(q[i]*(1-f)+q[i+1]*f).astype("u1")
G=RAMPS["green"]
# rock: three kinds of stone and what grows on it; packed earth (earth, two pebbles); sand; the wall far behind; cover on the ground; snow or drifts on top
LOOK={
0:dict(rock="round",cover=1,rock_r=R(*G),
  soil_r=R("0c0a08 17110b 231a10 312415 412f1b 523b21 644828 775830 8b6a3b a07e49 b7965c cfb076 e6cc98",G[1],G[2]),
  sand_r=R("2a1a0c 3e2711 543617 6b471d 845a24 9e702d b88738 d09f47 e3b75c f0cc78 f8df9c fdeec0 fffae0","1c1712 2b241b 3c3226 4e4232 625440 776750 8d7c62 a49277 bba98e d0c0a6 e2d5bf f0e7d6 fbf6ea"),
  back_r=R("050807 080d0b 0c1410 111c16 16251c 1c2f23 23392a 2b4532"),moss_r=R("0f1f0d 183014 23451a 305c20 417528 558f30 6ea93c 8bc34c abd966 cbec8a e6f9b4")),
1:dict(rock="round",cover=1,rock_r=R("04100e 0d322b 1f6b55 57a985 c8f0cf","06110f 17302f 33625c 78a496 dff2e4","05120c 124023 2c7a3a 7cbb59 e4f6b4","03140d 0b4a2a 1f9150 6fd889 dcffd9"),
  soil_r=R("06100e 12302a 2a5748 5f8f73 bfd9b4","06110f 1d3a38 41716a 8ab3a5 e4f4e8","05120c 1a4a2c 3d8a4a 93c873 ecf9c4"),
  sand_r=R("1b1130 3f2a66 77569f b490cc e7cdf0 fff4ff","120d20 2e2547 5b5080 9a90bb e6e0f4"),
  back_r=R("030908 07140f 0a1e19 0e2b24 13392f 194a3c 205b4a 296e58"),moss_r=R("04241a 0b4a2c 178044 35b765 7ee597 dbffd6")),
2:dict(rock="blunt",cover=1,rock_r=R("0d0705 3a1d0d 7c451c c08340 f6d79a","0e0806 3f2519 7c5038 b98c66 f2dcb6","0f0604 4a1a0c 93401b d5813c fbd18c","100a04 4a3010 8c6420 c9a24a f7e6a6"),
  soil_r=R("0c0605 2c160c 5a3217 8f5a2c cd9a5c","0e0806 3f2519 7c5038 b98c66 f2dcb6","0f0604 4a1a0c 93401b d5813c fbd18c"),
  sand_r=R("33200c 80551f c8963e efcb74 fff0bd fffdea","1c1712 4e4232 8d7c62 d0c0a6 fbf6ea"),
  back_r=R("080403 100806 1a0e09 26150c 331d11 422717 53331e 654027"),moss_r=R("2a1c08 57401a 8d6e2c c4a14b ecd68a fff6cc")),
3:dict(rock="round",cover=1,rock_r=R("0b0a06 2f2912 6b5d23 ad9645 f3e2a0","0c0907 38291a 745638 b48d61 f0d9ae","0a0c06 2c3414 5b6a26 9cac4c eaf0ac","0a1006 27400f 4f781d 93b83f e6f59c"),
  soil_r=R("0b0805 2a2010 564322 8b7140 cdb478","0c0907 38291a 745638 b48d61 f0d9ae","0a0c06 2c3414 5b6a26 9cac4c eaf0ac"),
  sand_r=R("33200c 80551f c8963e efcb74 fff0bd fffdea","1c1712 4e4232 8d7c62 d0c0a6 fbf6ea"),
  back_r=R("090705 120d09 1c150d 281e12 352818 443420 554229 675133"),moss_r=R("1a2408 38500f 5f8219 94b832 cde46a f6fbbd")),
4:dict(rock="blunt",cover=2,rock_r=R("08090c 22262e 4b525e 8b939e e6ebee","0a090b 2b282e 5a545e 9a929a ece6e6","07090b 1d2a31 415864 7f9ba6 e0f0f2","0c0f08 2c3418 5c6a30 9aa95a e6edb0"),
  soil_r=R("07080a 1a1d22 383d45 686f78 aeb5ba","0a090b 2b282e 5a545e 9a929a ece6e6","07090b 1d2a31 415864 7f9ba6 e0f0f2"),
  sand_r=R("151a08 3d4a14 74862a b3c04f e8eb95 fdfddc","16171a 3e4148 777d86 bcc2c8 f4f7f8"),
  back_r=R("040507 08090c 0d0f13 13161b 1a1e25 22272f 2c323b 373e48"),moss_r=R("161a0c 343d18 5b682a 8b9a48 bcc87c e9f0c0")),
5:dict(rock="ice",cover=2,rock_r=R("04142c 0c3d74 1f7cbd 63bfe6 dcf8ff","060f30 1a357e 3f74c4 8ab8ea ecf8ff","03182c 0b4c6c 1f8fa8 74d0d6 e2fffa","0a2c50 2f77ae 7fbfe4 cdeefc ffffff"),
  soil_r=R("030e20 0b2a50 1c5486 4c90bc a8dcf0","060f30 1a357e 3f74c4 8ab8ea ecf8ff","03182c 0b4c6c 1f8fa8 74d0d6 e2fffa"),
  sand_r=R("2d5a94 6fa6d6 b4daf2 e2f5fe ffffff ffffff","1a3a66 4a83b8 93c4e4 d8f0fb ffffff"),
  back_r=R("020815 040f22 071830 0b2341 103054 173f69 1f5080 2a6397"),moss_r=R("2b6ca4 63a7d6 a6d8f2 dcf4fe ffffff ffffff")),
7:dict(rock="hewn",cover=0,rock_r=R("0a0908 302b26 655c50 a59a86 f1ead6","0b0909 372d29 6f5c50 b0998a f4e6d8","090a09 2b2e29 5a6054 989f8c ecefdb","0c1009 333c1e 66743a a5b26a eef3c4"),
  soil_r=R("090807 26221e 4d463d 82786a c4b9a4","0b0909 372d29 6f5c50 b0998a f4e6d8","090a09 2b2e29 5a6054 989f8c ecefdb"),
  sand_r=R("3a2716 86602f c99f60 ecd09a fcefcf fffcf2","1c1712 4e4232 8d7c62 d0c0a6 fbf6ea"),
  back_r=R("060505 0c0b0a 141210 1d1a17 28241f 342f29 423c34 514a40"),moss_r=R("5a3d1c 9c7438 d2a968 efd5a4 fcf0d6 ffffff")),
8:dict(rock="crystal",cover=0,rock_r=R("1a0412 5e0c3e b51f6e ef6fae ffe3f4","180518 501250 982f92 dd7fce ffe6fc","1e040c 6e1030 c92e56 f98796 ffe9e6","1a0412 5e0c3e b51f6e ef6fae ffe3f4"),
  soil_r=R("160410 46102f 8a2a5c c86a94 f4bcd4","180518 501250 982f92 dd7fce ffe6fc","1e040c 6e1030 c92e56 f98796 ffe9e6"),
  sand_r=R("4a1030 a83a70 e886ac fcc8dc fff2f7 ffffff","1a0412 5e0c3e b51f6e ef6fae ffe3f4"),
  back_r=R("0c0209 170512 23081b 310c26 411132 53183f 67204e 7c2a5e"),moss_r=R("5e0c3e b51f6e ef6fae ffc4e2 ffffff"))}
L=dict(LOOK[3]);L["back_r"]=R("070608 0e0c10 161319 1f1b24 2a2530 37303e 453d4e 554c60");L["moss_r"]=R("261c06 543f0c 8f6d18 c89f33 f0cf70 fff5c6")
L["rock_r"]=R("0b0906 332511 73561f b68c40 f7dc9a","0c0808 38261f 755043 b48570 f0d4bc","0a0b07 2e3016 606330 a2a456 eeecb0","0f0b05 45330d 86661c c69d3c f8e294");LOOK[6]=L

for k,t in enumerate(("1a1408 5a4a1c 9a8638 d8c878 fff6cc","041c16 12614c 3fae86 a6ecc4 f2fff4","1c0e06 6a3a16 b87838 f0c080 fff2d4","1c1608 6a5420 b09440 ecd890 fffae0","0c0e12 3c424c 7c8692 c4ccd2 ffffff","06224a 1d6cae 62bce8 c4f0fc ffffff","1c1208 6e4a24 b88648 f0cf90 fff6da","14110e 5a5044 a0927c e0d2b4 fffaea","2a061a 84164e dc4a90 ffa8d0 fff0f8")):LOOK[k]["trim_r"]=R(t)

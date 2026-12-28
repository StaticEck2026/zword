"""Twenty new movements for the skaters. Each: name, what it is for, pictures as (how long in 60ths, what differs from standing)."""
from doll import *
D_=dict
low=D_(hip=11.6,lean=.34,nod=1.6)
def M_(t,**k):return (t,k)
snow=lambda f,r,n,far,high,s:("snow",f,r,n,far,high,s);puck=lambda f,r=0,u=.4:("puck",f,r,u)
MOVES=[
("HOCKEY STOP","Turns side-on, digs both blades in and throws up a wall of snow",0,[
 M_(8,fl=(-6,-2,1.5),pl=.5),M_(5,yaw=.6,hip=12.6),M_(5,yaw=1.2,hip=11.6,roll=.18,fl=(1.6,-4.4,0),fr=(-1.2,-1.4,0),fx=[snow(4,0,16,7,5,1)]),
 M_(6,yaw=1.45,hip=10.8,roll=.3,fl=(1.8,-5.6,0),fr=(-1.2,-2.2,0),hyaw=-1,fx=[snow(5,0,40,12,10,2)]),M_(6,yaw=1.45,hip=10.4,roll=.3,fl=(1.8,-5.6,0),fr=(-1.2,-2.2,0),hyaw=-1,fx=[snow(6,0,46,16,12,3)]),
 M_(7,yaw=1.4,hip=11,roll=.2,fl=(1.8,-5,0),fr=(-1.2,-1.8,0),hyaw=-1,fx=[snow(8,0,24,15,6,4)]),M_(8,yaw=.8,hip=12.4,hyaw=-.6,fx=[snow(9,0,9,13,2,5)]),M_(12)]),
("TIGHT TURN","Leans hard into the corner, the outside skate crossing over the inside one",1,[
 M_(7,roll=-.3,hip=12,fl=(1,-1.5,0),fr=(-3,5,.5),blade=(13,-3,.8)),M_(7,roll=-.36,hip=11.6,fl=(-1,0,0),fr=(2,2,2.4),kr=.4,blade=(13,-4,.8)),M_(7,roll=-.4,hip=11.4,fl=(-3,1.5,0),fr=(3,-4,.4),blade=(12,-5,.8),fx=[snow(-3,3,6,-6,3,7)]),
 M_(7,roll=-.38,hip=11.4,fl=(-6,3,1),pl=.4,fr=(2.5,-4.4,0),blade=(12,-5,.8),fx=[snow(-4,3,9,-8,4,8)]),M_(7,roll=-.34,hip=11.8,fl=(-1,-3,2),fr=(1,-1,0),blade=(13,-4,.8)),M_(7,roll=-.3,hip=12.2,fl=(2,-3.5,0),fr=(-2,2.5,0),blade=(13,-3,.8))]),
("BACKWARD SKATE","Defender's glide: sits low, skates pushing out in turn, one hand on the stick",1,[
 M_(9,hip=11.2,lean=.3,fl=(1,-2.4,0),fr=(1,2.4,0),hl=(3,-5.5,11),grip=(5,3,12.5),blade=(17,4,.6)),M_(8,hip=10.8,lean=.3,fl=(3.4,-5.5,0),tl=-.5,fr=(.4,2,0),hl=(2.5,-6,11.5),grip=(5,3,12.2),blade=(17,2,.6),fx=[snow(4,-6,5,3,2,1)]),
 M_(8,hip=11,lean=.3,fl=(-1.5,-5,0),tl=-.2,fr=(.6,2.2,0),hl=(2.5,-6,11.2),grip=(5,3,12.4),blade=(17,3,.6)),M_(9,hip=11.2,lean=.3,fl=(1,-2.4,0),fr=(1,2.4,0),hl=(3,-5.5,11),grip=(5,3,12.5),blade=(17,4,.6)),
 M_(8,hip=10.8,lean=.3,fr=(3.4,5.5,0),tr=.5,fl=(.4,-2,0),hl=(3.4,-5.5,11),grip=(5,3.4,12.2),blade=(17,6,.6),fx=[snow(4,6,5,3,2,2)]),M_(8,hip=11,lean=.3,fr=(-1.5,5,0),tr=.2,fl=(.6,-2.2,0),hl=(3.4,-5.5,11.2),grip=(5,3.2,12.4),blade=(17,5,.6))]),
("SPIN MOVE","Whips round full circle with the puck to lose a checker",0,[
 M_(6,**low,fx=[puck(16,5)])]+[M_(4,hip=10.8,lean=.3,nod=1.2,yaw=a*pi/4,fl=(-1,-3.2,0),fr=(1.5,3.2,0),blade=(11,5,.8),fx=[puck(13*cos(a*pi/4)-6*sin(a*pi/4),13*sin(a*pi/4)+6*cos(a*pi/4)),snow(0,0,7,-7,3,a)]) for a in range(1,8)]+[M_(6,**low,fx=[puck(16,5)]),M_(10)]),
("DEKE","Puck dragged from one side to the other while head and shoulders sell the fake",1,[
 M_(6,hip=11.4,lean=.32,tilt=.15,blade=(12,8,.8),grip=(4.5,1,14),fx=[puck(15,8)]),M_(5,hip=11.2,lean=.34,tilt=.25,twist=.35,blade=(11,10,.8),grip=(5,0,14),fr=(2,3.5,0),fl=(-2,-2.4,0),fx=[puck(14,10)]),M_(5,hip=11.2,lean=.34,blade=(13,3,.8),grip=(5,1,14),fx=[puck(16,3)]),
 M_(6,hip=11.2,lean=.34,tilt=-.2,twist=-.3,blade=(12,-5,.8),grip=(5,3,14),fl=(2,-3.5,0),fr=(-2,2.4,0),fx=[puck(15,-5)]),M_(5,hip=11.2,lean=.34,tilt=-.28,twist=-.45,blade=(10,-8,.8),grip=(5,3.4,14),fl=(2.4,-4,0),fr=(-2,2.4,0),fx=[puck(13,-8)]),M_(5,hip=11.4,lean=.32,blade=(13,1,.8),grip=(4.6,2,14),fx=[puck(16,1)])]),
("BACKHAND SHOT","Cradles the puck on the wrong side and flicks it up off the back of the blade",0,[
 M_(8,**low,blade=(10,-5,.8),grip=(5,3,14),fx=[puck(12,-5)]),M_(8,hip=11.2,lean=.36,twist=-.6,blade=(2,-10,.8),grip=(5,-1,14),fl=(2,-3,0),fr=(-3,2.4,0),fx=[puck(4,-10)]),M_(5,hip=11.6,lean=.32,twist=-.25,blade=(9,-7,.8),grip=(6,0,14),fl=(3,-2.4,0),fr=(-5,2,1),pr=.4,fx=[puck(12,-6)]),
 M_(4,hip=12.4,lean=.2,twist=.2,blade=(16,-1,5),grip=(6,2,15),fl=(3,-2.2,0),fr=(-7,2,1.6),pr=.5,fx=[puck(23,-3,4)]),M_(8,hip=13,lean=.05,twist=.5,blade=(14,5,17),grip=(5,2,15),turn=.6,fl=(2.4,-2.2,0),fr=(-7.5,2,2.4),pr=.6,fx=[puck(33,-3,8)]),M_(8,hip=13,lean=.12,twist=.3,blade=(14,5,8),grip=(4,2,14.5),fl=(1.4,-2.2,0),fr=(-3,2,.5)),M_(8)]),
("ONE-TIMER","Winds up while the pass is still coming and hammers it first time off one knee",0,[
 M_(7,hip=12.8,twist=.4,blade=(-4,10,9),grip=(1,5,16),low=.7,fx=[puck(24,-14)]),M_(8,hip=13,lean=.02,twist=.9,blade=(-11,7,23),grip=(-1,6,19),low=.6,turn=2.4,fl=(3.4,-2.4,0),fr=(-3,2.6,0),hyaw=-.5,fx=[puck(19,-5)]),
 M_(5,hip=11,lean=.25,twist=.4,blade=(1,11,6),grip=(3,5,14),low=.8,fl=(4.6,-2.4,0),fr=(-5,2.6,.4),pr=.7,fx=[puck(14,3)]),M_(4,hip=8.8,lean=.36,twist=-.1,blade=(12,4,.8),grip=(5,3,11.4),low=.8,fl=(5,-2.4,0),fr=(-7,2.2,.6),pr=1.1,fx=[puck(15,4),snow(11,4,8,6,4,2)]),
 M_(5,hip=7.6,lean=.3,twist=-.6,blade=(15,-7,7),grip=(6,0,12),low=.7,turn=-.6,fl=(5,-2.6,0),fr=(-7,2.2,.6),pr=1.1,fx=[puck(33,4,3)]),M_(10,hip=7.4,lean=.16,twist=-.9,blade=(6,-9,21),grip=(5,-2,13),low=.6,turn=-1.6,fl=(5,-2.6,0),fr=(-7,2.2,.6),pr=1.1),
 M_(8,hip=10,lean=.24,twist=-.3,blade=(13,2,3),fl=(3.6,-2.4,0),fr=(-5,2.2,.4),pr=.6),M_(8)]),
("WRIST SHOT","Rolls the wrists from behind the hip and lets it go, blade pointing where it went",0,[
 M_(8,**low,blade=(8,9,.8),fx=[puck(10,9)]),M_(9,hip=11.4,lean=.3,twist=.7,blade=(-1,11,.8),grip=(3,4,14),fl=(3,-2.4,0),fr=(-2.4,2.4,0),fx=[puck(1,12)]),M_(4,hip=11.8,lean=.3,twist=.3,blade=(8,8,.8),grip=(5,3,14),fl=(3.4,-2.2,0),fr=(-4,2.2,.6),fx=[puck(11,8)]),
 M_(4,hip=12.4,lean=.26,twist=-.1,blade=(15,3,2),grip=(5,3,14.4),fl=(3.4,-2.2,0),fr=(-6.5,2.2,1.6),pr=.5,fx=[puck(22,3,3)]),M_(9,hip=12.8,lean=.18,twist=-.4,blade=(18,-1,10),grip=(6,2,15),low=.7,fl=(3,-2.2,0),fr=(-8,2.2,2.4),pr=.7,fx=[puck(34,2,8)]),M_(8,hip=13,blade=(15,3,4),fl=(1.6,-2.2,0),fr=(-3.4,2.2,.6)),M_(8)]),
("DROP PASS","Heels the puck back between the skates to a team-mate behind, with a look over the shoulder",0,[
 M_(8,**low,fx=[puck(16,3)]),M_(5,hip=11.8,lean=.4,blade=(15,2,.8),grip=(5,2,13.6),fl=(-1,-3.6,0),fr=(1.4,3.6,0),fx=[puck(12,0)]),M_(5,hip=11.6,lean=.44,blade=(7,1,.8),grip=(5,2,13.4),fl=(-1,-4,0),fr=(1.4,4,0),fx=[puck(3,0)]),
 M_(6,hip=11.8,lean=.38,blade=(3,1,.8),grip=(4.6,2,13.6),fl=(-1,-4,0),fr=(1.4,4,0),fx=[puck(-8,0)]),M_(8,hip=12.4,lean=.24,twist=.5,hyaw=1.4,blade=(8,6,.8),fl=(-1,-3,0),fr=(1.4,3,0),fx=[puck(-20,0)]),M_(10,hip=12.8,twist=.5,hyaw=1.8,blade=(12,7,.8),fx=[puck(-32,0)]),M_(8)]),
("POKE CHECK","One-handed lunge, stick stretched out flat along the ice to knock the puck away",0,[
 M_(8,hip=11.4,lean=.3,hl=(2.4,-5.4,12),grip=(4,3,13),blade=(12,5,.8),fx=[puck(29,2)]),M_(4,hip=10,lean=.5,hl=(-1,-6,13),grip=(7,2.4,11),blade=(18,3,.6),fr=(4.6,2,0),fl=(-5,-2,.4),fx=[puck(27,2)]),
 M_(6,hip=8.6,lean=.72,nod=2,hl=(-4,-7,13),grip=(10,2,8),blade=(23,2,.4),fr=(6.4,2,0),fl=(-9,-2,.8),pl=.7,fx=[puck(26,2)]),M_(7,hip=8.4,lean=.74,nod=2,hl=(-4.6,-7,13.4),grip=(10.4,2,7.8),blade=(24,2,.4),fr=(6.6,2,0),fl=(-9.4,-2,.8),pl=.7,fx=[puck(32,8),snow(25,3,5,4,2,1)]),
 M_(6,hip=10.4,lean=.46,hl=(-1,-6,13),grip=(7,2.4,11.4),blade=(18,3,.6),fr=(4.4,2,0),fl=(-5,-2,.6),pl=.4),M_(8)]),
("SHOULDER CHECK","Drops the shoulder, drives up through the legs and bounces off the hit",0,[
 M_(7,fl=(-6,-2,1.6),pl=.5,hip=12.2,lean=.3),M_(6,hip=10.8,lean=.42,twist=-.5,grip=(4,-1,12.5),blade=(8,-9,7),low=1,fl=(-4,-2.2,0),fr=(3,2.4,0)),M_(5,hip=11.6,lean=.5,twist=-1,adv=3,tilt=.2,grip=(3,-3,14),blade=(3,-12,11),low=.9,fr=(2.4,2.4,0),fl=(-7,-2,.8),pl=.6,fx=[snow(-6,-2,8,-6,4,3)]),
 M_(6,hip=13,lean=.34,twist=-1.1,adv=5,tilt=.22,grip=(3,-3,16),blade=(2,-12,14),low=.9,fr=(1.4,2.4,0),fl=(-7.5,-2,1.6),pl=.7,fx=[snow(8,2,10,5,14,4)]),M_(7,hip=13.4,lean=-.06,twist=-.6,adv=3,grip=(3.6,-1,16),blade=(8,-9,10),low=.9,fr=(2,2.4,0),fl=(-3,-2.2,0)),M_(8,hip=12.8,adv=1),M_(8)]),
("STUMBLE","Knocked off balance: arms flailing, one skate in the air, then just about saves it",0,[
 M_(6,lean=-.2,nod=0,hip=12.8,hl=(1,-7.5,20),grip=(3,7,19),blade=(8,12,8)),M_(6,lean=-.4,nod=-.6,hip=12.4,hl=(-2,-8.5,22),grip=(0,8.5,22),blade=(-2,14,12),fr=(6,2,5),pr=-.5,fl=(1,-1.6,0)),M_(6,lean=-.3,nod=-.4,tilt=.3,hip=12.4,hl=(3,-8,23),grip=(-1,8.5,18),blade=(-8,13,8),fr=(5,3,3.6),pr=-.4,fl=(.6,-1.6,0)),
 M_(6,lean=.1,tilt=-.35,hip=12.2,hl=(1,-8.6,17),grip=(2,8,22),blade=(4,15,14),fr=(-2,5,1.6),fl=(1,-1.6,0)),M_(6,lean=.6,nod=1.6,hip=11.2,hl=(6,-6.6,15),grip=(5,7,15),blade=(13,10,6),fr=(3,3.4,0),fl=(-4.6,-2,1)),M_(8,lean=.46,hip=11.2,hl=(4,-5.6,12),fr=(2,3,0),fl=(-1.6,-3,0)),M_(8,hip=12.6),M_(8)]),
("KNOCKED FLAT","Feet go from under him, lands on his back and slides, stick gone",0,[
 M_(5,lean=-.3,nod=-.4,hl=(2,-7,20),hr=(1,7.4,21),stick=0,fx=[("piece",(6,6,14),(15,8,8),1)]),M_(5,lay=-.55,rise=1,nod=0,hl=(3,-7.6,19),hr=(2,7.6,20),stick=0,fr=(5,2,4),fl=(3,-2,2.6),fx=[("piece",(9,7,8),(19,8,5),1)]),M_(5,lay=-1.1,rise=3,nod=0,hl=(3,-7.6,18),hr=(2,7.6,19),stick=0,fr=(6,2,5),fl=(5,-2,3),fx=[("piece",(12,7,2),(23,8,1),1)]),
 M_(6,lay=-1.52,rise=.6,adv=2,nod=.4,hl=(1,-7.6,18),hr=(0,7.6,19),stick=0,fr=(5,2,3),fl=(4,-2,1),fx=[snow(-10,0,16,-8,5,3),("piece",(14,7,.4),(26,8,.4),1)]),M_(9,lay=-1.56,rise=0,adv=2,nod=.4,hl=(-1,-6.6,14),hr=(-1,6.8,16),stick=0,fr=(4,2,.6),fl=(1,-2,0),fx=[snow(-14,0,8,-7,2,4),("piece",(15,7,.4),(27,8,.4),1)]),
 M_(16,lay=-1.56,rise=0,adv=2,nod=.8,hl=(-1,-6,12),hr=(-1,6,13),stick=0,fr=(1.4,2,0),fl=(.6,-2,0),fx=[("piece",(15,7,.4),(27,8,.4),1)])]),
("GETTING UP","Sits up off the ice, gathers his stick, gets one skate under him and pushes up",0,[
 M_(12,lay=-1.56,rise=0,adv=2,nod=.8,hl=(-1,-6,12),hr=(-1,6,13),stick=0,fr=(1.4,2,0),fl=(.6,-2,0),fx=[("piece",(15,7,.4),(27,8,.4),1)]),M_(8,hip=3.4,lean=-.5,nod=.6,adv=-5,hl=(-6,-5,1),hr=(-6,5,1),stick=0,fl=(9,-2.2,.4),pl=-.9,fr=(7.4,2.2,.4),pr=-.7,fx=[("piece",(15,7,.4),(27,8,.4),1)]),
 M_(9,hip=3.8,lean=.1,nod=1,adv=-4,hl=(-3,-6,1),hr=(4,4,8),stick=0,fl=(5,-2.4,0),fr=(6,2.4,0),fx=[("piece",(15,7,.4),(27,8,.4),1)]),M_(9,hip=6.8,lean=.7,nod=1.6,adv=-2,hl=(6,-3,7),grip=(8,4.4,2.4),blade=(21,7,.6),fr=(4.8,2.4,0),fl=(-5.6,-2,.4),pl=1.2),
 M_(9,hip=7.4,lean=.5,adv=-1,hl=(4.6,2.4,9),grip=(5,4.4,8),blade=(17,7,.6),fr=(4.4,2.2,0),fl=(-6,-2,.4),pl=1.2),M_(8,hip=9.6,lean=.5,grip=(5,3.4,11),blade=(16,6,.6),fr=(3.4,2.2,0),fl=(-5,-2,.4),pl=.8),M_(8,hip=12,lean=.3,fr=(2,2.2,0),fl=(-2,-2.2,0)),M_(10)]),
("SHOT BLOCK","Drops to one knee in the shooting lane, stick flat on the ice, glove spread wide",0,[
 M_(6,hip=11,lean=.3),M_(5,hip=8.6,lean=.2,hl=(3.4,-7,11),grip=(4,4,8),blade=(12,11,.6),fr=(3.6,3,0),fl=(-4.6,-2.6,.4),pl=.8),M_(5,hip=6.9,lean=.14,hl=(3,-8.6,13),grip=(3,6,4),blade=(7,18,.4),turn=1.2,fr=(4.4,3,0),fl=(-5.6,-3,.4),pl=1.2,fx=[puck(28,1,4)]),
 M_(5,hip=6.7,lean=.2,hl=(3,-9,14),grip=(3,6,4),blade=(7,18,.4),turn=1.2,fr=(4.4,3,0),fl=(-5.6,-3,.4),pl=1.2,fx=[puck(10,0,8),snow(8,0,6,4,12,2)]),M_(6,hip=6.4,lean=.36,hl=(4,-7,10),grip=(3,6,4),blade=(7,18,.4),turn=1.2,fr=(4.4,3,0),fl=(-5.6,-3,.4),pl=1.2,fx=[puck(17,-9,2)]),
 M_(7,hip=7,lean=.3,hl=(3.4,-7,10),grip=(3.6,5,7),blade=(12,13,.6),fr=(4.4,3,0),fl=(-5.6,-3,.4),pl=1.2,fx=[puck(27,-20)]),M_(8,hip=10.4,lean=.36,fr=(3,2.4,0),fl=(-3.4,-2.4,.2),pl=.5),M_(8)]),
("FIST PUMP","Glides on one skate, knee up, and pulls the train whistle: his first of the night",1,[
 M_(7,hip=13.2,lean=-.04,nod=.4,hl=(5.4,-4.4,16),grip=(3,5,12.6),blade=(13,9,3),fl=(4,-2.2,3),fr=(.4,1.6,0)),M_(6,hip=13.4,lean=-.12,nod=0,hl=(4.6,-4.8,23),grip=(2,5.4,12.6),blade=(12,10,4),fl=(6,-2.4,6.4),pl=-.2,fr=(.2,1.4,0)),M_(6,hip=13.4,lean=-.16,nod=-.2,hl=(3,-4.6,28),grip=(1.6,5.6,13),blade=(11,11,5),fl=(6.4,-2.4,7.4),pl=-.2,fr=(0,1.4,0)),
 M_(5,hip=13,lean=.04,hl=(6,-4.4,19),grip=(2,5.6,12.6),blade=(12,10,4),fl=(6,-2.4,6.6),pl=-.2,fr=(.2,1.4,0)),M_(6,hip=12.2,lean=.26,nod=1.2,hl=(4,-4.6,13),grip=(2.4,5.4,12),blade=(13,9,3),fl=(5,-2.4,5),fr=(.4,1.6,0)),M_(6,hip=12.6,lean=.14,hl=(6,-4.4,17),grip=(2.6,5.2,12.4),blade=(13,9,3),fl=(5,-2.4,5),fr=(.4,1.6,0))]),
("STICK TO THE ROOF","Stick held high in both hands, hopping with joy",1,[
 M_(7,hip=11.6,lean=.1,nod=.6,grip=(-1,-5,20),blade=(12,10,22),low=1.1,turn=.8),M_(6,hip=13.4,lean=-.06,nod=0,grip=(-3,-6,28.4),blade=(11,10,30.5),low=1.1,turn=.8,sfront=5),M_(5,rise=2.4,hip=13.4,lean=-.1,nod=-.2,grip=(-4,-6,29.4),blade=(10,10,32),low=1.1,turn=.8,sfront=5,fl=(-3,-2.4,.6),pl=.4,fr=(-1,2.4,1),pr=.4,fx=[snow(0,0,5,-4,2,1)]),
 M_(5,rise=3.4,hip=13.2,lean=-.1,nod=-.2,grip=(-4,-6,29.6),blade=(10,10,33),low=1.1,turn=.8,sfront=5,fl=(-4.4,-2.4,2.4),pl=.6,fr=(-2,2.4,2),pr=.6),M_(5,rise=1.6,hip=13.4,lean=-.06,nod=0,grip=(-3.6,-6,29),blade=(10,10,31.5),low=1.1,turn=.8,sfront=5,fl=(-2,-2.4,.6),fr=(0,2.4,.4)),M_(7,hip=11.8,lean=.08,nod=.4,grip=(-2.6,-5.4,25),blade=(11,10,26.5),low=1.1,turn=.8,sfront=5,fx=[snow(0,0,6,4,2,4)])]),
("KNEE SLIDE","Down on both knees across the ice, snow behind him, stick and fist in the air",0,[
 M_(6,hip=11,lean=.24),M_(5,hip=7.4,lean=.06,nod=.4,hl=(5,-6,14),grip=(3,6,13),blade=(10,12,17),fl=(-6,-2.4,.6),pl=1.2,fr=(-6,2.4,.6),pr=1.2,fx=[snow(-5,0,14,-9,5,1)]),M_(7,hip=6.6,lean=-.16,nod=0,adv=1,hl=(2,-6.6,21),grip=(1,6.4,20),blade=(5,10,33),fl=(-5.6,-2.6,.5),pl=1.3,fr=(-5.6,2.6,.5),pr=1.3,fx=[snow(-6,0,24,-13,7,2)]),
 M_(7,hip=6.4,lean=-.3,nod=-.4,adv=2,hl=(0,-6.6,22),grip=(0,6.4,21),blade=(3,10,34),fl=(-5.4,-2.6,.5),pl=1.3,fr=(-5.4,2.6,.5),pr=1.3,fx=[snow(-6,0,26,-15,8,3)]),M_(7,hip=6.4,lean=-.24,nod=-.4,adv=2,hl=(2.6,-6.6,19),grip=(1,6.4,20),blade=(6,10,33),fl=(-5.4,-2.6,.5),pl=1.3,fr=(-5.4,2.6,.5),pr=1.3,fx=[snow(-7,0,18,-13,6,5)]),
 M_(7,hip=6.4,lean=-.3,nod=-.4,adv=1.4,hl=(0,-6.6,22),grip=(0,6.4,21),blade=(3,10,34),fl=(-5.4,-2.6,.5),pl=1.3,fr=(-5.4,2.6,.5),pr=1.3,fx=[snow(-7,0,10,-10,4,6)]),M_(12,hip=6.6,lean=-.1,nod=0,adv=1,hl=(2,-6.6,21),grip=(1,6.4,19),blade=(6,10,32),fl=(-5.6,-2.6,.5),pl=1.3,fr=(-5.6,2.6,.5),pr=1.3)]),
("SMASHES HIS STICK","Swings it over his head, breaks it on the ice and hangs his head",0,[
 M_(7,grip=(4,2,16),blade=(12,3,12),low=.7),M_(8,hip=13.4,lean=-.14,nod=0,grip=(-1,1,26),blade=(-13,2,33),low=.5,turn=3.1,sfront=5),M_(4,hip=12.8,lean=.16,grip=(6,1,20),blade=(18,2,22),low=.6),M_(5,hip=10.8,lean=.6,nod=1.6,grip=(8,1,10),blade=(18,2,.8),low=.6,fr=(3,2.4,0),fl=(-3,-2.4,0),fx=[snow(17,2,12,5,8,1)]),
 M_(5,hip=11,lean=.56,nod=1.6,hr=(8,2,11),grip=(8,1,11),blade=(14,2,8),stick=0,fr=(3,2.4,0),fl=(-3,-2.4,0),fx=[("piece",(7,2,12),(13,2,8),0),("piece",(17,3,8),(24,5,13),1),snow(17,2,8,8,10,2)]),M_(6,hip=12,lean=.4,nod=1.8,hr=(6,2.4,11.6),grip=(6,1,12),blade=(14,2,8),stick=0,fx=[("piece",(5,2,12),(11,2,7),0),("piece",(22,5,6),(30,8,2),1)]),
 M_(22,hip=12.8,lean=.3,nod=2.4,hr=(3.4,3.6,11),hl=(2,-3.8,11),stick=0,fx=[("piece",(3,3.6,11),(8,4,4),0),("piece",(26,6,.4),(35,9,.4),1)])]),
("OUT OF BREATH","End of a long shift: stick across the knees, shoulders heaving, breath in the cold air",1,[
 M_(12,hip=11.4,lean=.62,nod=1.8,grip=(5.4,-5.4,10),blade=(6.4,12,8.6),low=1,turn=1.5),M_(10,hip=11.6,lean=.54,nod=1.6,grip=(5.4,-5.4,10.2),blade=(6.4,12,8.8),low=1,turn=1.5),M_(10,hip=11.8,lean=.46,nod=1.4,grip=(5.4,-5.4,10.4),blade=(6.4,12,9),low=1,turn=1.5,fx=[("puff",13,0,18,0)]),
 M_(9,hip=11.8,lean=.5,nod=1.6,grip=(5.4,-5.4,10.4),blade=(6.4,12,9),low=1,turn=1.5,fx=[("puff",14,0,18,1)]),M_(9,hip=11.6,lean=.56,nod=1.8,grip=(5.4,-5.4,10.2),blade=(6.4,12,8.8),low=1,turn=1.5,fx=[("puff",16,0,19,2)]),M_(10,hip=11.4,lean=.6,nod=1.8,grip=(5.4,-5.4,10),blade=(6.4,12,8.6),low=1,turn=1.5,fx=[("puff",18,0,20,3)])]),
]
ORDER=[("E",0,0),("SE",pi/4,0),("S",pi/2,0),("SW",pi/4,1),("W",0,1),("NW",-pi/4,1),("N",-pi/2,0),("NE",-pi/4,0)]
def frames():
    return [[[Doll(q,a).picture(96,80,48,58) for a in(0,pi/4,pi/2,-pi/2,-pi/4)] for t,q in m[3]] for m in MOVES]
if __name__=="__main__":
    import sys
    p=palette(0x12,0x16);z=3
    for i in [int(x) for x in sys.argv[1:]]:
        m=MOVES[i];F=[[Doll(q,a).picture(96,80,48,58) for t,q in m[3]] for a in(0,pi/4,pi/2,-pi/2,-pi/4)]
        S=Image.new("RGB",(len(m[3])*64*z,5*52*z),(211,233,246))
        for r,l in enumerate(F):
            for c,g in enumerate(l):onto(S,g[14:66,16:80],c*64*z,r*52*z,z,p)
        S.save("v/m%02d.png"%i)

import sys
from build import *
import sets,sprt
def main(out="sw_new.nes"):
    R=Rom()
    # $E3CF: wait for the start of the picture gap BEFORE switching the frame interrupt on.  The original did it the other
    # way round, and the interrupt could clear the flag it was waiting for (rare endless black screen when a level loads)
    for b in(15,31):
        o=b*8192+0x3cf;assert bytes(R.P[o:o+14])==bytes.fromhex("a51809808518 8d0020 2088e3 58 60".replace(" ",""));R.P[o:o+14]=bytes.fromhex("2088e3a518098085188d00205860")
    TT=T.copy();sprt.patch(TT,False);R.C[:8192]=TT;sprt.palettes(R)
    for k in(1,2,8,9,10,11,17,3,4,13,23,14,15,16,18,21,22):R.add(sets.MK[k]())
    s=sets.both();cb=R.add(s,fixed=s.anim);R.anim(cb,[0x30,0x32,0x34],0xdfc5,0xb42d)
    s=sets.cant();cb=R.add(s,fixed=s.anim);R.anim(cb,[0x30,0x32],0xdfc9,0xb416)
    print("graphics banks",R.cb,"program banks",R.bk,R.pos);return R
if __name__=="__main__":open("sw_new.nes","wb").write(main().bytes())

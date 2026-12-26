import sys,re
from mips import *
def refs(lo,hi,segs="mab"):
    """instructions that touch lo..hi through lui+imm"""
    for s in segs:
        w=words(s);reg={}
        for i,x in enumerate(w):
            op=x>>26;rs=x>>21&31;rt=x>>16&31;im=(x&0xffff)-((x&0x8000)<<1)
            if op==15:reg[rt]=((x&0xffff)<<16,i)
            elif rs in reg and i-reg[rs][1]<40 and (op in(8,9) or op>=32):
                a=reg[rs][0]+im
                if lo<=a<hi:yield s,SEG[s][0]+4*i,a,md_name(op)
            elif x>>26==0 and x&63==0x21 and rs in reg and (x>>11&31)==rs:pass
def md_name(op):return {8:"addi",9:"addiu",32:"lb",33:"lh",35:"lw",36:"lbu",37:"lhu",40:"sb",41:"sh",43:"sw",49:"lwc1",57:"swc1"}.get(op,str(op))
if __name__=="__main__":
    for s,a,t,m in refs(int(sys.argv[1],16),int(sys.argv[2],16)):print(s,hex(a),hex(t),m,end="; ")
    print()

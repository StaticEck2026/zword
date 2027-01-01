# what happens with the result of each long multiplication before it is a plain word again
from w64 import *
import collections
ct=collections.Counter()
for s in "mab":
    w=W[s];b=SEG[s][0]
    for f in STARTS[s].values():
        if s=="m" and not game(f[0]):continue
        for p in range(f[0],f[1],4):
            x=w[(p-b)//4]
            if dbl(x)!="dsrl":continue
            r=x>>11&31; rt=x>>16&31
            # the definition
            q=p-4
            while q>=f[0]:
                y=w[(q-b)//4]
                if y>>26==0 and y&63==18 and (y>>11&31)==rt:break
                q-=4
            z=q-4
            while z>=f[0] and not(w[(z-b)//4]>>26==0 and w[(z-b)//4]&63 in(24,25,26,27,28,29,30,31)):z-=4
            if q<f[0] or p-q>40 or dbl(w[(z-b)//4])!="dmultu" :print("odd",s,hex(p),hex(q),hex(z))
            ct["shift",x>>6&31]+=1
            q=p+4
            while 1:
                y=w[(q-b)//4];op=y>>26;rs,ry,rd,fn=y>>21&31,y>>16&31,y>>11&31,y&63
                use=False;what=dis(q,s,4)[0][1] if y else "nop"
                if op==0:use=(rs==r and fn not in(0,2,3)) or ry==r
                elif op in(2,3):ct["jump"]+=1;print("jump",s,hex(p)) if 0 else None;break
                else:use=rs==r or (ry==r and (op in(4,5,20,21) or op>=40))
                if use:
                    ct[what]+=1
                    if what in("slt","sltu","slti","sltiu","bltz","bgez","blez","bgtz","beqz","bnez","beq","bne","sra","srl","srav","srlv","mult","multu","div","divu","move","or","and","nor","xor"):print(what,s,hex(q),end='; ')
                    break
                if (op==0 and rd==r) or (8<=op<16 or 32<=op<40) and ry==r:ct["lost"]+=1;break
                if isbr(y):ct["branch"]+=1;break
                q+=4
print(ct)

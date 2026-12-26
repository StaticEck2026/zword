from ana import *
import collections
B7=lambda a:a-0x8000+7*0x4000
L=sorted(d.ins);prev={L[i+1]:L[i] for i in range(len(L)-1) if L[i]+d.ins[L[i]][0]==L[i+1]}
sites=[]
for p,(n,t,k,v) in d.ins.items():
    if k in("call","jp","jpc","callc","jr","jrc") and v in(0x4f62,0x4f64,0x4f67,0x8000,0x8001,0x8002,0x4f63):
        q=p;hl=a=b=None;n_=0;tx=[]
        while q in prev and n_<14:
            q=prev[q];n_+=1;m,t2,k2,v2=d.ins[q]
            if t2.startswith("ld hl,{t}") and hl is None:hl=v2
            elif t2.startswith("ld bc,{t}") and b is None:b=v2>>8
            elif re.match(r"ld a,\$..$",t2) and a is None:a=int(t2[6:],16)
            elif t2=="xor a" and a is None:a=0
            elif re.match(r"ld b,\$..$",t2) and b is None:b=int(t2[6:],16)
            if k2 in("ret","jp","jr"):break
            tx.append(t2)
        sites.append((p,hl,a,b))
direct=[(p,v) for p,(n,t,k,v) in d.ins.items() if k=="imm" and t.startswith("ld ") and v is not None and 0x8000<=v<0xc000]
if __name__=="__main__":
    print(len(sites));
    for s in sorted(sites):print("%05x hl=%s last=%s spd=%s"%(s[0],hex(s[1]) if s[1] else None,s[2],s[3]),end=" | ")

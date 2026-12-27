exec(open("l.py").read().split("if __name__")[0])
import re,capstone
R=open("rom.bin","rb").read();h=lambda a:int.from_bytes(R[a:a+2],"big");L=lambda a:int.from_bytes(R[a:a+4],"big")
md=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_M68K_000)
i=[(x.address,x.mnemonic,x.op_str) for x in md.disasm(R[0x117d2:0x117ee],0x117d2)];print(i)
inC=lambda a:0x76b2<=a<0x1ad90 or 0xf600e<=a<0xffb20
print("code addresses taken:")
for a in sorted(ins):
    s,m,o=ins[a]
    for t in re.findall(r"#\$([0-9a-f]+)|\$([0-9a-f]+)\(pc\)",o):
        t=int(t[0] or t[1],16)
        if inC(t) and t>0xffff or inC(t) and "(pc)" in o or inC(t) and m.endswith(".l") and "movea" in m:
            print("%x %s %s"%(a,m,o),t in subs,t in ins)
print("data tables:")
seen=[]
for a in range(0x300,len(R)-3,2):
    if 0x1ad90<=a<0xf600e or a in ins or any(a-k in ins and ins[a-k][0]>k for k in(2,4,6,8)):continue
    t=L(a)
    if inC(t) and t%2==0 and t in ins and t not in subs:seen.append((hex(a),hex(t)))
print(len(seen),seen[:60])

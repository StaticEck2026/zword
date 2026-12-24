from le import *;import capstone,pickle,bisect
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=False
C=bytes(imgs[0]);CB=objs[0][1];CE=CB+objs[0][0];fx={a:v for a,v in fix}
ins={};todo=[entry];funcs={entry};dataref={}
cand=sorted({v for a,v in fix if CB<=v<CE})
def walk(st):
    todo=[st]
    while todo:
        a=todo.pop()
        while CB<=a<CE and a not in ins:
            g=next(cs.disasm(C[a-CB:a-CB+16],a),None)
            if not g: return
            ins[a]=(g.size,g.mnemonic,g.op_str);m=g.mnemonic
            if m[0]=="j" or m in("call","loop","loope","loopne"):
                if g.op_str.startswith("0x"):
                    t=int(g.op_str,16)
                    if m=="call": funcs.add(t)
                    todo.append(t)
                elif m=="jmp": break
                if m=="jmp": break
            if m in("ret","retf","iretd","iret","int3"): break
            a+=g.size
walk(entry);
for c in cand:
    if c not in ins: 
        funcs.add(c) if c not in ins else 0
        walk(c)
if __name__=="__main__":
    cov=sum(v[0] for v in ins.values());print("ins",len(ins),"bytes",cov,"of",CE-CB,"funcs",len(funcs))
    pickle.dump((ins,funcs),open("dis.pkl","wb"))
    with open("code.asm","w") as f:
        for a in sorted(ins):
            if a in funcs: f.write(f"\nsub_{a:x}:\n")
            f.write(f"{a:x}  {ins[a][1]} {ins[a][2]}\n")

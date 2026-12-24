import pickle,re,struct,capstone
R=open("rom/nhl94.bin","rb").read()
ins,subs,refs,inl,calls=pickle.load(open("t3.pkl","rb"))
md=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_M68K_000)
inside=bytearray(len(R))
for a in ins:
    for k in range(ins[a][0]):inside[a+k]=1
for a,(n,t) in inl.items():
    for k in range(n):inside[a+k]=2
gaps=[]
for lo,hi in((0x76b2,0x1ad90),(0xf600e,0xffb20)):
    a=lo
    while a<hi:
        if inside[a]:a+=1;continue
        b=a
        while b<hi and not inside[b]:b+=1
        gaps.append((a,b));a=b
print(len(gaps),sum(b-a for a,b in gaps))
def sweep(a,b):
    good=0;p=a;n=0;ends=0
    while p<b:
        i=next(md.disasm(R[p:p+12],p),None)
        if i is None or i.mnemonic.startswith("dc"):return n,p,False,ends
        p+=i.size;n+=1
        if i.mnemonic in("rts","jmp","bra.w","bra.b","rte"):ends+=1
    return n,p,p==b,ends
for a,b in gaps:
    if b-a<4:continue
    d=R[a:b];n,p,ok,e=sweep(a+(a&1),b)
    ramw=sum(0xb000<=struct.unpack(">H",d[i:i+2])[0]<0xdf00 for i in range(a&1,len(d)-1,2))
    if ok and e or ramw>=2:print("%x-%x"%(a,b),b-a,"ramw",ramw,"sweep",n,ok,"ends",e,d[:12].hex())

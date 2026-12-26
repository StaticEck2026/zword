from harvest import *
s=boot();b=s.save();ims=[]
for q in(0,):
    s.load(b);s.ram[0xc5]=q;sc(s,3,0x1f,0x80,0x1f)
    for f in range(1400):
        s.run(1)
        if s.ram[0xba]==0:s.ram[0x177]=0
        if s.ram[0x60] in(0,1,8,9) or s.ram[0xb9]!=3:break
        log(s,("scene",3))
        if f in(330,420,500,560,640,720,800,900):ims.append(s.img())
        if f%25==20:
            c=bytes(s.cram);d=SN.setdefault(("scene",3),{});d.setdefault(c,[0,bytes(s.vram)]);d[c][0]+=1
    print("Z",q,f,s.ram[0xba])
pickle.dump((OB,{k:sorted(v.items(),key=lambda q:-q[1][0])[:3] for k,v in SN.items()}),open("ob8.pkl","wb"))
print("Z",sorted({(hex(k[0]),hex(k[1])) for k in OB}));sheet(ims,6,"t10.png")

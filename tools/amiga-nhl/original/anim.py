from gfx import *
B=0x5b1c
def anims():
    r=[];o=2
    while B+o<0x76b0:
        a=B+o;d=[W(a+2*i) for i in range(8)];fl=W(a+16)
        if min(d)<0x12 or max(d)>0x400:break
        dirs=[];e=0
        for x in d:
            q=a+x;s=[]
            if W(q)==0x12 and W(q+2)<0x100 and x==max(d) and x>0x12:dirs.append([]);continue   # unused direction, runs into the next record
            while 1:
                f,t=W(q),SW(q+2);s.append((f,abs(t)));q+=4
                if t<0 or len(s)>80:break
            dirs.append(s);e=max(e,q)
        r.append((o,fl,dirs,d));o=e-B
    return r,o
if __name__=="__main__":
    a,e=anims();print(len(a),"end %x"%(B+e))
    use=set()
    for o,fl,dirs,d in a:
        use|={f&0x7ff for s in dirs for f,_ in s};print(hex(o),hex(fl),"dirs",len(set(d)),"len",sorted({len(s) for s in dirs}),[f"{f:x}/{t}" for f,t in dirs[0]][:8]) if o>0xf00 else 0
    print("frames used",len(use),"max",max(use))

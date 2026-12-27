import sys,subprocess,os
from scr import *
w=sys.argv[1];n="pq"+w.split("@")[0]+w.split("@")[1];subprocess.run(["./ht",w,"1500","-",sys.argv[2] if len(sys.argv)>2 else ",".join(["8x50,40x25"]*20),"god","plain","cap:cap/%s:1"%n],capture_output=True);L=load(n);prev=None;A=[];G=[];hi=0
s8=lambda v:v-256 if v>127 else v
for t,e in enumerate(L):
    m=e["m"]
    if m[0x60]!=3:prev=None;continue
    hi=max(hi,m[0x70]|m[0x71]<<8);now={}
    for i in range(24):
        o=m[0x300+i*32:0x320+i*32]
        if o[0] and not o[1]&1:now[i]=(o[0],o[0xd]+256*s8(o[0x13]),o[0xb])
    if prev is not None:
        for i,v in now.items():
            if (i not in prev or prev[i][0]!=v[0]) and -32<v[1]<288:A.append((v[0],v[1],v[2]))
        for i,v in prev.items():
            if i not in now and -32<v[1]<288:G.append((v[0],v[1],v[2]))
    prev=now
print(w,"camera to",hi,"\n  appear",A[:20],"\n  vanish",G[:20]);os.remove("cap/"+n)

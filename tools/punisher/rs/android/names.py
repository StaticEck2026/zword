# names.py LIBRARY undefined|needs: what a library takes from others
import sys,struct
d=open(sys.argv[1],'rb').read(); sh=struct.unpack_from('<Q',d,40)[0]; n=struct.unpack_from('<H',d,60)[0]
S=[struct.unpack_from('<IIQQQQIIQQ',d,sh+64*i) for i in range(n)]
st=lambda o,a:d[o+a:d.index(b'\0',o+a)].decode()
for s in S:
    if s[1]==11 and sys.argv[2]=='undefined':
        o=S[s[6]][4]
        for k in range(1,s[5]//24):
            a,i,_,x,_,_=struct.unpack_from('<IBBHQQ',d,s[4]+24*k)
            if x==0 and i>>4!=0 and (i>>4==1 or sys.argv[2:]==['undefined','weak']): print(st(o,a))
    if s[1]==6 and sys.argv[2]=='needs':
        o=S[s[6]][4]
        for k in range(s[5]//16):
            t,v=struct.unpack_from('<QQ',d,s[4]+16*k)
            if t==1: print('needs',st(o,v))

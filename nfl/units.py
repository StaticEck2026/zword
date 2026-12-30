# splits NFL.EXE into its parts: root, 11 overlays, the added part (X). Segments are relative to load segment 0.
import struct
d=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/orig/NFL.EXE','rb').read();B=0x2a00
U={}
nrel,relo=struct.unpack_from('<H',d,6)[0],struct.unpack_from('<H',d,0x18)[0]
root=d[B:B+104144]
U[0]=dict(name='root',seg=0,end=0x196d,img=root,rel=[struct.unpack_from('<HH',d,relo+4*i) for i in range(nrel)],parent=None)
T=B+0x18b40
for n in range(12):
    f4,f6,s,e,nm,pos,hi=struct.unpack_from('<7H',d,T+16*n+4)
    if f4==0xffff:break
    base=(pos|hi<<16)*16; k=(f6+3)//4*16
    U[n+1]=dict(name='ov%d'%(n+1),seg=s,end=e,img=d[base+k:base+k+(e-s)*16],rel=[struct.unpack_from('<HH',d,base+4*i) for i in range(f6)],parent=f4&0x3fff,flag=f4,pos=base)
if __name__=='__main__':
    for n,u in U.items():
        print(n,u['name'],'%04x-%04x'%(u['seg'],u['end']),len(u['img']),(u['end']-u['seg'])*16,'parent',u['parent'],hex(u.get('flag',0)),'rel',len(u['rel']),hex(u.get('pos',0)),u['rel'][:3])

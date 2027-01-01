import re,struct
from ref import unref
b=open('rom/r.z64','rb').read()
for m in re.finditer(b'OVLN',b):
    i=m.start();c,a,e=struct.unpack('>III',b[i+4:i+16])
    try:o,k=unref(b,i+16)
    except Exception as x:print(hex(i),hex(c),hex(a),hex(e),'ERR',x);continue
    open('ovl_%x.bin'%i,'wb').write(o);print('at',hex(i),'size field',hex(c),'load',hex(a),'word',hex(e),'packed',hex(k),'->',hex(len(o)),'end',hex(a+len(o)),'jr ra',o.count(b'\x03\xe0\x00\x08'),'next',hex(i+16+k))

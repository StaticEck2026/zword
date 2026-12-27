# addresses in the game's data that look like routines but are not translated
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open("parts.py").read())
def T(b,n):return [h4(b+4*i) for i in range(n)]
for nm,b,n in(("states",0x18d7c,110),("d2 table",0x11af4,12)):
    t=T(b,n);k=next((i for i,v in enumerate(t) if not(inC(v) and v%2==0)),n);print(nm,k,"entries; not translated:",[(i,hex(v)) for i,v in enumerate(t[:k]) if v not in ins or v not in E])
C=[]
for a in range(0x300,len(R)-3,2):
    if 0x1ad90<=a<0xf600e or a in ins or any(a-k in ins and ins[a-k][0]>k for k in(2,4,6,8)):continue
    t=h4(a)
    if inC(t) and t%2==0 and t not in ins:C.append((hex(a),hex(t)))
print(len(C),C[60:])

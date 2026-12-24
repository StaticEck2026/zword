from lz import *;import os,collections
os.makedirs("raw",exist_ok=True)
bad=0
for nm,c,s,ds in E:
    try: r=lzw(s,ds,1,256,2,0) if c else s
    except ValueError as e: r=b""
    if len(r)!=ds: bad+=1;print("BAD",nm,len(r),ds)
    open("raw/"+nm,"wb").write(r)
print("bad",bad)

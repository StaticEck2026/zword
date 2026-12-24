import pickle,json,subprocess,collections,concurrent.futures as cf,sys,time
from d import s,B
G=bytearray(open("../nhl/rom/nhl94.bin","rb").read()[:0x200])
img=bytearray(0x180000);img[:0x200]=G;img[4:8]=(0x1000c4).to_bytes(4,"big");img[B:B+len(s.p)]=s.p
img[0x1a4:0x1a8]=(len(img)-1).to_bytes(4,"big");open("w/swos_image.bin","wb").write(img)
F=sorted(x for x in s.subs if x in s.ins)
def z(*a):return subprocess.run(["./zw",*a,"--store","store"],capture_output=True,text=True)
N=int(sys.argv[1]) if len(sys.argv)>1 else None
r=z("firmware","select","w/swos_image.bin",*sum((["--entry",hex(x)] for x in F[:N]),[]))
if r.returncode:print(r.stderr[:500]);sys.exit()
i=json.loads(r.stdout)["binary_id"]
def dd(x):
    r=z("decompile",i,hex(x),"--assume-entry")
    try:j=json.loads(r.stdout);return x,j["decompilation"]["status"],j.get("partial_reasons"),j["decompilation"].get("unmodeled_instructions"),j["pseudocode"]
    except Exception as e:return x,"error",[r.stderr[:200]],None,""
t=time.time()
with cf.ThreadPoolExecutor(3) as p:O=list(p.map(dd,F[:N]))
pickle.dump(O,open("w/dec.pkl","wb"))
print(time.time()-t,len(O),collections.Counter(o[1] for o in O));c=collections.Counter(str(x)[:140] for o in O if o[1]!="complete" for x in (o[2] or []));print(*c.most_common(12),sep="\n")
if N:print(O[N//2][4][:1500])

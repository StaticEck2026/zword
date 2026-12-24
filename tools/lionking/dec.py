import os,json,subprocess,pickle,collections,concurrent.futures as cf,time
I=json.load(open("imp.json"))["binary_id"];F=sorted({int(l[4:-2],16) for l in open("code.asm") if l.startswith("sub_")})
def dd(x):
    try:
        r=subprocess.run([os.environ.get("ZWORD","zword"),"decompile",I,hex(x),"--store","st"],capture_output=True,text=True,timeout=60)
        j=json.loads(r.stdout);return x,j["decompilation"]["status"],j["decompilation"].get("unmodeled_instructions"),j["pseudocode"],j.get("complete_text")
    except Exception as e:return x,"error",str(e)[:100],"",None
t=time.time()
with cf.ThreadPoolExecutor(3) as p:O=list(p.map(dd,F))
pickle.dump(O,open("dec.pkl","wb"));print(time.time()-t,collections.Counter((o[1],o[4]) for o in O))

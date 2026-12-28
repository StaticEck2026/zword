import subprocess,os,sys,collections
from concurrent.futures import ThreadPoolExecutor as T
# passes and shots in numbers: slick.py BINARY
B=sys.argv[1]
def run(q):
    e=dict(os.environ,SLICK="1");e.update({"K":q[1:]} if q[0]=="k" else {"BOT":"4" if q[0]=="f" else "2","SHIFT":q[1:]})
    if len(q)>3:e["TWO"]="1"
    return subprocess.run([B,"426x240","tr/z","0:S 700:","16000"],env=e,stdout=subprocess.PIPE,text=True).stdout
R=[]
with T(4) as t:
    for o in t.map(run,"k7 k11 k23 k31 k107 k109 k113 k127 c1 c2 f1 f2 f3 f4".split()):R+=[l.split() for l in o.splitlines() if l[:2]=="s "]
for name,ok in(("pass",lambda r:r[5]=="1"),("shot",lambda r:r[5]=="2" and int(r[7])>7),("first time",lambda r:r[5]=="2" and int(r[7])<8)):
    q=[r for r in R if ok(r)];c=collections.Counter(r[-1] for r in q);n=max(1,len(q))
    print(name,len(q),{k:"%d%%"%(100*v/n) for k,v in c.items()},"wait",sum(int(r[7]) for r in q)/n,"flew",round(sum(int(r[9]) for r in q)/n,1),"v",round(sum(float(r[11]) for r in q)/n,2))

import json,glob
A=[]
for f in glob.glob("ws_*.json"):
  for a,s,c in json.load(open(f)):
    hurt=c.get("161",[])+c.get("170",[])
    for h in c.get("178",[]):
        if 1300<h<1650 and not any(h-125<x<h+60 for x in hurt):A.append(dict(z=sum(h-60<x<h+60 for x in c["178"]),h=h,i=h-75,r="boss:5",s=s,seed=a,a=len([x for x in c.get("160",[]) if h-75<x<h+45])))
A.sort(key=lambda q:-q["z"]);print(len(A),[(q["z"],q["h"],q["seed"],q["a"]) for q in A]);json.dump(A[:6],open("best_b5.json","w"))

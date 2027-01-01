import random,sys
seed,end,step,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; random.seed(seed)
ev=[]
for n in range(300,1000,100): ev+=["%d b0 1000"%n,"%d b0 0"%(n+6)]
for n in range(1100,end,24):
    if n%120<24: ev+=["%d x0 %d"%(n,random.choice((-80,0,80))),"%d y0 %d"%(n,random.choice((-80,0,80)))]
    ev+=["%d b0 %s"%(n,random.choice(("8000","4000","0","0","0","2000"))),"%d b0 0"%(n+8)]
for n in range(1150,end,step): ev+=["%d shot"%n]
ev+=["%d end"%end]
open(out,'w').write("\n".join(ev))

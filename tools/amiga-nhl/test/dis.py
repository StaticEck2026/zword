import sys,pickle
ins,subs,refs,inl,calls=pickle.load(open("../../nhl/t4.pkl","rb"))
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
for x in sorted(ins):
    if a<=x<b:print(("\n" if x in subs else "")+"%x: %s %s"%(x,ins[x][1],ins[x][2]))

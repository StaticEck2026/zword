import pickle,sys
ins,subs,refs,inl,calls=pickle.load(open("t4.pkl","rb"))
def show(a,b):
    p=a
    for x in sorted(k for k in ins if a<=k<b):
        if x!=p:print("   ---- %x"%p,"inline" if p in inl else "")
        if x in refs:print("%x: ; from %s"%(x," ".join("%x"%r for r in list(refs[x])[:8])))
        print("  %06x %-8s %s"%(x,ins[x][1],ins[x][2]));p=x+ins[x][0]
if __name__=="__main__":
    for q in sys.argv[1:]:a,b=q.split("-");show(int(a,16),int(b,16));print("=======")

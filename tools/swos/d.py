import pickle,sys,re
from tr import Prog,B
import __main__;__main__.Prog=Prog
s=pickle.load(open((sys.argv[3] if len(sys.argv)>3 else "SWOS2")+".pkl","rb"))
def lis(a,e):
    while a in s.own and s.own[a]!=a:a+=1
    while a<e:
        if a in s.ins:
            d=s.ins[a];print("%s%x  %s %s"%("\n" if a in s.subs else "",a,d[1],d[2]));a+=d[0]
        else:
            b=a
            while b<e and b not in s.own:b+=1
            print("%x  data %d: %s"%(a,b-a,s.p[a-B:min(b,a+48)-B].hex()));a=b
if __name__=="__main__":lis(int(sys.argv[1],16),int(sys.argv[2],16))

# small language for scripts: python3 ev.py "S S S w200 D A shot" -> file; each key press takes 30 beats
import sys
K=dict(A='8000',B='4000',Z='2000',S='1000',L='20',R='10',U='800',D='400',LF='200',RT='100',CU='8',CD='4',CL='2',CR='1')
def make(t,n=300,gap=30):
    o=[]
    for w in t.split():
        if w[0]=='w' and w[1:].isdigit(): n+=int(w[1:])
        elif w=='shot': o.append('%d shot'%n); n+=2
        elif w[0]=='x' or w[0]=='y': o.append('%d %s0 %s'%(n,w[0],w[1:])); 
        elif w[0]=='/': o+=['%d b0 %s'%(n,K[w[1:]])]
        elif w in K: o+=['%d b0 %s'%(n,K[w]),'%d b0 0'%(n+6)]; n+=gap
        else: raise SystemExit(w)
    return '\n'.join(o+['%d end'%n])
if __name__=='__main__': open(sys.argv[2],'w').write(make(sys.argv[1]))

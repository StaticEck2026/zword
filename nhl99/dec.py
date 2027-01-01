import re,sys,glob
T="".join(open(f).read() for f in sorted(glob.glob('rs/game/src/gen/[abm]0*.rs')))
def body(n):
    i=T.index('pub fn %s(c'%n); j=T.find('\npub fn',i+5); return T[i:j if j>0 else None]
def nice(s): 
    s=re.sub(r'\.wrapping_add\(([^()]*(?:\([^()]*\))*[^()]*)\)',r'+\1',s); s=s.replace('c.r[','r[')
    return re.sub(r';(?=\S)',';\n',s)
if __name__=="__main__":
    for n in sys.argv[1:]: print(nice(body(n)))

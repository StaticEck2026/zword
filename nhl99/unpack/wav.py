# all sound banks -> wav
import sys,os,subprocess,wave,concurrent.futures as cf; sys.path.insert(0,'un')
from bank import *
I=lambda b:int.from_bytes(b,'big')
def one(p):
    n=os.path.basename(p)[:-4]; d,S=bank(p); q='open/sounds/'+n; os.makedirs(q,exist_ok=True); L=[]; done={}; R={}; rows=[]; st=set()
    for i,lay in S:
        for j,a in enumerate(lay):
            o,k,rate=I(a[0x88]),I(a[0x85]),I(a.get(0x84,b'')) or 22050; nm='%s_%03d'%(n,i)+('_%d'%j if j else '')
            c='' if a.get(0x83)==b'\x09' else ' pcm' if 0x83 in a else ' '+a[0x8f].hex()
            if (o,k) in done: rows.append((nm,done[o,k])); continue
            done[o,k]=nm; R[nm]=(rate,k); L.append('%s %d %d%s'%(nm,o,k,c)); rows.append((nm,nm))
            if a.get(0x82)==b'\x02': st.add(nm); L.append('%s %d %d %s'%(nm+'_r',o+(k+15)//16*9,k,a[0x90].hex()))
    r=subprocess.run(['rs/target/release/talk','rom/r.z64',p,q],input='\n'.join(L),capture_output=True,text=True); ends={x.split()[0]:int(x.split()[2]) for x in r.stdout.splitlines()}
    sec=0
    for nm,(rate,k) in R.items():
        b=open('%s/%s.raw'%(q,nm),'rb').read(); two=nm in st; b=b''.join(b[i:i+2]+x[i:i+2] for x in [open('%s/%s_r.raw'%(q,nm),'rb').read()] for i in range(0,len(b),2)) if two else b; w=wave.open('%s/%s.wav'%(q,nm),'wb'); w.setnchannels(2 if two else 1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b); w.close(); os.remove('%s/%s.raw'%(q,nm)); sec+=k/rate; two and os.remove('%s/%s_r.raw'%(q,nm))
    # does the speech end where the next one starts?
    sp=sorted((int(x.split()[1]),ends[x.split()[0]]) for x in L if x.split()[0] in ends); off=[b[0]-a[1] for a,b in zip(sp,sp[1:])]
    return '%s: %d sounds, %.0f s, gaps %s..%s, %s'%(n,len(R),sec,min(off,default='-'),max(off,default='-'),r.stderr[-120:])
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as x: print(*x.map(one,sorted(glob.glob('un/files/*.bnk'))),sep='\n')

# plays the organ pieces and menu songs with the game's own instruments -> wav
import sys,glob,os,wave,numpy as np; sys.path.insert(0,'un')
import midi; from bank import *
I=lambda b:int.from_bytes(b,'big'); R=22050
def smp(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768,w.getframerate()
def instr(n):
    d,S=bank('un/files/%s.bnk'%n); seen={}; out={}
    for i,lay in S:
        for j,a in enumerate(lay):
            k=(a[0x88],a[0x85]); nm='%s_%03d'%(n,i)+('_%d'%j if j else ''); seen.setdefault(k,nm); x,r=smp('open/sounds/%s/%s.wav'%(n,seen[k])); lp=a.get(0x8d)
            out.setdefault(i,[]).append(dict(x=x,r=r,root=I(a.get(0x07,b'\x3c')),vol=I(a.get(0x06,b'\x64'))/100,pan=I(a[0x0c])/127 if 0x0c in a else .5,loop=(I(lp[:4]),I(lp[4:8])) if lp else None))
    return out
def play(E,t,ins,drum,tail=.4):
    N=int((t/100+tail+2)*R); o=np.zeros((N,2)); prog={}; on={}; cc={}
    notes=[]
    for a,e in E:
        c=e[0]&15; k=e[0]>>4
        if k==12: prog[c]=e[1]
        elif k==11 and e[1]==7: cc[c]=e[2]/127
        elif k==9 and e[2]: on.setdefault((c,e[1]),[]).append((a,e[2],prog.get(c,0)))
        elif k in(8,9) and on.get((c,e[1])): a0,v,p=on[c,e[1]].pop(0); notes.append((a0,a,e[1],v,p,cc.get(c,1)))
    for a0,a1,n,v,p,cv in notes:
        for q in ins.get(n if drum else p,[]):
            f=q['r']/R*(1 if drum else 2**((n-q['root'])/12)); L=int((a1-a0)/100*R)+(0 if drum else int(.05*R)); pos=np.arange(max(L,1))*f; x=q['x']
            if q['loop'] and q['loop'][1]>q['loop'][0]: s,z=q['loop']; pos=np.where(pos>z,s+np.mod(pos-s,z-s+1),pos); 
            ok=pos<len(x)-1; pos=pos[ok]; i=pos.astype(int); i=np.minimum(i,len(x)-2); y=x[i]*(1-(pos-i))+x[i+1]*(pos-i)
            if len(y)==0: continue
            y=y*v/127*q['vol']*cv*(.5 if drum else .25); m=min(len(y),int(.05*R) if not drum else 60); y[-m:]*=np.linspace(1,0,m); b=int(a0/100*R); o[b:b+len(y),0]+=y*(1-q['pan'])*1.6; o[b:b+len(y),1]+=y*q['pan']*1.6
    z=np.abs(o).max(1); z=np.nonzero(z>1e-4)[0]; return o[:z[-1]+R//5] if len(z) else o[:1]
if __name__=="__main__":
    org=instr('organn64'); log=[]
    for f in sorted(glob.glob('un/files/*.eam')):
        n=os.path.basename(f)[:-4]; E,t,_=midi.parse(open(f,'rb').read()); m=n.startswith('menu'); o=play(E,t,instr(n) if m else org,m); pk=np.abs(o).max(); o=o/max(pk,.95)*.95
        w=wave.open('open/music/%s.wav'%n,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((o*32767).astype('<i2').tobytes()); w.close(); log.append('%s %.0fs %.2f'%(n,len(o)/R,pk))
    print(' | '.join(log))

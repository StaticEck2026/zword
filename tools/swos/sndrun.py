import sys,os,json,struct
from snd import *
from concurrent.futures import ProcessPoolExecutor
R=lambda f:open("un/sound/"+f,"rb").read()
B={"HERO":(R("HERO.SNG"),R("HERO.INS")),"MENU":(R("MENU.SNG"),R("MENU.INS")),"SFX":(R("SFX.SNG"),R("SFX.IN1")+R("SFX.IN2"))}
def job(a):
    bank,kind,n=a;p=Player(*B[bank]);out=[];seen={};end="limit";e=0.0
    if kind=="song":p.call(0x107454,d0=n)
    else:p.call(0x107450,d0=0,d1=n)
    lim=int((200 if kind=="song" else 20)*FPS);quiet=0;f0=None
    for f in range(lim):
        p.tick();n1=int(round((f+1)*SR/FPS))-int(round(f*SR/FPS));o=p.mix(n1);out.append(o)
        s=p.state()+bytes(str([(c["on"],c["b"] if c["on"] else 0) for c in p.ch]),"ascii")
        quiet=quiet+1 if np.abs(o).max()<.004 else 0
        if quiet>100:end="ends";break
        if any(c['on'] and (c['b']!=c['lc'] or c['n']!=2*max(1,c['ln'])) and c['vol'] for c in p.ch):continue
        if s in seen:end="loops";f0=seen[s];break
        seen[s]=f
    o=np.concatenate(out,1);d=o.shape[1]/SR
    if end=="ends":
        z=np.nonzero(np.abs(o).max(0)>.002)[0];o=o[:,:(z[-1]+SR//10 if len(z) else 1)]
    x=stereo(o) if kind=="song" else o[0]
    pk=float(np.abs(x).max()) if x.size else 0
    os.makedirs("w/snd",exist_ok=True);nm="w/snd/%s_%s_%02d.wav"%(bank,kind,n)
    if pk>.003:save(nm,x if kind=="song" else x*.9)
    return bank,kind,n,round(o.shape[1]/SR,2),end,f0 and round(f0/FPS,2),round(pk,3),sorted(p.used)
if __name__=="__main__":
    J=[(b,"song",i) for b in B for i in range(struct.unpack(">I",B[b][0][8+4+len0:8+8+len0])[0]//4 if 0 else {"HERO":5,"MENU":1,"SFX":13}[b])]
    if sys.argv[1]=="fx":J=[("SFX","fx",i) for i in range(1,69)]
    with ProcessPoolExecutor(4 if sys.argv[1]=="fx" else 3) as ex:r=list(ex.map(job,J))
    json.dump(r,open("w/snd_%s.json"%sys.argv[1],"w"));
    for q in r:print(*q)

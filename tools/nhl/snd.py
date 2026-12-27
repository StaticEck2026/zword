import sys,subprocess,os,numpy as np
from scipy.io import wavfile
from scipy.signal import stft
def load(p):
    r,x=wavfile.read(p);x=x.astype(float)
    if x.ndim==1:x=np.c_[x,x]
    return r,x
def spec(x):
    f,t,Z=stft(x,44100,nperseg=2048,noverlap=1024);P=np.abs(Z)**2
    e=np.geomspace(60,12000,41);return np.array([P[(f>=a)&(f<b)].sum(0)+1e-9 for a,b in zip(e,e[1:])])
def trim(x):
    m=np.abs(x).max(1);i=np.flatnonzero(m>max(60,m.max()*.02));return x[i[0]:i[-1]+1] if len(i) else x[:0]
from scipy.signal import butter,sosfilt,fftconvolve
HP=butter(2,40,"high",fs=44100,output="sos")
def env(x,h=441):
    n=len(x)//h;return np.sqrt((x[:n*h].sum(1).reshape(n,h)**2).mean(1))
def one(i,keep=False):
    p="../nhl/snd/r/%d/s.wav"%i
    if not os.path.exists(p):return None
    r,a=load(p);a=sosfilt(HP,a,axis=0)
    n=min(int(len(a)/44100*60)+60,1800);o="out/q%d.wav"%i
    subprocess.run(["rs/target/release/bench","rom.bin",str(n)],env={**os.environ,"SOUND":str(i),"WAV":o});_,b=load(o)
    if not keep:os.remove(o)
    b=sosfilt(HP,b,axis=0)
    if np.abs(b).max()<20:return i,len(a)/44100,0,0 if np.abs(a[44100:]).max()<200 else 99,0,0,0
    h=int(np.flatnonzero(np.abs(b).max(1)>20)[-1])+2000;b=b[:h]
    B=np.sqrt(spec(b[:44100*6].sum(1)));best=None
    for k0 in range(int(.38*44100),int(.80*44100),512):
        q=a[k0:k0+min(len(b),44100*6)]
        if len(q)<2048:break
        A=np.sqrt(spec(q.sum(1)));n=min(A.shape[1],B.shape[1]);x=(A[:,:n]*B[:,:n]).sum()/np.sqrt((A[:,:n]**2).sum()*(B[:,:n]**2).sum())
        if best is None or x>best[0]:best=(x,k0)
    k=best[1];a=a[k:k+len(b)];n=min(len(a),len(b),44100*25);a=a[:n];b=b[:n]
    cc=(a.sum(1)*b.sum(1)).sum()/np.sqrt((a.sum(1)**2).sum()*(b.sum(1)**2).sum()+1)
    A=spec(a.sum(1));B=spec(b.sum(1));g=np.sqrt(A.sum()/B.sum());B=B*g*g;fl=A.max()*1e-5
    d=np.abs(10*np.log10((A+fl)/(B+fl)));w=np.sqrt(np.maximum(A,B))
    return i,k/44100,n/44100,(d*w).sum()/w.sum(),np.corrcoef(np.sqrt(A.sum(0)),np.sqrt(B.sum(0)))[0,1],g,cc
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor
    ids=[int(x) for x in sys.argv[1:]] or range(123)
    R=[r for r in ThreadPoolExecutor(4).map(one,ids) if r]
    for r in sorted(R,key=lambda r:-r[3]):print("%d: at %.2f %.1fs diff %.1f shape %.2f gain %.2f wave %.2f"%r,end="; ")
    print("\nmedian diff",np.median([r[3] for r in R if r[1]]),"gain",np.median([r[5] for r in R if r[1]]))

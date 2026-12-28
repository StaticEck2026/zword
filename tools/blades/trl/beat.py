import numpy as np
for t in "25 29 2d 31 35 39 3f 43 47 4b".split():
    x=np.fromfile("trl/t/%s.f32"%t,"<f4");n=len(x)//800;S=abs(np.fft.rfft(x[:n*800].reshape(n,800)*np.hanning(800)))[:,1:200];S=np.log(1+S)
    o=np.maximum(0,np.diff(S,axis=0,prepend=S[:1])).sum(1);a=np.flatnonzero(np.sqrt((x[:n*800].reshape(n,800)**2).mean(1))>.01);b,e=a[a>31][0],a[-1]
    z=o[b:e]-o[b:e].mean();c=np.correlate(z,z,"full")[len(z)-1:];c/=c[0]
    p=[i for i in range(10,min(1300,len(c)-1)) if c[i]>c[i-1] and c[i]>=c[i+1] and c[i]>.35];p=sorted(p,key=lambda i:-c[i])[:10]
    f=np.fft.rfftfreq(4800,1/48000);notes=[]
    print(t,"from",b,"to",e,"period",[(i,round(float(c[i]),2)) for i in p])

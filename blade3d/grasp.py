"""The open gloves of Tripo's men closed round the shaft, which runs across the hand at x .078, z .029 of its own frame."""
from gear import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
CX,CZ=.078,.029
YAW=dict(a=0.,b=-9.,c=0.)
def close(v,f,k,ring_of,log=None):
    "v: one glove, as a left one"
    Q=H(v)*.90;A=ring_of(f,len(v));x=Q[:,0]
    # what hangs together beyond the knuckles: fingers here, the thumb there
    far=x>.101;e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);e=e[far[e].all(1)];n,c=connected_components(coo_matrix((np.ones(len(e)),e.T),(len(v),)*2));s=np.bincount(c[far],minlength=n);big=[i for i in np.argsort(-s) if s[i]>120];z=[Q[c==i,2].mean() for i in big];th=big[int(np.argmax(z))]
    T=c==th;F_=far&~T;m=F_&(x<.15);ym=np.median(Q[m,1]);edge=np.quantile(Q[m,1],.985);gx=np.linspace(.01,.10,13);cen=(abs(Q[:,1]-ym)<.045)&~T
    zp=np.array([np.quantile(Q[cen&(abs(x-q)<.012),2],.95) for q in gx]);under=Q[:,2]-np.interp(x,gx,zp)                       # how far below the palm
    y=Q[:,1];T=T|(x>.050)&(x<=.101)&((under>.010)&(y>ym+.02)|(y>edge+.012)&(under>-.02));fix=~T&(F_|(x<.004)|(y<ym+.025)|(x>.03)&(y<edge-.004)&(under<-.004));w=T.astype(float)
    for _ in range(300):w=w+(A@w-w)*.9;w[T]=1;w[fix]=0
    w=w*w*(3-2*w)
    # straight ahead, in the middle
    hand=~T&(x>.03);a=radians(YAW[k])*1.;r=step(-.01,.06,x);ca,sa=np.cos(a*r),np.sin(a*r);Q=np.c_[Q[:,0]*ca-Q[:,1]*sa,Q[:,0]*sa+Q[:,1]*ca,Q[:,2]];x=Q[:,0];m=hand&(w<.05)&(x>.05);y0=(np.quantile(Q[m,1],.01)+np.quantile(Q[m,1],.99))/2;half=(np.quantile(Q[m,1],.99)-np.quantile(Q[m,1],.01))/2
    Q[:,1]-=step(-.05,.04,x)*(y0+.004);Q[:,1]*=1-(1-.063/half)*step(-.02,.05,x)
    # the line down the middle of palm and fingers
    g=np.linspace(-.02,x[m].max(),40);hw=.011;lo=[];hi=[]
    for q in g:
        i=(w<.05)&(abs(x-q)<hw)&(abs(Q[:,1])<.055);lo.append(np.quantile(Q[i,2],.03) if i.sum()>8 else lo[-1]);hi.append(np.quantile(Q[i,2],.97) if i.sum()>8 else hi[-1])
    from scipy.ndimage import gaussian_filter1d as G_;lo=G_(np.array(lo),1.6);hi=G_(np.array(hi),1.6);mid=(lo+hi)/2;zc=np.interp(x,g,mid);inn=np.interp(x,g,np.maximum(.008,hi-mid));out=np.interp(x,g,np.maximum(.008,mid-lo))
    t=Q[:,2]-zc;IN,OUT=.0175,.0250;R=.0140+IN;u=step(.010,.055,x);t=np.where(t>0,t*(1-u*(1-IN/np.maximum(inn,IN))),t*(1-u*(1-np.minimum(1,np.interp(x,[.02,.085],[.046,OUT])/out))));base=zc*(1-u)+(CZ-R)*u
    s=np.maximum(0,x-CX);ph=s/R*.93;ph=ph-.13*np.sin(ph*3.);rho=np.maximum(R-t,.0137)
    bent=np.where((x>CX)[:,None],np.c_[CX+rho*np.sin(ph),Q[:,1]*(1-.05*np.minimum(1,ph/3)),CZ-rho*np.cos(ph)],np.c_[x,Q[:,1],base+t])
    # the thumb: laid beside the first finger and over its end
    P=Q[T];tip=P[P[:,0]>np.quantile(P[:,0],.93)].mean(0);root=P[P[:,0]<np.quantile(P[:,0],.10)].mean(0);root=root-(tip-root)*.55;B=V(.016,.052,.008);E_=V(.094,.044,.074)
    fr=lambda d:(lambda d,s:np.stack([d,s,np.cross(d,s)],1))(*(lambda d:(d,unit(Y-d*(Y@d))))(unit(d)));L0,L1=np.linalg.norm(tip-root),np.linalg.norm(E_-B);R_=fr(E_-B)@np.diag([L1/L0,.86,.86])@fr(tip-root).T;thumb=(Q-root)@R_.T+B
    W=w[:,None];o=bent*(1-W)+thumb*W
    for _ in range(25):q=A@o;b=((w>.01)&(w<.995))[:,None];o=np.where(b,o+(q-o)*.5,o)
    return wr+o@Mh

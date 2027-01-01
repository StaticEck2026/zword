"""python keep.py   -> app/player_g.bin and its three pictures   The goalkeeper Tripo made, put right and made fit for the game, at three finenesses."""
import keepfit
from keepfit import *
import keepfit as kf
GEAR=("pad","blocker","trapper","head");WG=dict(jersey=10500,pants=3800,pad=10500,blocker=1700,trapper=4200,head=12500);KC={6:"skin",7:"helmet",8:"cage"}
CL=dict(jersey="jersey",pants="pants",pad="pad2",blocker="pad2",trapper="pad2",head="helmet")
smooth=lambda v:v/np.linalg.norm(v,axis=1)[:,None]
def legframe(s):
    m=V(s,1,1);return (th*m),unit(td*m),unit(np.cross(td*m,X*1.)),None
def thigh(p):
    "the trousers behind the pads, where Tripo left a hole: a full leg inside them, led on over the knee into the pad"
    out=[]
    for s in(1,-1):
        m=V(s,1,1);d=td*m;e1=unit(-Y-d*(-Y@d));e2=np.cross(d,e1);o=th*m;L_=np.linalg.norm(kn-th);g=(p.v[:,0]*s>0)&(p.w[:,[ix("thigh.L"),ix("thigh.R")]].sum(1)>.55)&(p.s==0);q=p.v[g]-o;h=q@d;cx=V(.02*s,0,0)*0;a=np.arctan2(q@e2,q@e1);r=np.hypot(q@e1,q@e2)
        hs=np.linspace(.13,h.max()-.004,15);n=36;Rt=np.full((len(hs),n),np.nan);b=((a/(2*pi)+.5)*n).astype(int)%n
        for i,z in enumerate(hs):
            k=abs(h-z)<.02
            for j in range(n):
                w=k&(b==j)
                if w.sum()>2:Rt[i,j]=np.quantile(r[w],.9)
        for i in range(len(hs)):
            k=~np.isnan(Rt[i])
            if k.sum()>8:Rt[i]=np.interp(np.arange(n),np.r_[np.flatnonzero(k)-n,np.flatnonzero(k),np.flatnonzero(k)+n],np.tile(Rt[i][k],3))
        gap=np.isnan(Rt);Rt=np.where(gap,np.nanmedian(Rt),Rt)
        for _ in range(4):Rt=Rt*.5+(np.roll(Rt,1,1)+np.roll(Rt,-1,1))*.25
        Rt-=.0035;ang=(np.arange(n)+.5)/n*2*pi-pi;rows=[o+z*d+Rt[i][:,None]*(np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2) for i,z in enumerate(hs)];W=[np.tile(np.eye(17)[ix("thigh."+"RL"[s>0])],(n,1))]*len(hs);last=Rt[-1]
        kn_=kn*m;dl=ld*m;f1=unit(-Y-dl*(-Y@dl));f2=np.cross(dl,f1)
        for i,t in enumerate((-.045,-.01,.03,.08,.15,.24)):
            u=step(-.06,.10,t);dr=unit(d*(1-u)+dl*u);g1=unit(-Y-dr*(-Y@dr));g2=np.cross(dr,g1);rr=last*(1-u)+.072*u;rows.append(kn_+dr*t+rr[:,None]*(np.cos(ang)[:,None]*g1+np.sin(ang)[:,None]*g2));w=np.zeros(17);k=step(-.07,.06,t);w[ix("thigh."+"RL"[s>0])]=1-k;w[ix("shin."+"RL"[s>0])]=k;W.append(np.tile(w,(n,1)))
        v=np.concatenate(rows);W=np.concatenate(W);f=np.array([x for r_ in range(len(rows)-1) for i in range(n) for x in((r_*n+i,r_*n+(i+1)%n,(r_+1)*n+(i+1)%n),(r_*n+i,(r_+1)*n+(i+1)%n,(r_+1)*n+i))])
        c_=v[f].mean(1);n_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);mid=np.repeat(np.array([r_.mean(0) for r_ in rows]),n,0)
        if ((n_*(v[f[:,0]]-mid[f[:,0]])).sum()<0):f=f[:,::-1]
        out.append((v,f,W))
    return out
def build():
    raw,T=stand();P={n:Cloth(d) for n,d in raw.items()}
    def plain(n,want):
        u=P[n].uv.mean(1);at=np.clip((u[:,1]*N_).astype(int),0,N_-1),np.clip((u[:,0]*N_).astype(int),0,N_-1);d=gaussian_filter(abs(T.astype(float)-np.array(want)).sum(2),5)[at];PLAIN[n]=u[np.argmin(d)]
    for n in("pad","trapper","blocker"):plain(n,(232,232,236))
    med=lambda n:np.median(T[np.clip((P[n].uv.mean(1)[:,1]*N_).astype(int),0,N_-1),np.clip((P[n].uv.mean(1)[:,0]*N_).astype(int),0,N_-1)],0)
    plain("pants",med("pants"));plain("jersey",med("jersey"))
    P["head"].c=raw["head"]["c"];j,p,pa,bl,tr,hd=(P[n] for n in("jersey","pants","pad","blocker","trapper","head"))
    hem=max((r for r in j.rims() if j.v[r,2].mean()<1.1),key=len);print("  hem off a clean line",round(j.even(hem,Z,2)*1000,1),"mm");lo=j.v[hem,2].min()
    # trousers under the sweater
    zs=np.arange(.82,1.13,.015);body=lambda c:np.flatnonzero((c.v[:,2]>zs[0])&(c.v[:,2]<zs[-1])&(c.w[:,5:11].sum(1)<.5));Tj=table(j.v[body(j)],zs,pick=min);g=~np.isnan(Tj).any(1);Tj=np.where(np.isnan(Tj),9,Tj);b=np.flatnonzero(p.v[:,2]>lo-.02);v=p.v[b];lim=look_up(Tj,v,zs)-.014-.014*step(lo+.01,lo+.05,v[:,2]);r=np.hypot(v[:,0],v[:,1]);cut_=np.minimum(r,np.where(v[:,2]>lo+.004,lim,r));p.v[b,:2]=v[:,:2]/r[:,None]*cut_[:,None]
    o_=j.w[:,5:11].sum(1)<.3;kd=cKDTree(j.v[o_]);_,i_=kd.query(p.v[b],6);wj=j.w[o_][i_].mean(1);e=step(lo-.005,lo+.045,p.v[b,2])[:,None];p.w[b]=p.w[b]*(1-e)+wj*e
    # the back of the pads ends above the skates
    for s in(1,-1):
        m=V(s,1,1);g=pa.v[:,0]*s>0;q=(pa.v[g]*m-gd.an)@gd.LEG.T;h=q[:,2];back=step(-.10,-.03,q[:,1]);q[:,2]=h+back*RISE*(1-step(-.12,.30,h));pa.v[g]=(gd.an+q@gd.LEG)*m
    for r in j.rims():
        c=j.t[r].mean(0)
        if c[2]>1.45 and abs(c[0])<.1:j.lip(r,[(lambda q:inward(q,Z,.005),None),(lambda q:inward(q,Z,.006)-Z*.03,None)])
        elif abs(c[0])>.5:m=V(np.sign(c[0]),1,1);j.lip(r,[(lambda q:narrow(q,fd*m,.96)+fd*m*.030,None),(lambda q:narrow(q,fd*m,.74)+fd*m*.045,None)]) if len(r)>40 else j.fill(r)
        elif c[2]<1.2:j.lip(r,[(lambda q:inward(q,Z,.007)+Z*.001,None),(lambda q:inward(q,Z,.011)+Z*.045,None)])
        else:j.fill(r)
    for r in p.rims():
        c=p.v[r].mean(0)
        if c[2]>.85 and abs(c[0])<.05:p.lip(r,[(lambda q:inward(q,Z,.010)+Z*.05,None)])
        else:                                                                                             # the cut round the pads, turned in on the leg behind it
            m=V(np.sign(c[0]),1,1);A_=th*m;u_=td*m
            def into(q,by):h_=np.outer((q-A_)@u_,u_);rr=q-A_-h_;return q-rr/np.linalg.norm(rr,axis=1)[:,None]*by
            p.lip(r,[(lambda q:into(q,.006),None),(lambda q:into(q,.022),None)])
    for c_ in(pa,bl,tr):
        for r in c_.rims():
            if c_ is pa and len(r)>60 and c_.v[r,2].mean()>.35:                                       # the opening where the leg goes in: turned in, and closed deep inside
                c_.lip(r,[(lambda q:narrow(q,ld*V(np.sign(q[0,0]),1,1),.94)+ld*V(np.sign(q[0,0]),1,1)*.02,None),(lambda q:narrow(q,ld*V(np.sign(q[0,0]),1,1),.86)+ld*V(np.sign(q[0,0]),1,1)*.13,None)]);c_.fill(c_.rims()[0] if 0 else np.arange(len(c_.v)-len(r),len(c_.v)))
            elif c_ is tr and len(r)>60:c_.lip(r,[(lambda q:narrow(q,fd,.90)+fd*.006,None),(lambda q:narrow(q,fd,.66)+fd*.014,None)]);c_.fill(np.arange(len(c_.v)-len(r),len(c_.v)))
            else:c_.fill(r)
    for n,c_ in(("pad",pa),("trapper",tr),("blocker",bl),("pants",p),("jersey",j)):                    # what is turned in, and the last row before it, is plain: next to it in the picture lies something else
        e=np.zeros(len(c_.v),bool);e[[i for r in c_.hold for i in r]]=1;g=(c_.s[c_.f].max(1)>0)|e[c_.f].any(1)&(n!="jersey")
        if n=="jersey":g&=abs(c_.t[c_.f].mean(1)[:,0])>.5
        c_.uv[g]=PLAIN[n]
    for r in hd.rims():
        n0=len(hd.v)
        if hd.v[r,2].mean()<1.66 and len(r)>60:hd.lip(r,[(lambda q:narrow(q,Z,.84)-Z*.012+Y*.004,None),(lambda q:narrow(q,Z,.62)-Z*.040+Y*.010,lambda w:(lambda q:(q.__setitem__((slice(None),ix("chest")),1),q)[1])(np.zeros_like(w)))]);hd.c=np.r_[hd.c,np.full(len(hd.v)-n0,6)];g=hd.s[hd.f].max(1)>0;u=hd.uv[~g][(hd.c[hd.f[~g]]==6).all(1)&(abs(hd.t[hd.f[~g]].mean(1)-V(0,-.04,1.585))<V(.05,.04,.02)).all(1)].mean(1);hd.uv[g]=u[len(u)//2]
        else:hd.fill(r);hd.c=np.r_[hd.c,hd.c[r[:1]]]
    return P,T
RISE=.085
PLAIN={}
def sharpen_(P):
    for n,(k,it) in dict(jersey=(1.0,22),pants=(.8,16),pad=(.35,8),blocker=(.3,8),trapper=(.35,8),head=(.12,5)).items():
        c=P[n];A=c.A();s=soften(c.v,A,it);d=c.v-s;Ns_=cloth.normals(soften(c.v,A,3),c.f.tolist());d=Ns_*np.clip((d*Ns_).sum(1),-.007,.007)[:,None];free=np.ones(len(c.v))
        for r in c.rims():free[r]=0
        free[c.s>0]=0
        for r in c.hold:free[r]=0
        keep=free.copy();free=soften(free,A,4)**1.5*keep
        if n=="head":free*=c.c!=8
        c.v=c.v+d*(k*free)[:,None];Nr=cloth.normals(c.v,c.f.tolist());c.hollow=((soften(c.v,A,9)-c.v)*Nr).sum(1);e=c.v+(c.v-soften(c.v,A,6))*.6*free[:,None];c.fine=cloth.normals(e,c.f.tolist());c.n=cloth.normals(soften(c.v,A,4 if n in("jersey","pants") else 2),c.f.tolist())
        if n=="head":g8=cloth.normals(soften(c.v,A,7),c.f.tolist());m7=(c.c==7)&(np.linalg.norm(g8,axis=1)>.5);c.fine=np.where(m7[:,None],cloth.normals(soften(c.v,A,5),c.f.tolist()),c.fine);c.n=np.where((c.c==8)[:,None],Nr,np.where(m7[:,None],g8,c.n));c.hollow=np.where(c.c==8,0,c.hollow)
        bad=np.linalg.norm(c.n,axis=1)<.5;c.n[bad]=Nr[bad]
        tn=cloth.normals(c.t,c.f.tolist());c.tn=tn
def blur(x,at,g,own=None):
    "softened in the picture, from his own spots only"
    a=np.zeros(N_*N_);b=np.zeros(N_*N_);a[at]=x;b[at]=1;a=gaussian_filter(a.reshape(N_,N_),g);b=gaussian_filter(b.reshape(N_,N_),g);return (a/np.maximum(b,1e-6)).ravel()[at]
line=lambda d,w:np.exp(-(d/w)**2)
def normal_(d):F=d["P"].f[d["real"]][d["own"]];n=np.einsum("ni,nij->nj",d["bw"],d["P"].tn[F]);return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def leather(d,allow,plain,k=1.,H=None):
    "white leather with the team's colours where they belong; plain: no marks at all"
    rd=step(.40,.60,blur((d["red"]>.5)*1.*allow,d["at"],1.6));bl=step(.40,.60,blur((d["blue"]*(d["red"]<.5)*(d["white"]<.5)>.5)*1.*allow,d["at"],1.6))*(1-rd);M=np.zeros((len(rd),4));M[:,2]=rd;M[:,0]=bl;M[:,1]=1-rd-bl
    wref=np.quantile(d["lum"][(d["white"]>.8)],.6);a=np.ones(len(rd));w=(M[:,1]>.5)&allow&~plain;a[w]=np.clip(d["lum"][w]/wref,.35,1.1)**.7
    for c in(0,2):
        g=(M[:,c]>.5)&~plain
        if g.sum()>50:a[g]=np.clip(d["lum"][g]/np.median(d["lum"][g]),.45,1.5)**.5
    a=np.where(~allow&~plain,np.clip(d["lum"]/wref,.35,1.1)**.7,a);a=np.where((~allow)&(d["white"]<.35)&(M[:,1]>.5),1.,a);a=1-(1-a)*k;a=np.where(plain,1.,a);return M,(.5*a*d["cav"])[:,None]*np.ones(3),np.zeros(len(rd)) if H is None else H
def p_pad(d):
    t=d["t"];n=normal_(d);x=abs(t[:,0]);y,z=t[:,1],t[:,2];nx=n[:,0]*np.sign(t[:,0]);behind=y>np.interp(x,[.09,.31],[-.135,-.10])+.9*np.maximum(0,.30-z)*0
    inner=(nx<-.45)&(behind|(z<.30)&(y>-.10));under=n[:,2]<-.55;plain=(inner|under|(behind&(z<.69)&(n[:,1]>-.1)));yf=np.interp(z,[.16,.25,.30,.40,.60,.82],[-.20,-.115,-.09,-.11,-.15,-.165]);allow=(n[:,1]<-.05)&~plain&(nx>-.6)&(y<yf+.05)&(z<np.interp(x,[.09,.31],[.765,.805]));M,l,H=leather(d,allow,plain);return M,l,H
def p_block(d):
    t=d["t"];n=normal_(d);front=(n[:,1]<-.35)&(t[:,0]<-.632);low=(n[:,2]<-.5)&(t[:,0]<-.66);return leather(d,front|low&(t[:,1]<.06),~front&~low,.8)
WEB=(.836,1.487,.066,.047)
def p_trap(d):
    t=d["t"];n=normal_(d);x,y,z=t.T;cuff=(x<.672)&(n[:,1]<-.3)&(y<.0);thumb=(z<1.345)&(x>.68);allow=cuff|thumb;M,l,H=leather(d,allow,(x<.69)&~cuff,.5)
    a=radians(-12);u=(x-WEB[0])*cos(a)+(z-WEB[1])*sin(a);v=-(x-WEB[0])*sin(a)+(z-WEB[1])*cos(a);e=np.hypot(u/WEB[2],v/WEB[3]);face=abs(n[:,1])>.25;w=(e<1)&face;p=.0135;f=lambda q:abs((q/p+.5)%1-.5)*p
    s=np.minimum(f((u+v*1.25)/1.35),f((u-v*1.25)/1.35));st=step(.0026,.0018,s);h=np.where(w,st,1.);c=V(.44,.42,.385);hole=V(.030,.032,.038);l[w]=(c*(.72+.28*step(.0024,.0,s[w]))[:,None])*st[w][:,None]+hole*(1-st[w])[:,None];M[w]=(0,1,0,0);H[w]+=.0015*(st[w]-1)
    b=line(e-1.06,.055)*face;tie=(np.sin(np.arctan2(v/WEB[3],u/WEB[2])*26)>.1);l*=(1-.55*b*np.where(tie,.25,1))[:,None];return M,l,H
def p_head(d):
    c=d["P"].c[d["P"].f[d["real"]]][d["own"]];lab=np.where((c==8).all(1),8,np.where((c==6).all(1),6,7));t=d["t"];x,y,z=t.T;M=np.zeros((len(t),4));l=np.zeros((len(t),3));H=np.zeros(len(t));C=d["C"]
    q=lab==7;pr=(d["blue"]>.5)*1.;pr=step(.40,.60,blur(pr*q,d["at"],3.5));ref=np.quantile(d["lum"][q&(pr>.9)],.6);a=np.clip(d["lum"]/ref,.35,1.06)**.8;gr=np.clip(blur(d["lum"]*q,d["at"],7),.10,.62);M[q,0]=pr[q];l[q]=np.where((pr>.5)[:,None],.5*a[:,None],.5*gr[:,None]*V(1.,1.,1.02))[q]
    for s in(-1,1):b=q&(np.hypot(x-s*.0305,z-1.761)<.0135)&(y<-.08);M[b]=0;l[b]=.16
    l[q]*=d["cav"][q][:,None];g=lab==8;l[g]=.38
    q=lab==6
    from PIL import ImageFilter
    im=lin(np.asarray(Image.fromarray(TEX).filter(ImageFilter.MedianFilter(7))).reshape(-1,3)[d["at"]]/255.);eye=(abs(abs(x)-.033)<.019)&(abs(z-1.710)<.012);K=np.where((im.sum(1)>0)[:,None]&~eye[:,None],im,C);r,g_,b_=K.T
    sk=q&(r>g_*1.25)&(g_>b_*.95)&(r>.05);ms=np.median(K[sk],0);S_=step(.25,.75,blur(sk*1.,d["at"],1.2));M[q,3]=S_[q];o=K/ms*S_[:,None]+K/V(.47,.26,.18)*(1-S_)[:,None];deep=step(1.625,1.60,z)[:,None];S2=np.maximum(S_,deep[:,0]);M[q,3]=S2[q];o=o*(1-deep)+.72*V(1,.94,.92)*deep;l[q]=(np.clip(o,0,2.2)*.2*(1-.5*(1-d["cav"]))[:,None])[q];print("    skin",ms.round(3),"share",round(sk.sum()/q.sum(),2));return M,l,H
def row(p,li,q):
    ki=np.array([wear.KINDS.index(x) for x in p.k]);key,inv=np.unique(np.c_[p.t.ravel(),np.repeat(ki,3)],axis=0,return_inverse=True);vi=key[:,0];w=p.w[vi];b=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,b,1);ww/=ww.sum(1)[:,None];kd,A=li[p.name];ao=A[kd.query(p.v[vi],3)[1]].mean(1) if q else A[vi];ao=np.maximum(ao,{"jersey":.46,"pants":.34,"pad":.42,"blocker":.42,"trapper":.34,"head":.34,"Leg0":.5,"Leg1":.5}.get(p.name,0))
    if p.pr is not None:ao=ao*(1-.75*p.hid[vi])
    pr=np.where((key[:,1]==wear.KINDS.index("arm"))[:,None],p.pr[1][vi],p.pr[0][vi]) if p.pr is not None else np.full((len(vi),2),20.);pr=np.where((key[:,1]==wear.KINDS.index("cage"))[:,None],20.,pr)
    return p.v[vi],p.n[vi],p.uv[vi] if p.uv is not None else np.zeros((len(vi),2)),pr,np.c_[key[:,1]/48.,ao,ao*0,ao*0],b,ww,inv.ravel().reshape(-1,3)
if __name__=="__main__":
    import struct,crew
    t0=time.time();k="g";P,T=build();TEX=T;print("built",round(time.time()-t0,1));sharpen_(P);paint(k,P,T,list(P),dict(pad=p_pad,blocker=p_block,trapper=p_trap,head=p_head));print("painted",round(time.time()-t0,1),flush=True);W_.update(WG);L,K=levels(k,P);print("levels",round(time.time()-t0,1),flush=True)
    if "see" in sys.argv:
        from look import *
        g=[np.asarray(Image.open(f"app/player_g_{n}.png").convert("RGBA").resize((N_,N_),0)).astype(float)/255 for n in("look","kit")];kk=g[1];col=(V(.11,.31,.72)*kk[...,:1]+kk[...,1:2]+V(.83,.13,.23)*kk[...,2:3]+V(.86,.65,.52)*kk[...,3:]);col=np.where(kk.sum(2,keepdims=True)<.3,1,col)*g[0][...,:3]*2*.76*255
        Q=lambda n:(P[n].v[P[n].f],(col,P[n].uv),P[n].n[P[n].f]);w_=lambda n,az,el_,at,wd:look(Q(n)[0],Q(n)[1],az,el_,at,wd,(600,600),Q(n)[2],True);tc=P["trapper"].v.mean(0);bc=P["blocker"].v.mean(0);hc_=P["head"].v.mean(0)
        sheet([w_("trapper",a_,e_,tc,.45) for a_,e_ in((180,0),(-90,10),(0,0),(90,30))]+[w_("blocker",a_,e_,bc,.45) for a_,e_ in((-60,10),(120,10),(0,70))]+[w_("head",50,0,hc_-V(0,0,.03),.36)],4,"v/tripo/gk_s.png");sys.exit()
    bpy.ops.wm.read_factory_settings(use_empty=True);hard={p.name:p for p in gd.goalie(wear) if p.name in("Holder","Steel","Boot","Glove")};rows=[];li=None;leg=thigh(P["pants"])
    pu=P["pants"];cu=pu.uv[pu.s[pu.f].max(1)==0].mean(1);px=np.asarray(Image.open("app/player_g_look.png").convert("L")).astype(float);val=gaussian_filter(px,3)[np.clip((cu[:,1]*N_).astype(int),0,N_-1),np.clip((cu[:,0]*N_).astype(int),0,N_-1)];spot=cu[np.argmin(abs(val-np.median(val)))]
    for q in range(3):
        body_=[]
        for n,c in P.items():
            v,uv,_=K[n];i=L[n][q];u,j=np.unique(i,return_inverse=True);j=j.ravel().reshape(-1,3);vi=v[u];w=np.zeros((len(vi),18));w[:,:17]=c.w[vi];kd_=np.full(len(j),CL[n],object)
            if n=="head":a=c.c[vi][j];kd_[(a==6).all(1)]="skin";kd_[(a==8).all(1)]="cage"
            pt=wear.Part(n,c.v[vi],j,kd_,c.n[vi],w,uv[u]);pt.pr=(np.full((len(vi),2),9.),)*2
            if n=="jersey":pt.k,*pt.pr=prints(pt.v,j)
            pt.hid=c.s[vi];body_.append(pt)
        for n,p in hard.items():
            if q==2 and n=="Guard":continue
            for o in wear.form(p,(.8,.35,.12)[q]):
                if n=="Glove":o.k=np.where(o.k=="palm","glove",o.k)
                o.pr=None;body_.append(o)
        for side_,(v,f,w) in enumerate(leg):
            if q:                                                                                     # every other corner is enough further off
                n_=36;r_=len(v)//n_;keep_=[a*n_+b for a in(range(0,r_,2 if q==1 else 4)) for b in range(0,n_,2 if q==1 else 4)];m_=n_//(2 if q==1 else 4);rr=len(keep_)//m_;v,w=v[keep_],w[keep_];g_=np.array([x for a in range(rr-1) for b in range(m_) for x in((a*m_+b,a*m_+(b+1)%m_,(a+1)*m_+(b+1)%m_),(a*m_+b,(a+1)*m_+(b+1)%m_,(a+1)*m_+b))]);turn=f[0,1]>f[0,2] if 0 else None
                N0=np.cross(v[g_[:,1]]-v[g_[:,0]],v[g_[:,2]]-v[g_[:,0]]);mid=np.repeat(v.reshape(rr,m_,3).mean(1),m_,0);f=g_ if (N0*(v[g_[:,0]]-mid[g_[:,0]])).sum()>0 else g_[:,::-1]
            o=wear.Part("Leg",v,f,np.full(len(f),"pants",object),cloth.normals(v,f.tolist()),np.c_[w,np.zeros(len(w))],np.tile(spot,(len(v),1)));o.pr=(np.full((len(v),2),9.),)*2;o.hid=np.zeros(len(v));o.name="Leg"+str(side_);body_.append(o)
        v,f,c=sticks.keeper(q<2);o=wear.loose("Stick",v,f,c,["stick"])[0];o.pr=None;body_.append(o)
        if li is None:li=wear.light(body_);print("light",round(time.time()-t0,1),flush=True)
        rows.append([row(p,li,q) for p in body_])
        print("  ",{p.name:len(p.t) for p in body_})
    open("app/player_g.bin","wb").write(pack(rows));print("done",round(time.time()-t0,1))


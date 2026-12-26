"""Composites plates, fire, sparks and smoke, then grades.  python comp.py PLATES SIM OUTDIR SHOT start end [step]"""
import sys,os,numpy as np,cv2
from numba import njit,prange
import layout as L, exrio
W,H=L.W,L.H
@njit(fastmath=True,parallel=True,cache=True)
def march(T,S,org,dx,pos,r,u,f,fpx,W,H,depth,x0,x1,y0,y1,seed,gain,smk,out,tr):
    nz,ny,nx=T.shape; hi=np.array([org[0]+nx*dx,org[1]+ny*dx,org[2]+nz*dx])
    for py in prange(y0,y1):
        for px in range(x0,x1):
            a=(px+.5-W/2)/fpx;b=(H/2-py-.5)/fpx
            d0=f[0]+a*r[0]+b*u[0];d1=f[1]+a*r[1]+b*u[1];d2=f[2]+a*r[2]+b*u[2]          # z-depth parametrised
            t0=0.;t1=float(depth[py,px]); 
            for k in range(3):
                d=(d0,d1,d2)[k]
                if abs(d)<1e-9: continue
                p=(org[k]-pos[k])/d;q=(hi[k]-pos[k])/d
                if p>q: p,q=q,p
                t0=max(t0,p);t1=min(t1,q)
            if t1<=t0: continue
            ln=np.sqrt(d0*d0+d1*d1+d2*d2); st=dx*.75/ln
            h=np.sin(px*12.9898+py*78.233+seed)*43758.5453; t=t0+st*(h-np.floor(h)); R=0.;G=0.;B=0.;tau=1.
            while t<t1:
                X=(pos[0]+d0*t-org[0])/dx-.5;Y=(pos[1]+d1*t-org[1])/dx-.5;Z=(pos[2]+d2*t-org[2])/dx-.5
                if X>0 and Y>0 and Z>0 and X<nx-1 and Y<ny-1 and Z<nz-1:
                    i=int(X);j=int(Y);l=int(Z);a_=X-i;b_=Y-j;c_=Z-l
                    w0=(1-c_)*(1-b_);w1=(1-c_)*b_;w2=c_*(1-b_);w3=c_*b_
                    v=w0*((1-a_)*T[l,j,i]+a_*T[l,j,i+1])+w1*((1-a_)*T[l,j+1,i]+a_*T[l,j+1,i+1])+w2*((1-a_)*T[l+1,j,i]+a_*T[l+1,j,i+1])+w3*((1-a_)*T[l+1,j+1,i]+a_*T[l+1,j+1,i+1])
                    s=w0*((1-a_)*S[l,j,i]+a_*S[l,j,i+1])+w1*((1-a_)*S[l,j+1,i]+a_*S[l,j+1,i+1])+w2*((1-a_)*S[l+1,j,i]+a_*S[l+1,j,i+1])+w3*((1-a_)*S[l+1,j+1,i]+a_*S[l+1,j+1,i+1])
                    if v>.03:
                        q=min(max((v-.03)/.22,0.),1.);q=q*q*(3-2*q); core=min(max((v-.55)/.4,0.),1.); e=q*(1-.80*core)*gain
                        m=min(max((v-.05)/.50,0.),1.)
                        R+=tau*e*st*ln;G+=tau*e*st*ln*(.115+.255*m);B+=tau*e*st*ln*(.006+.062*m)
                        tau*=np.exp(-e*st*ln*.035)
                    if s>.002:
                        ab=s*smk*st*ln; zz=pos[2]+d2*t-org[2]; g=np.exp(-zz/(.33*nz*dx))
                        R+=tau*ab*(.55*g+.010);G+=tau*ab*(.20*g+.013);B+=tau*ab*(.06*g+.022); tau*=np.exp(-ab)
                t+=st
            out[py,px,0]=R;out[py,px,1]=G;out[py,px,2]=B;tr[py,px]=tau
@njit(fastmath=True,parallel=True,cache=True)
def warpmap(depth,p0,r0,u0,f0,k0,W0,H0,p1,r1,u1,f1,k1,W,H,mx,my):
    """Backward depth warp: where in the plate does each output pixel come from."""
    for y in prange(H):
        for x in range(W):
            sx=(x+.5-W/2)*k0/k1+W0/2;sy=(y+.5-H/2)*k0/k1+H0/2
            for it in range(6):
                i=min(max(int(sx),0),W0-1);j=min(max(int(sy),0),H0-1);z=min(depth[j,i],400.);a=(sx-W0/2)/k0;b=(H0/2-sy)/k0
                q0=p0[0]+z*(f0[0]+a*r0[0]+b*u0[0])-p1[0];q1=p0[1]+z*(f0[1]+a*r0[1]+b*u0[1])-p1[1];q2=p0[2]+z*(f0[2]+a*r0[2]+b*u0[2])-p1[2]
                zz=max(q0*f1[0]+q1*f1[1]+q2*f1[2],1e-3);X=W/2+k1*(q0*r1[0]+q1*r1[1]+q2*r1[2])/zz;Y=H/2-k1*(q0*u1[0]+q1*u1[1]+q2*u1[2])/zz
                sx+=(x+.5-X)*.9*k0/k1;sy+=(y+.5-Y)*.9*k0/k1
            mx[y,x]=sx-.5;my[y,x]=sy-.5
rs=np.random.default_rng(77)
def tile(n,sig,seed):
    q=np.random.default_rng(seed).normal(size=(n,n)); k=np.fft.fftfreq(n)*2*np.pi; q=np.fft.ifft2(np.fft.fft2(q)*np.exp(-.5*(k[:,None]**2+k**2)*sig**2)).real; return (q/q.std()).astype('f4')
NT=[tile(512,s,i) for i,s in enumerate((40,20,10,5,2.5))]
FBM=sum(n*a for n,a in zip(NT,(.5,.28,.16,.09,.05)))
def samp(tex,x,y): x,y=np.broadcast_arrays(x,y); return cv2.remap(tex,np.mod(x,512).astype('f4'),np.mod(y,512).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
YY,XX=np.mgrid[0:H,0:W].astype('f4')

def flame2d(bx,by,ppc,h,wd,t,seed,lean=0.,blue=1.):
    """Laminar match flame: hollow teardrop with a blue foot. bx,by = foot in px, ppc = px per unit, h/wd in units."""
    h*=1+.07*L.flick(t,seed,.8); o=np.zeros((H,W,3),'f4'); x0,x1=int(max(bx-ppc*h,0)),int(min(bx+ppc*h,W)); y0,y1=int(max(by-ppc*h*1.12,0)),int(min(by+ppc*h*.25,H))
    if x1<=x0 or y1<=y0: return o
    x,y=XX[y0:y1,x0:x1],YY[y0:y1,x0:x1]; v=(by-y)/(ppc*h)
    n=samp(NT[1],x/ppc*60/h+seed*91,y/ppc*60/h+t*330)*.55+samp(NT[2],x/ppc*70/h+seed*31,y/ppc*60/h+t*430)*.25
    vv=np.clip(v,0,1); u=(x-bx)/ppc-lean*vv**1.7*h-.050*h*n*vv**1.5-.055*h*L.flick(t,seed+3,.55)*vv**2
    s=np.clip((v+.10)/1.10,0,1); w=wd*2.05*s**.55*(1-s)**.80+1e-4; q=np.clip(1-(u/w)**2,0,1); ch=np.sqrt(q)
    body=ch**1.5*L.ss(.03,.42,v)*(1-.55*L.ss(.62,1.,v)); dark=1-.55*np.exp(-((u/(wd*.42))**2)-((v-.13)/.15)**2)
    I=body*dark; hot=np.clip(ch*1.15-.15,0,1)*L.ss(.10,.5,v)
    o[y0:y1,x0:x1,0]=I*3.4;o[y0:y1,x0:x1,1]=I*(.95+.85*hot);o[y0:y1,x0:x1,2]=I*(.13+.42*hot)
    rim=np.exp(-((q-.10)/.16)**2)*(q>0)*np.exp(-((v-.03)/.13)**2)*blue+.25*ch*np.exp(-((v+.01)/.09)**2)*blue
    o[y0:y1,x0:x1]+=rim[...,None]*np.array([.035,.12,.34],'f4'); return o
def bloom(im):
    o=np.zeros_like(im); g=im
    for i,a in enumerate((.030,.030,.026,.022,.020,.016)):
        g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.6),(max(g.shape[1]//2,2),max(g.shape[0]//2,2)),interpolation=cv2.INTER_AREA); b=g
        o+=a*cv2.resize(cv2.GaussianBlur(b,(0,0),1.5),(W,H),interpolation=cv2.INTER_CUBIC)
    return im*.92+np.maximum(o,0)
GR=[np.random.default_rng(i).normal(size=(H,W)).astype('f4') for i in range(5)]
VIG=(1-.42*(((XX/W-.5)*1.25)**2+((YY/H-.5)*1.0)**2)*1.7)[...,None]
def grade(im,f,expo=1.):
    im=np.asarray(im,'f4')
    im=bloom(im*expo)*VIG; lum=im.max(-1,keepdims=True); im=im+np.maximum(lum-1.6,0)*np.array([0,.050,.022],'f4')
    c=np.clip(im*(2.51*im+.03)/(im*(2.43*im+.59)+.14),0,1)**(1/2.2)
    g=c.mean(-1,keepdims=True); c=c+(1-g)**3*np.array([-.004,.002,.010],'f4')                   # cool shadows
    n=cv2.GaussianBlur(np.roll(GR[f%5],(f*37%H,f*71%W),(0,1)),(0,0),.7)[...,None]; c=c+n*.016*(1-.6*g); return np.clip(c,0,1)
def fine(T,S,org,dx):
    """Crop to the flame and double the grid with smooth interpolation for close views."""
    from scipy.ndimage import zoom,gaussian_filter
    m=T>.02; k=[]
    for a in range(3):
        q=np.where(m.any(tuple(b for b in range(3) if b!=a)))[0]; k.append((max(int(q[0])-4,0),min(int(q[-1])+5,T.shape[a])) if len(q) else (0,8))
    c=tuple(slice(*q) for q in k); f=lambda q:zoom(gaussian_filter(q[c],.7),2,order=1,grid_mode=True,mode='nearest'); f2=lambda q:np.maximum(gaussian_filter(f(q),1.0),0).astype('f4')
    return f2(T),f2(S),org+np.array([k[2][0],k[1][0],k[0][0]])*dx,dx/2
class Sparks:
    """Ballistic glowing particles. spawn(f) -> list of (pos,vel,life,size); wind and curl keep embers alive."""
    def __init__(s,F,spawn,g,drag,turb,k,floor=None,sub=4,seed=1,warm=0):
        r=np.random.default_rng(seed); P=np.zeros((0,3));V=np.zeros((0,3));A=np.zeros(0);LF=np.zeros(0);Z=np.zeros(0);ph=np.zeros(0); s.seg={}
        for f in range(-warm,F):
            out=[]
            for q in range(sub):
                p,v,l,z=spawn(f+q/sub,r,sub)
                P=np.concatenate([P,p]);V=np.concatenate([V,v]);A=np.concatenate([A,np.zeros(len(p))]);LF=np.concatenate([LF,l]);Z=np.concatenate([Z,z]);ph=np.concatenate([ph,r.uniform(0,6.28,len(p))])
                dt=1/L.FPS/sub; t=f/L.FPS; a=turb*np.stack([np.sin(P[:,2]*k+t*3+ph)+.6*np.sin(P[:,1]*k*2.1+t*5),np.cos(P[:,2]*k*1.2+t*2.6+ph*1.3),.4*np.sin(P[:,0]*k*1.7+t*4+ph)],1)
                Q=P.copy(); V+=dt*(a-drag*V+np.array([0,0,g])); P=P+dt*V; A=A+dt
                if floor is not None: h=P[:,2]<floor; P[h,2]=floor; V[h,2]*=-.4; V[h,:2]*=.6
                out.append((Q,P.copy(),A/LF,Z.copy(),ph.copy())); m=A<LF; P,V,A,LF,Z,ph=P[m],V[m],A[m],LF[m],Z[m],ph[m]
            if f>=0: s.seg[f]=out
    def draw(s,f,cam,depth=None,gain=1.,unit=1.,blurpx=.7):
        im=np.zeros((H,W,3),'f4'); wide=np.zeros((H,W,3),'f4')
        for Q,P,a,Z,ph in s.seg.get(f,[])[2:]:                       # half-frame shutter
            x0,y0,z0=cam.project(Q);x1,y1,z1=cam.project(P)
            for i in range(len(P)):
                if a[i]>=1 or z1[i]<.05 or not(-20<x1[i]<W+20 and -20<y1[i]<H+20): continue
                if depth is not None and 0<=int(y1[i])<H and 0<=int(x1[i])<W and depth[int(y1[i]),int(x1[i])]<z1[i]-.01: continue
                px=Z[i]*cam.fpx/z1[i]; h=1-a[i]; tw=.75+.25*np.sin(ph[i]*9+f*1.9+ph[i]); ln=np.hypot(x1[i]-x0[i],y1[i]-y0[i])
                e=gain*tw*h**.8*min(1,a[i]*12)*min(px,1.)**1.2/max(1,ln/3/max(px,1))**.6; c=(e*4.2,e*(.35+1.35*h*h),e*(.02+.42*h**4)); th=max(1,int(round(px)))
                cv2.line(im,(int(x0[i]*16),int(y0[i]*16)),(int(x1[i]*16),int(y1[i]*16)),c,th,cv2.LINE_AA,4) if th<3 else cv2.line(wide,(int(x0[i]*16),int(y0[i]*16)),(int(x1[i]*16),int(y1[i]*16)),c,th,cv2.LINE_AA,4)
        return cv2.GaussianBlur(im,(0,0),blurpx)*1.5+cv2.GaussianBlur(wide,(0,0),1.6)

class Shot:
    def __init__(s,pl,sim,name):
        s.n=name; s.pl=pl; s.sim=sim; g=globals()
        rd=lambda n:exrio.read(f'{pl}/{n}.exr')
        s.rd=rd
        if name=='A':
            def sp(f,r,sub):
                P=[];V=[];l=[];z=[]
                hd,d=L.match_pose(f); 
                n=r.poisson((14 if L.STRIKE0+1<f<L.STRIKE1 else 0)/sub*1.6)+r.poisson(max(0,30*np.exp(-(f-L.IGN)/3.))*(f>=L.IGN)/sub*1.5)
                c=hd+[-.05,-.1,-.12]
                for _ in range(n):
                    a=r.uniform(-.6,3.5); q=abs(r.normal(0,1))+.25; P.append(c+r.normal(0,.03,3)); 
                    V.append(np.array([-np.cos(a)*7*q*(1 if f<L.IGN else .8)-(3 if f<L.IGN else 0),r.normal(0,4),abs(np.sin(a))*8*q+1])); l.append(r.uniform(.12,.55)); z.append(r.uniform(.006,.018))
                return np.array(P).reshape(-1,3),np.array(V).reshape(-1,3),np.array(l),np.array(z)
            s.sp=Sparks(L.SHOTS['A'],sp,-38,1.2,6,2.,floor=.01,seed=4); s.len=L.SHOTS['A']; return
        s.cam0={'B':L.CAMB0,'C':L.CAMC0,'D':L.CAMD0}[name].plate(); d=rd(f'{name}_depth'); 
        if isinstance(d,dict): d=next(v for k,v in d.items() if k.upper().endswith('Z') or 'Depth' in k)
        d=np.where(d>1e5,1e3,d).astype('f4'); s.depth=cv2.medianBlur(d,3) if d.ndim==2 else d[...,0]
        rd=lambda n:cv2.resize(np.minimum(np.maximum(exrio.read(f'{pl}/{n}.exr'),0),400),(s.cam0.w,s.cam0.h),interpolation=cv2.INTER_CUBIC).clip(0)
        s.meta=dict(np.load(f'{sim}/{"tinder" if name=="B" else "camp"}_meta.npz')); lm=s.meta['lum']; q=lm[:,0]/np.percentile(lm[:,0],90); s.lum=q; s.lx=lm[:,1]
        if name=='B':
            s.P={k:rd(f'B_{k}') for k in('match','left','right','moon','match_char','left_char','right_char')}
            c=s.cam0; yy,xx=np.mgrid[0:c.h,0:c.w].astype('f4'); a=(xx+.5-c.w/2)/c.fpx; b=(c.h/2-yy-.5)/c.fpx
            Pw=c.pos+s.depth[...,None]*(c.f+a[...,None]*c.r+b[...,None]*c.u); r=np.linalg.norm((Pw-L.IGNP)*[1,1,1.3],axis=-1)
            nz=samp(FBM,(Pw[...,0]*3000).astype('f4'),(Pw[...,1]*3000+Pw[...,2]*2100).astype('f4')); fi=s.P['match'].mean(-1); fi=fi/(cv2.GaussianBlur(fi,(0,0),25)+1e-4)
            s.r=(r*(1+.16*nz)).astype('f4'); Rn=np.hypot(Pw[...,0],Pw[...,1]); p0,d0=L.match_B(L.TOUCH); q=Pw-p0; al=q@d0; far=np.linalg.norm(q-al[...,None]*d0,axis=-1)>.0042
            s.nest=cv2.GaussianBlur(((Rn<.165)&(Pw[...,2]<.024+.060*np.clip(1-(Rn/.13)**2,0,1))&(far|(al<0))).astype('f4'),(0,0),.8); s.fib=np.clip(fi,0,3).astype('f4'); s.nz=nz
            def sp(f,r,sub):
                g=max(0,(f-L.TOUCH)/74); n=r.poisson((.0+3.0*g+(5 if L.TOUCH<f<L.TOUCH+4 else 0))/sub); rr=.01+.09*g; a=r.uniform(0,6.28,n); q=rr*np.sqrt(r.uniform(0,1,n))
                return np.stack([L.IGNP[0]*(1-g)+q*np.cos(a),L.IGNP[1]*(1-g)+q*np.sin(a),np.full(n,.07)],1),np.stack([r.normal(0,.10,n),r.normal(0,.10,n),r.uniform(.15,.6,n)],1),r.uniform(.4,1.3,n),r.uniform(.00012,.00034,n)
            s.sp=Sparks(L.SHOTS['B'],sp,.5,.8,1.6,28.,seed=6)
        else:
            s.P={k:rd(f'{name}_{k}') for k in('low','left','right','moon','ember')}; off=0 if name=='C' else L.SHOTS['C']; s.off=off
            def sp(f,r,sub):
                ff=f+off; burst=14*np.exp(-((ff-30)/5.)**2)+16*np.exp(-((ff-112)/6.)**2)+18*np.exp(-((ff-178)/7.)**2); n=r.poisson((2.4+.7*burst)/sub); a=r.uniform(0,6.28,n); q=.22*np.sqrt(r.uniform(0,1,n))
                return np.stack([q*np.cos(a),q*np.sin(a),r.uniform(.08,.6,n)],1),np.stack([r.normal(0,.28,n),r.normal(0,.28,n),r.uniform(.8,2.3,n)],1),r.uniform(.7,3.4,n),r.uniform(.0008,.0022,n)*(.40 if name=='C' else 1)
            s.sp=Sparks(L.SHOTS[name],sp,.85,.75,2.0,3.2,seed=8+off,warm=50)
            c=s.cam0; yy,xx=np.mgrid[0:c.h,0:c.w].astype('f4'); a=(xx+.5-c.w/2)/c.fpx; b=(c.h/2-yy-.5)/c.fpx; Pw=c.pos+s.depth[...,None]*(c.f+a[...,None]*c.r+b[...,None]*c.u)
            fall=cv2.GaussianBlur((1+(6. if name=='D' else 2.)*L.ss(.5,2.6,np.linalg.norm(Pw-[0,0,.3],axis=-1))).astype('f4'),(0,0),2)[...,None]   # bounce-light cheat: lifts the camp, not the logs
            for k in('low','left','right'): s.P[k]=s.P[k]*fall
            if name=='D':
                r=np.random.default_rng(21); n=1500; s.st=np.stack([r.uniform(-1.1,1.1,n),r.uniform(-.05,.8,n)],1); s.sm=r.pareto(1.6,n)*.10+.03; s.sc=np.stack([1+r.normal(0,.12,n),np.ones(n),1+r.normal(.08,.15,n)],1)
        s.len=L.SHOTS[name]
    def plateA(s,f):
        ok=lambda i:os.path.exists(f'{s.pl}/A_{i:04d}.exr')
        if ok(f): return s.rd(f'A_{f:04d}')
        a=next(i for i in range(f,-1,-1) if ok(i)); b=next(i for i in range(f,L.SHOTS['A']) if ok(i)); t=(f-a)/(b-a)
        return s.rd(f'A_{a:04d}')*(1-t)+s.rd(f'A_{b:04d}')*t
    def warp(s,cam,t,hz=None):
        c=s.cam0; mx=np.empty((H,W),'f4');my=np.empty((H,W),'f4'); dd=s.depth
        if not hasattr(s,'ds'): s.ds=(1/cv2.GaussianBlur(1/np.minimum(dd,400),(0,0),{'B':60,'C':55,'D':110}[s.n])).astype('f4')   # smooth disparity: parallax without tearing
        warpmap(s.ds,c.pos,c.r,c.u,c.f,c.fpx,c.w,c.h,cam.pos,cam.r,cam.u,cam.f,cam.fpx,W,H,mx,my); s.m=(mx,my)
        z=cv2.remap(dd,mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        if hz is not None: mx=(mx+hz[0]).astype('f4');my=(my+hz[1]).astype('f4')
        return lambda im:cv2.remap(im.astype('f4'),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),z
    def haze(s,cam,base,wd,ht,t,amp):
        x,y,_=cam.project(base); k=cam.fpx/_; v=(y-YY)/(ht*k); u=(XX-x)/(wd*k*(1+.6*np.clip(v,0,1))); m=np.exp(-u*u*2)*L.ss(.0,.2,v)*(1-L.ss(.6,1.25,v))*amp
        return ((samp(NT[3],XX*.6,YY*.5+t*420)*m).astype('f4'),(samp(NT[3],XX*.6+200,YY*.5+t*420)*m).astype('f4'))
    def fire(s,im,cam,z,name,i,gain,smk):
        d=np.load(f'{s.sim}/{name}_{i:04d}.npz'); T=d['T'].astype('f4');S_=d['S'].astype('f4'); dx=float(s.meta['dx']); org=s.meta['org'].astype('f8')
        if name=='match': T,S_,org,dx=fine(T,S_,org,dx)
        if name=='tinder':
            n=T.shape; zz=(org[2]+(np.arange(n[0])+.5)*dx)[:,None,None]; R=np.hypot(*np.meshgrid(org[0]+(np.arange(n[2])+.5)*dx,org[1]+(np.arange(n[1])+.5)*dx))[None]
            T=(T*L.ss(.0,.024,zz-(.006+.050*np.clip(1-(R/.115)**2,0,1)))).astype('f4'); T,S_,org,dx=fine(T,S_,org,dx)   # flames thin out toward their foot
        o=np.zeros((H,W,3),'f4');tr=np.ones((H,W),'f4')
        march(T,S_,org,dx,cam.pos,cam.r,cam.u,cam.f,cam.fpx,W,H,z,0,W,0,H,float(i%7),gain,smk,o,tr)
        o=cv2.GaussianBlur(o,(0,0),.8)
        if name=='match': o*=s.foot; tr=tr*np.exp(-.35*o[...,0])
        return im*tr[...,None]+o
    def frame(s,f):
        t=f/L.FPS; f=int(f)
        if s.n=='A':
            im=np.maximum(cv2.resize(s.plateA(f),(W,H),interpolation=cv2.INTER_CUBIC),0); cam=L.cam_A(f); I,fl,st=L.flame_A(f); hd,d=L.match_pose(f); x,y,z=cam.project(hd); k=cam.fpx/z; prev,_=L.match_pose(f-5); vel=(hd-prev)[0]/5
            g=f-L.IGN
            if g>=0:
                if not hasattr(s,'meta'): s.meta=dict(np.load(f'{s.sim}/match_meta.npz'))
                s.foot=(1-.72*(1-fl)*np.exp(-((XX-x-.04*k)/k/.26)**2-((YY-y)/k/.20)**2))[...,None].astype('f4')      # dark zone round the wick
                im=s.fire(im,cam,np.full((H,W),1e3,'f4'),'match',g,8.5,.10)
                im+=np.exp(-(np.hypot(XX-x,YY-y)/k/.30)**2)[...,None]*np.array([6,4.0,1.9],'f4')*fl**2       # white-hot chemistry at the head
                q=hd+d*.10; x2,y2,_=cam.project(q); im+=(np.exp(-((XX-x2)/k/.24)**2-((YY-y2)/k/.15)**2)*st*(1-fl))[...,None]*np.array([.010,.045,.16],'f4')   # blue foot
            im+=s.sp.draw(f,cam,None,1.5)
            # smoke from the strike, lit by the flame then left to the cool rim light
            if f>=L.IGN:
                a=(f-L.IGN); v=(y-YY)/k; u=(XX-x)/k; sw=.35*np.sin(v*1.3-t*2.2)*np.clip(v,0,3)*.35; dn=samp(FBM,(u-sw)*95+40,v*70+t*150)*.5+.5; w=.25+.36*np.clip(v,0,5)
                m=np.exp(-((u-sw)/w)**2)*L.ss(.2,1.2,v)*(1-L.ss(a*.10,a*.10+1.6,v))*np.clip(dn,0,1)*(1-L.ss(30,85,a)); im+=m[...,None]*np.array([.20,.135,.10],'f4')*(.3+.9*fl)+m[...,None]*np.array([.02,.028,.045],'f4')
            return grade(im,f,1.0*L.ss(0,10,f))
        if s.n=='B':
            cam=L.shot_cam('B',f); g=f-L.TOUCH; hz=s.haze(cam,[0,-.02,.07],.07,.30,t,3.*L.ss(0,40,g)) ; wp,z=s.warp(cam,t,hz); p,d=L.match_B(f); mi=.115*(1+.10*L.flick(t,1)); lit=s.P['moon']*.35
            if g<6:
                q=cv2.resize(s.rd(f'Bm_{min(f,L.TOUCH-1):04d}'),(s.cam0.w,s.cam0.h),interpolation=cv2.INTER_CUBIC); a=L.ss(0,6,g); mt=q*(1-a)+s.P['match']*a
            else: mt=s.P['match']
            lit=lit+0
            if g>=0:
                G=g/74.; rb=.003+.150*G**1.25; e=s.r-rb; burnt=np.clip(-e/.006+.2,0,1)*s.nest; b3=burnt[...,None]; lu=s.lum[min(g,len(s.lum)-1)]
                fl=.5+.5*lu; k1=.085*lu*(1+.22*L.flick(t,2)); k2=.085*lu*(1+.22*L.flick(t,5))
                im=lit+mt*mi*(1-.5*G)*(1-b3)+s.P['match_char']*mi*b3+(s.P['left']*(1-b3)+s.P['left_char']*b3)*k1+(s.P['right']*(1-b3)+s.P['right_char']*b3)*k2
                gl=np.exp(-((e+.002)/.0042)**2)*s.fib*.95+np.clip(-e/.01,0,1)*np.clip(s.fib-1.0,0,1.2)*np.clip(.45+.6*samp(FBM,s.nz*90+100+t*14,s.r*2500),0,1)*np.exp(np.minimum(e,0)/.06)*.55
                im=im+(gl*s.nest*L.ss(0,6,g))[...,None]*np.array([1.9,.42,.035],'f4')
            else: im=lit+mt*mi
            im=np.maximum(wp(im),0); x,y,zz=cam.project(p+[0,0,.0]); k=cam.fpx/zz*.0125
            if g>=0: im=s.fire(im,cam,z,'tinder',min(g,73),42.,.8)
            im+=flame2d(x,y,k,1.55+.1*0,.30,t+9,2,lean=.10-.35*(1-L.ss(0,28,f))*L.ss(0,3,f+3),blue=.8)*(1-.75*L.ss(20,55,g))*.8
            im+=s.sp.draw(f,cam,z,2.0); return grade(im,f,1.0)
        i=f+s.off; cam=L.shot_cam(s.n,f); hz=s.haze(cam,[0,0,.5],.38,1.7,t,3.2 if s.n=='C' else 1.6); wp,z=s.warp(cam,t,hz); T=i/L.FPS; lu=.55+.45*s.lum[i]; lx=s.lx[i]*2.2
        K={'C':.19,'D':.30}[s.n]; w=[K*1.0*lu*(1+.20*L.flick(T,1)),K*1.25*lu*(1+.26*L.flick(T,2)-lx),K*1.25*lu*(1+.26*L.flick(T,3)+lx)]
        br=1+.25*samp(NT[1],np.full((s.cam0.h,s.cam0.w),0,'f4')+np.arange(s.cam0.w,dtype='f4')[None]*.5,np.arange(s.cam0.h,dtype='f4')[:,None]*.5+T*40)
        im=s.P['low']*w[0]+s.P['left']*w[1]+s.P['right']*w[2]+s.P['moon']*(.6 if s.n=='C' else 1.3)+s.P['ember']*(br*{'C':.38,'D':.55}[s.n])[...,None]
        if s.n=='D':
            sky=cv2.GaussianBlur((s.depth>500).astype('f4'),(0,0),1.0); c=s.cam0; yy,xx=np.mgrid[0:c.h,0:c.w].astype('f4'); el=(c.h*.62-yy)/c.h
            sk=np.array([.0065,.012,.030],'f4')*(1+1.6*np.exp(-np.clip(el,0,1)*5))[...,None]; mw=np.exp(-((xx/c.w-.62-.30*el)/.085)**2)*np.clip(.5+.5*samp(FBM,xx*.45,yy*.45),0,2); sk=sk+mw[...,None]*np.array([.0065,.0075,.012],'f4')
            stl=np.zeros((c.h,c.w,3),'f4')
            for (a,b),m,cc,q in zip(s.st,s.sm,s.sc,range(9999)):
                x=c.w*(.5+.5*a); y=c.h*(.62-b*.8)
                if 1<x<c.w-2 and 1<y<c.h-2: cv2.circle(stl,(int(x*16),int(y*16)),int(16*(.55+min(m,.8))),tuple(float(v) for v in cc*min(m,1.4)*(1+.35*np.sin(T*(3+q%5)+q))),-1,cv2.LINE_AA,4)
            sk=sk+cv2.GaussianBlur(stl,(0,0),.6)*.9
            dd=np.minimum(s.depth,150); fog=1-np.exp(-np.clip(dd-6,0,200)/60); mist=np.exp(-np.clip(c.h*.60-yy,0,999)/(c.h*.10))*np.clip((dd-7)/22,0,1)*np.clip(.55+.4*samp(FBM,xx*.22+T*5,yy*.55),0,1.3)
            fx,fy,_=c.project([0,0,.5]); hal=np.exp(-np.hypot(xx-fx,(yy-fy)*1.2)/(c.w*.17))*np.clip((dd-3)/12,0,1)
            im=im*(1-.55*fog[...,None])+fog[...,None]*np.array([.0045,.0085,.018],'f4')+mist[...,None]*np.array([.010,.016,.028],'f4')
            im=im*(1-sky[...,None])+sk*sky[...,None]+hal[...,None]*np.array([.060,.021,.005],'f4')*lu*(1-.6*sky[...,None])
        im=np.maximum(wp(im),0); im=s.fire(im,cam,z,'camp',i,{'C':6.2,'D':12.}[s.n],{'C':.25,'D':.55}[s.n]); im+=s.sp.draw(f,cam,z,1.2 if s.n=='C' else 1.7)
        return grade(im,f,1.0*(1-L.ss(s.len-34,s.len-4,f) if s.n=='D' else 1))
if __name__=='__main__':
    pl,sim,out,n,a,b=sys.argv[1:7]; st=int(sys.argv[7]) if len(sys.argv)>7 else 1; os.makedirs(out,exist_ok=True); cv2.setNumThreads(2); s=Shot(pl,sim,n)
    for f in range(int(a),min(int(b),s.len),st): cv2.imwrite(f'{out}/{n}_{f:04d}.png',(s.frame(f)[...,::-1]*255+.5).astype('u1'),[cv2.IMWRITE_PNG_COMPRESSION,2])

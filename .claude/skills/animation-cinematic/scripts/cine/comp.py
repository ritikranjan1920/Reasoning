"""Compositor: light plates + ray-marched fire + sparks + grade, all in linear light until grade()."""
import os
import numpy as np, cv2
from numba import njit, prange
from . import exr
from .core import ss, flick
FT = dict(fastmath=True, parallel=True, cache=True)

@njit(**FT)
def march(T,S,org,dx,pos,r,u,f,fpx,W,H,depth,seed,gain,smk,ramp,lit,amb,shade,out,tr):
    """Emission + smoke through the grid, stopped by scene depth. ramp = (g0,g1,b0,b1) flame colour."""
    nz,ny,nx=T.shape; hi=np.array([org[0]+nx*dx,org[1]+ny*dx,org[2]+nz*dx])
    for py in prange(H):
        for px in range(W):
            a=(px+.5-W/2)/fpx;b=(H/2-py-.5)/fpx
            d0=f[0]+a*r[0]+b*u[0];d1=f[1]+a*r[1]+b*u[1];d2=f[2]+a*r[2]+b*u[2]; t0=0.;t1=float(depth[py,px])
            for k in range(3):
                d=(d0,d1,d2)[k]
                if abs(d)<1e-9: continue
                p=(org[k]-pos[k])/d;q=(hi[k]-pos[k])/d
                if p>q: p,q=q,p
                t0=max(t0,p);t1=min(t1,q)
            if t1<=t0: continue
            ln=np.sqrt(d0*d0+d1*d1+d2*d2); st=dx*.75/ln; h=np.sin(px*12.9898+py*78.233+seed)*43758.5453; t=t0+st*(h-np.floor(h)); R=0.;G=0.;B=0.;tau=1.
            while t<t1:
                X=(pos[0]+d0*t-org[0])/dx-.5;Y=(pos[1]+d1*t-org[1])/dx-.5;Z=(pos[2]+d2*t-org[2])/dx-.5
                if X>0 and Y>0 and Z>0 and X<nx-1 and Y<ny-1 and Z<nz-1:
                    i=int(X);j=int(Y);l=int(Z);a_=X-i;b_=Y-j;c_=Z-l; w0=(1-c_)*(1-b_);w1=(1-c_)*b_;w2=c_*(1-b_);w3=c_*b_
                    v=w0*((1-a_)*T[l,j,i]+a_*T[l,j,i+1])+w1*((1-a_)*T[l,j+1,i]+a_*T[l,j+1,i+1])+w2*((1-a_)*T[l+1,j,i]+a_*T[l+1,j,i+1])+w3*((1-a_)*T[l+1,j+1,i]+a_*T[l+1,j+1,i+1])
                    s=w0*((1-a_)*S[l,j,i]+a_*S[l,j,i+1])+w1*((1-a_)*S[l,j+1,i]+a_*S[l,j+1,i+1])+w2*((1-a_)*S[l+1,j,i]+a_*S[l+1,j,i+1])+w3*((1-a_)*S[l+1,j+1,i]+a_*S[l+1,j+1,i+1])
                    if v>.03:
                        q=min(max((v-.03)/.22,0.),1.);q=q*q*(3-2*q);core=min(max((v-.55)/.4,0.),1.);e=q*(1-.80*core)*gain;m=min(max((v-.05)/.50,0.),1.)
                        R+=tau*e*st*ln;G+=tau*e*st*ln*(ramp[0]+ramp[1]*m);B+=tau*e*st*ln*(ramp[2]+ramp[3]*m);tau*=np.exp(-e*st*ln*.035)
                    if s>.002:
                        ab=s*smk*st*ln;g=np.exp(-(pos[2]+d2*t-org[2])/(.33*nz*dx));sh=np.exp(-shade*s);R+=tau*ab*sh*(lit[0]*g+amb[0]);G+=tau*ab*sh*(lit[1]*g+amb[1]);B+=tau*ab*(sh*.8+.2)*(lit[2]*g+amb[2]);tau*=np.exp(-ab)
                t+=st
            out[py,px,0]=R;out[py,px,1]=G;out[py,px,2]=B;tr[py,px]=tau
@njit(**FT)
def warpmap(depth,p0,r0,u0,f0,k0,W0,H0,p1,r1,u1,f1,k1,W,H,mx,my):
    for y in prange(H):
        for x in range(W):
            sx=(x+.5-W/2)*k0/k1+W0/2;sy=(y+.5-H/2)*k0/k1+H0/2
            for it in range(6):
                i=min(max(int(sx),0),W0-1);j=min(max(int(sy),0),H0-1);z=depth[j,i];a=(sx-W0/2)/k0;b=(H0/2-sy)/k0
                q0=p0[0]+z*(f0[0]+a*r0[0]+b*u0[0])-p1[0];q1=p0[1]+z*(f0[1]+a*r0[1]+b*u0[1])-p1[1];q2=p0[2]+z*(f0[2]+a*r0[2]+b*u0[2])-p1[2]
                zz=max(q0*f1[0]+q1*f1[1]+q2*f1[2],1e-6);X=W/2+k1*(q0*r1[0]+q1*r1[1]+q2*r1[2])/zz;Y=H/2-k1*(q0*u1[0]+q1*u1[1]+q2*u1[2])/zz
                sx+=(x+.5-X)*.9*k0/k1;sy+=(y+.5-Y)*.9*k0/k1
            mx[y,x]=sx-.5;my[y,x]=sy-.5

def _tile(n, sig, seed):
    q=np.random.default_rng(seed).normal(size=(n,n));k=np.fft.fftfreq(n)*2*np.pi;q=np.fft.ifft2(np.fft.fft2(q)*np.exp(-.5*(k[:,None]**2+k**2)*sig**2)).real;return (q/q.std()).astype('f4')
NOISE=[_tile(512,s,i) for i,s in enumerate((40,20,10,5,2.5))]; FBM=sum(n*a for n,a in zip(NOISE,(.5,.28,.16,.09,.05)))
def tex(t, x, y):
    """Sample a tiling 512 px noise texture (NOISE[i] or FBM) at pixel coordinates."""
    x,y=np.broadcast_arrays(x,y);return cv2.remap(t,np.mod(x,512).astype('f4'),np.mod(y,512).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def fine(T, S, org, dx):
    """Crop to the flame and double the grid smoothly: hides voxels in close-ups."""
    from scipy.ndimage import zoom, gaussian_filter
    m=(T>.02)|(S>.0015);k=[]
    for a in range(3):
        q=np.where(m.any(tuple(b for b in range(3) if b!=a)))[0];k.append((max(int(q[0])-4,0),min(int(q[-1])+5,T.shape[a])) if len(q) else (0,8))
    c=tuple(slice(*q) for q in k);f=lambda q:np.maximum(gaussian_filter(zoom(gaussian_filter(q[c],.7),2,order=1,grid_mode=True,mode='nearest'),1.),0).astype('f4')
    return f(T),f(S),org+np.array([k[2][0],k[1][0],k[0][0]])*dx,dx/2

class Sparks:
    """Glowing particles. spawn(f, rng, sub) -> (pos Nx3, vel Nx3, life N seconds, radius N), called sub times per frame."""
    def __init__(s, frames, spawn, fps, rise=.8, drag=.8, turb=2., freq=3., floor=None, sub=4, seed=1, warm=0):
        r=np.random.default_rng(seed);P=np.zeros((0,3));V=np.zeros((0,3));A,LF,Z,ph=[np.zeros(0) for _ in range(4)];s.seg={}
        for f in range(-warm,frames):
            o=[]
            for q in range(sub):
                p,v,l,z=spawn(f+q/sub,r,sub);p=np.reshape(p,(-1,3));P=np.concatenate([P,p]);V=np.concatenate([V,np.reshape(v,(-1,3))]);A=np.concatenate([A,np.zeros(len(p))]);LF=np.concatenate([LF,l]);Z=np.concatenate([Z,z]);ph=np.concatenate([ph,r.uniform(0,6.28,len(p))])
                dt=1/fps/sub;t=f/fps;a=turb*np.stack([np.sin(P[:,2]*freq+t*3+ph)+.6*np.sin(P[:,1]*freq*2.1+t*5),np.cos(P[:,2]*freq*1.2+t*2.6+ph*1.3),.4*np.sin(P[:,0]*freq*1.7+t*4+ph)],1)
                Q=P.copy();V+=dt*(a-drag*V+np.array([0,0,rise]));P=P+dt*V;A=A+dt
                if floor is not None:h=P[:,2]<floor;P[h,2]=floor;V[h,2]*=-.4;V[h,:2]*=.6
                o.append((Q,P.copy(),A/LF,Z.copy(),ph.copy()));m=A<LF;P,V,A,LF,Z,ph=P[m],V[m],A[m],LF[m],Z[m],ph[m]
            if f>=0:s.seg[f]=o
    def draw(s, f, cam, depth=None, gain=1., color=None):
        """color=(r,g,b) for snow, dust or rain; without it particles cool like embers."""
        W,H=cam.w,cam.h;im=np.zeros((H,W,3),'f4')
        for Q,P,a,Z,ph in s.seg.get(f,[])[2:]:             # half-frame shutter
            if not len(P):continue
            x0,y0,z0=cam.project(Q);x1,y1,z1=cam.project(P)
            for i in range(len(P)):
                if a[i]>=1 or z1[i]<=1e-3 or z0[i]<=1e-3 or not(0<=x1[i]<W and 0<=y1[i]<H) or abs(x0[i])>4*W or abs(y0[i])>4*H:continue
                if depth is not None and depth[int(y1[i]),int(x1[i])]<z1[i]*.995:continue
                px=Z[i]*cam.fpx/z1[i];h=1-a[i];e=gain*(.75+.25*np.sin(ph[i]*10+f*1.9))*h**.8*min(1,a[i]*12)*min(px,1.)**1.2/max(1,np.hypot(x1[i]-x0[i],y1[i]-y0[i])/3/max(px,1))**.6
                rgb=(e*4.2,e*(.35+1.35*h*h),e*(.02+.42*h**4)) if color is None else (e*color[0],e*color[1],e*color[2])
                cv2.line(im,(int(x0[i]*16),int(y0[i]*16)),(int(x1[i]*16),int(y1[i]*16)),rgb,max(1,int(round(px))),cv2.LINE_AA,4)
        return cv2.GaussianBlur(im,(0,0),.7)*1.5

class Ctx:
    """Handed to film.compose(ctx, f). Loads plates lazily, keeps the current camera and warp."""
    def __init__(s, film, name, plates, sim):
        s.film,s.name,s.pl,s.sim=film,name,plates,sim;s.shot=film.SHOTS[name];s.fps=film.FPS;s.cam0=s.shot.plate_cam();c=s.shot.cam(0);s.W,s.H=c.w,c.h;s._p={};s._m={}
        s.YY,s.XX=np.mgrid[0:s.H,0:s.W].astype('f4');s._g=[np.random.default_rng(i).normal(size=(s.H,s.W)).astype('f4') for i in range(5)];s.store={}
        s.vig=(1-.42*(((s.XX/s.W-.5)*1.25)**2+(s.YY/s.H-.5)**2)*1.7)[...,None]
        d=f'{plates}/{name}_depth.exr';s.depth0=np.minimum(np.nan_to_num(exr.read(d),posinf=1e4),1e4) if os.path.exists(d) else None
        if s.depth0 is not None:
            s.depth0=cv2.medianBlur(s.depth0,3)
            # moving by smoothed disparity gives parallax without tearing at object edges
            s._ds=(1/cv2.GaussianBlur(1/s.depth0,(0,0),s.shot.smooth)).astype('f4')
    def begin(s, f, haze=None):
        s.f=f;s.t=f/s.fps;s.cam=c=s.shot.view(f);s._h=haze
        if s.depth0 is None:s.depth=np.full((s.H,s.W),1e4,'f4');return s
        a=s.cam0;mx,my=np.empty((s.H,s.W),'f4'),np.empty((s.H,s.W),'f4');warpmap(s._ds,a.pos,a.r,a.u,a.f,a.fpx,a.w,a.h,c.pos,c.r,c.u,c.f,c.fpx,s.W,s.H,mx,my)
        s._map=(mx,my);s.depth=cv2.remap(s.depth0,mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        if min(mx.min(),my.min())<-2 or mx.max()>a.w+1 or my.max()>a.h+1:s.store.setdefault('off',f)
        return s
    def plate(s, p):
        """One rendered light layer, full plate size, linear."""
        if p not in s._p:s._p[p]=cv2.resize(np.clip(exr.read(f'{s.pl}/{s.name}_{p}.exr'),0,400),(s.cam0.w,s.cam0.h),interpolation=cv2.INTER_CUBIC).clip(0)
        return s._p[p]
    def real(s, f=None):
        """A real Blender frame at view size (Shot(animated=True)). Skipped frames are blended from their neighbours."""
        f=s.f if f is None else f;p=lambda i:f'{s.pl}/{s.name}_{i:04d}.exr';ok=lambda i:os.path.exists(p(i))
        a=next((i for i in range(f,-1,-1) if ok(i)),None);b=next((i for i in range(f,s.shot.frames) if ok(i)),None);a=b if a is None else a;b=a if b is None else b
        if a is None:raise FileNotFoundError(f'no rendered frames for shot {s.name}: render.py ... {s.name} frames')
        r=lambda i:np.clip(exr.read(p(i)),0,400);im=r(a) if a==b else r(a)*(1-(f-a)/(b-a))+r(b)*((f-a)/(b-a));return cv2.resize(im.astype('f4'),(s.W,s.H),interpolation=cv2.INTER_CUBIC).clip(0)
    def mix(s, **w): return sum(s.plate(k)*np.float32(v) for k,v in w.items())
    def use_depth(s, p, mask):
        """Where mask (plate size, 0..1) > .5, fire and particles meet the depth plate p (a pass named depth_...) instead."""
        if p not in s._p:s._p[p]=cv2.medianBlur(np.minimum(np.nan_to_num(exr.read(f'{s.pl}/{s.name}_{p}.exr'),posinf=1e4),1e4),3)
        s.depth=cv2.remap(np.where(mask>.5,s._p[p],s.depth0).astype('f4'),*s._map,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    def points(s):
        """World position of every plate pixel, for burn masks, fog and light falloff."""
        if 'pw' not in s.store:
            c=s.cam0;yy,xx=np.mgrid[0:c.h,0:c.w].astype('f4');s.store['pw']=c.pos+s.depth0[...,None]*(c.f+((xx+.5-c.w/2)/c.fpx)[...,None]*c.r+((c.h/2-yy-.5)/c.fpx)[...,None]*c.u)
        return s.store['pw']
    def to_view(s, im, haze=None):
        """Plate -> this frame's camera. haze = (x,y) pixel offsets from haze()."""
        mx,my=s._map
        if haze is not None:mx,my=(mx+haze[0]).astype('f4'),(my+haze[1]).astype('f4')
        return np.maximum(cv2.remap(im.astype('f4'),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)
    def haze(s, base, width, height, px):
        x,y,z=s.cam.project(base);k=s.cam.fpx/z;v=(y-s.YY)/(height*k);u=(s.XX-x)/(width*k*(1+.6*np.clip(v,0,1)));m=np.exp(-u*u*2)*ss(0,.2,v)*(1-ss(.6,1.25,v))*px
        return tex(NOISE[3],s.XX*.6,s.YY*.5+s.t*420)*m,tex(NOISE[3],s.XX*.6+200,s.YY*.5+s.t*420)*m
    def meta(s, name):
        if name not in s._m:s._m[name]=dict(np.load(f'{s.sim}/{name}_meta.npz'))
        return s._m[name]
    def brightness(s, name, i):
        """Relative flame volume of sim frame i (about 1 at its fullest): drive the light plates with it."""
        q=s.meta(name)['stats'][:,0];return float(q[min(max(i,0),len(q)-1)]/max(np.percentile(q,90),1e-12))
    def fire(s, im, name, i, gain, smoke=.4, close=False, ramp=(.115,.255,.006,.062), lit=(.55,.20,.06), amb=(.010,.013,.022), cover=0., shade=0., cut=0.):
        """Add simulated fire. gain ~ 4 / (typical flame thickness). close=True smooths voxels. cover>0 hides what is behind.
        shade>0 darkens dense smoke, for powder and clouds lit by daylight.
        cut removes thin haze below that density, leaving separate plumes."""
        n=len(s.meta(name)['stats']);d=np.load(f'{s.sim}/{name}_{min(max(i,0),n-1):04d}.npz');T,S=d['T'].astype('f4'),d['S'].astype('f4');org,dx=s.meta(name)['org'].astype('f8'),float(s.meta(name)['dx'])
        e=lambda m:ss(0,.14*m,np.minimum(np.arange(m),np.arange(m)[::-1])+.0).astype('f4');q=(e(S.shape[1])[:,None]*e(S.shape[2])[None])[None];S=S*q*(1-ss(.80,.98,np.arange(S.shape[0])/S.shape[0]).astype('f4'))[:,None,None]   # smoke fades before the grid ends
        if close:T,S,org,dx=fine(T,S,org,dx)
        if cut:S=np.maximum(S-cut,0)
        o=np.zeros((s.H,s.W,3),'f4');tr=np.ones((s.H,s.W),'f4');c=s.cam
        march(T,S,org,dx,c.pos,c.r,c.u,c.f,c.fpx,s.W,s.H,s.depth,float(i%7),float(gain),float(smoke),np.array(ramp,'f8'),np.array(lit,'f8'),np.array(amb,'f8'),float(shade),o,tr)
        o=cv2.GaussianBlur(o,(0,0),.8);s.last_fire=o
        if cover:tr=tr*np.exp(-cover*o[...,0])
        return im*tr[...,None]+o
    def glow(s, p, radius, color):
        """Soft round glow at a world point."""
        x,y,z=s.cam.project(p);r=radius*s.cam.fpx/z;return np.exp(-(((s.XX-x)/r)**2+((s.YY-y)/r)**2))[...,None]*np.array(color,'f4')
    def grade(s, im, expo=1., bloom=1., grain=.016):
        """Bloom, vignette, filmic curve, cool shadows, grain. Returns display 0..1. Call once, last."""
        im=np.asarray(im*expo,'f4');o=np.zeros_like(im);g=im
        for a in (.030,.030,.026,.022,.020,.016):
            g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.6),(max(g.shape[1]//2,2),max(g.shape[0]//2,2)),interpolation=cv2.INTER_AREA);o+=a*bloom*cv2.resize(cv2.GaussianBlur(g,(0,0),1.5),(s.W,s.H),interpolation=cv2.INTER_CUBIC)
        im=(im*.92+np.maximum(o,0))*s.vig;im=im+np.maximum(im.max(-1,keepdims=True)-1.6,0)*np.array([0,.050,.022],'f4')
        c=np.clip(im*(2.51*im+.03)/(im*(2.43*im+.59)+.14),0,1)**(1/2.2);l=c.mean(-1,keepdims=True);c=c+(1-l)**3*np.array([-.004,.002,.010],'f4')
        n=cv2.GaussianBlur(np.roll(s._g[s.f%5],(s.f*37%s.H,s.f*71%s.W),(0,1)),(0,0),.7)[...,None];return np.clip(c+n*grain*(1-.6*l),0,1)

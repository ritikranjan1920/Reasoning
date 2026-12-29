"""3D fire and smoke solver: semi-Lagrangian flow, spectral pressure projection, vorticity confinement. CPU, numba."""
import os, time
import numpy as np, scipy.fft as sf
from numba import njit, prange
FT = dict(fastmath=True, parallel=True, cache=True)

@njit(**FT)
def advect(q, u, v, w, k, out, sharp):
    nz, ny, nx = q.shape
    for z in prange(nz):
        for y in range(ny):
            for x in range(nx):
                X=min(max(x-k*u[z,y,x],0),nx-1.001);Y=min(max(y-k*v[z,y,x],0),ny-1.001);Z=min(max(z-k*w[z,y,x],0),nz-1.001)
                i=int(X);j=int(Y);l=int(Z);a=X-i;b=Y-j;c=Z-l
                q0=q[l,j,i];q1=q[l,j,i+1];q2=q[l,j+1,i];q3=q[l,j+1,i+1];q4=q[l+1,j,i];q5=q[l+1,j,i+1];q6=q[l+1,j+1,i];q7=q[l+1,j+1,i+1]
                r=(1-c)*((1-b)*((1-a)*q0+a*q1)+b*((1-a)*q2+a*q3))+c*((1-b)*((1-a)*q4+a*q5)+b*((1-a)*q6+a*q7))
                if sharp:                          # limited curvature term keeps edges crisp
                    lo=min(q0,q1,q2,q3,q4,q5,q6,q7);hi=max(q0,q1,q2,q3,q4,q5,q6,q7)
                    if 0<i<nx-2 and 0<j<ny-2 and 0<l<nz-2:
                        cx=q[l,j,i-1]-q0-q1+q[l,j,i+2];cy=q[l,j-1,i]-q0-q2+q[l,j+2,i];cz=q[l-1,j,i]-q0-q4+q[l+2,j,i]
                        r-=.25*(a*(1-a)*cx+b*(1-b)*cy+c*(1-c)*cz)
                    r=min(max(r,lo),hi)
                out[z,y,x]=r
@njit(**FT)
def confine(u, v, w, eps, m, wx, wy, wz):
    nz, ny, nx = u.shape
    for z in prange(1,nz-1):
        for y in range(1,ny-1):
            for x in range(1,nx-1):
                a=.5*((w[z,y+1,x]-w[z,y-1,x])-(v[z+1,y,x]-v[z-1,y,x]));b=.5*((u[z+1,y,x]-u[z-1,y,x])-(w[z,y,x+1]-w[z,y,x-1]));c=.5*((v[z,y,x+1]-v[z,y,x-1])-(u[z,y+1,x]-u[z,y-1,x]))
                wx[z,y,x]=a;wy[z,y,x]=b;wz[z,y,x]=c;m[z,y,x]=np.sqrt(a*a+b*b+c*c)
    for z in prange(2,nz-2):
        for y in range(2,ny-2):
            for x in range(2,nx-2):
                a=m[z,y,x+1]-m[z,y,x-1];b=m[z,y+1,x]-m[z,y-1,x];c=m[z+1,y,x]-m[z-1,y,x];n=np.sqrt(a*a+b*b+c*c)+1e-5;a/=n;b/=n;c/=n
                u[z,y,x]+=eps*(b*wz[z,y,x]-c*wy[z,y,x]);v[z,y,x]+=eps*(c*wx[z,y,x]-a*wz[z,y,x]);w[z,y,x]+=eps*(a*wy[z,y,x]-b*wx[z,y,x])

class Grid:
    """What source() and force() receive."""
    def __init__(s, fire, scale):
        s.n = tuple(sf.next_fast_len(int(round(a*scale)), real=True) for a in fire.n); s.dx = fire.dx/scale; s.org = np.array(fire.org, float); nz, ny, nx = s.n
        ax = [(s.org[k]+(np.arange(m)+.5)*s.dx).astype('f4') for k, m in enumerate((nx, ny, nz))]; s.x, s.y, s.z = ax
        s.Z, s.Y, s.X = np.meshgrid(ax[2], ax[1], ax[0], indexing='ij'); s.R = np.hypot(s.X, s.Y); rng = np.random.default_rng(fire.seed); s._n = []
        for sig in fire.noise:
            sig = sig*scale; q = rng.normal(size=(24, ny, nx)); f = np.exp(-.5*(sf.fftfreq(ny)*2*np.pi*sig)**2)[:, None]*np.exp(-.5*(sf.fftfreq(nx)*2*np.pi*sig)**2)[None]
            q = sf.ifft2(sf.fft2(q)*f).real; s._n.append((q/q.std()).astype('f4'))
    def noise(s, t, k=0, rate=5.):
        """Slowly boiling 2D noise (1, ny, nx), std 1: multiply into a source to break it into tongues."""
        i = (t*rate) % 24; a = i % 1; q = s._n[k]; return (q[int(i)]*(1-a)+q[(int(i)+1) % 24]*a)[None].astype('f4')

    def blobs(s, centers, radii, amounts):
        """Soft balls at moving points: smoke, dust or powder trailing from many falling pieces. Cheap: only touches nearby cells."""
        o = np.zeros(s.n, 'f4')
        for c, r, a in zip(centers, radii, amounts):
            if a <= .01: continue
            r = max(r, 1.3*s.dx); i = [(int((c[k]-r*1.6-s.org[k])/s.dx), int((c[k]+r*1.6-s.org[k])/s.dx)+2) for k in range(3)]; i = [(max(l, 0), min(h, m)) for (l, h), m in zip(i, s.n[::-1])]
            if any(h <= l for l, h in i): continue
            q = ((s.x[i[0][0]:i[0][1]]-c[0])**2)[None, None]+((s.y[i[1][0]:i[1][1]]-c[1])**2)[None, :, None]+((s.z[i[2][0]:i[2][1]]-c[2])**2)[:, None, None]
            v = o[i[2][0]:i[2][1], i[1][0]:i[1][1], i[0][0]:i[0][1]]; np.maximum(v, a*np.exp(-q/(r*r)*1.6), out=v)
        return o
    def skin(s, logs, cells=1.6):
        """Thin shell on capsules (p, q, r), fading toward q: makes logs burn along their length."""
        P = np.stack([s.X, s.Y, s.Z], -1); o = np.zeros(s.n, 'f4')
        for p, q, r in logs:
            d = np.subtract(q, p); t = np.clip(((P-p)@d)/(d@d), 0, 1); D = np.linalg.norm(P-p-t[..., None]*d, axis=-1); o = np.maximum(o, ((D < r+cells*s.dx)&(D >= r*.9))*(1-.55*t))
        return o.astype('f4')

def simulate(fire, name, out, fps, scale=1., frames=None, log=print):
    os.makedirs(out, exist_ok=True); g = Grid(fire, scale); n, dx = g.n, g.dx; nz, ny, nx = n
    solid = np.zeros(n, bool)
    if fire.logs:
        P = np.stack([g.X, g.Y, g.Z], -1)
        for p, q, r in fire.logs:
            d = np.subtract(q, p); t = np.clip(((P-p)@d)/(d@d), 0, 1); solid |= np.linalg.norm(P-p-t[..., None]*d, axis=-1) < r*.9
    free = (~solid).astype('f4')
    kz, ky, kx = sf.fftfreq(nz)*2*np.pi, sf.fftfreq(ny)*2*np.pi, sf.rfftfreq(nx)*2*np.pi
    KZ, KY, KX = [a.astype('f4') for a in np.meshgrid(np.sin(kz), np.sin(ky), np.sin(kx), indexing='ij')]; K2 = KZ**2+KY**2+KX**2; K2[K2 < 1e-9] = 1e9
    # grid-scale modes are invisible to the projection and grow until the flame dies: filter them out
    LP = np.exp(-(np.abs(kz)[:, None, None]/2.6)**10-(np.abs(ky)[None, :, None]/2.6)**10-(np.abs(kx)[None, None]/2.6)**10).astype('f4')
    u, v, w, T, S = [np.zeros(n, 'f4') for _ in range(5)]; tmp = [np.zeros(n, 'f4') for _ in range(5)]; vb = [np.zeros(n, 'f4') for _ in range(4)]
    top = g.z[-1]-.10*nz*dx; sponge = (1-np.clip((g.z-top)/(.10*nz*dx), 0, 1)**2).astype('f4')[:, None, None]
    e = lambda a: np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]); edge = (.90+.10*np.clip(np.minimum(e(g.y)[:, None], e(g.x)[None])/8., 0, 1)).astype('f4')[None]
    dt = 1/fps/fire.substeps; F = min(frames or fire.frames, fire.frames); stats = []; t0 = time.time(); vmax = 30*dx/dt
    for f in range(-fire.prerun, F):
        for s in range(fire.substeps):
            t = (f+s/fire.substeps)/fps; T = np.maximum(T, np.asarray(fire.source(t, g), 'f4')); w += dt*fire.buoy*T
            if fire.smoke_source is not None: S = np.maximum(S, np.asarray(fire.smoke_source(t, g), 'f4')); w += dt*fire.buoy*fire.lift*np.minimum(S, 1)
            if fire.updraft: sp, r, z0 = fire.updraft; w += np.maximum(sp-w, 0)*(dt*9)*(g.R < r)*(g.Z > z0)
            if fire.force is not None:
                a = fire.force(t, g, T)
                if a is not None:
                    for q, b in zip((u, v, w), a): q += (dt*np.asarray(b)).astype('f4') if np.ndim(b) else np.float32(dt*b)
            if fire.drag: u *= np.float32(np.exp(-fire.drag*dt)); v *= np.float32(np.exp(-fire.drag*dt))
            confine(u, v, w, fire.confine*dt*fps*.5, *vb)
            for q in (u, v, w): q *= free; q *= sponge; q *= edge; q[:1] = 0
            U, V, Wh = [sf.rfftn(q, workers=-1) for q in (u, v, w)]; d = (KX*U+KY*V+KZ*Wh)/K2; U = (U-KX*d)*LP; V = (V-KY*d)*LP; Wh = (Wh-KZ*d)*LP
            u, v, w = [np.clip(sf.irfftn(q, s=n, workers=-1), -vmax, vmax).astype('f4') for q in (U, V, Wh)]
            k = dt/dx
            for i, (q, m) in enumerate(((u, 1), (v, 1), (w, 1), (T, 1), (S, 0))): advect(q, u, v, w, k, tmp[i], m)
            (u, v, w, T, S), tmp = tmp, [u, v, w, T, S]
            burn = fire.burn(t) if callable(fire.burn) else fire.burn
            lost = np.minimum(T, dt*burn*np.maximum(.55+.75*(1-T), .35)); T -= lost; T *= free*edge; S += fire.smoke*lost*(T < .25); S *= (1-fire.smoke_decay*dt)*sponge*edge
        if f < 0: continue
        if not np.isfinite(T).all(): raise FloatingPointError(f'{name}: solver blew up at frame {f}; more substeps or weaker forces')
        np.savez(f'{out}/{name}_{f:04d}.npz', T=T.astype('f2'), S=S.astype('f2')); m = max(T.sum(), 1e-6)
        hot = g.Z[T > .05]; stats.append((T.sum()*dx**3, (T*g.X).sum()/m, hot.max() if hot.size else 0))
        if f % 12 == 0 or f == F-1: log(f'{name} frame {f}/{F}  {time.time()-t0:.0f}s  max rise {w.max():.3g}  flame top {stats[-1][2]:.3g}', flush=True)
    np.savez(f'{out}/{name}_meta.npz', stats=np.array(stats), org=g.org, dx=dx)

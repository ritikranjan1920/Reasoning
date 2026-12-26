"""3D fire solver: semi-Lagrangian flow, spectral pressure projection, vorticity confinement, burning logs as obstacles.
python firesim.py OUTDIR tinder|camp [frames]    writes float16 fuel/heat (Y) and smoke (S) grids per frame."""
import sys,os,time
import numpy as np, scipy.fft as sf
from numba import njit,prange,set_num_threads
import layout as L
FT=dict(fastmath=True,parallel=True,cache=True)

@njit(**FT)
def advect(q,u,v,w,k,out,mc):
    """Advect q by velocity (cells/step k). mc: MacCormack correction with clamping."""
    nz,ny,nx=q.shape
    for z in prange(nz):
        for y in range(ny):
            for x in range(nx):
                X=min(max(x-k*u[z,y,x],0),nx-1.001);Y=min(max(y-k*v[z,y,x],0),ny-1.001);Z=min(max(z-k*w[z,y,x],0),nz-1.001)
                i=int(X);j=int(Y);l=int(Z);a=X-i;b=Y-j;c=Z-l
                q0=q[l,j,i];q1=q[l,j,i+1];q2=q[l,j+1,i];q3=q[l,j+1,i+1];q4=q[l+1,j,i];q5=q[l+1,j,i+1];q6=q[l+1,j+1,i];q7=q[l+1,j+1,i+1]
                r=(1-c)*((1-b)*((1-a)*q0+a*q1)+b*((1-a)*q2+a*q3))+c*((1-b)*((1-a)*q4+a*q5)+b*((1-a)*q6+a*q7))
                if mc:                           # sharpen with a limited local curvature term
                    lo=min(q0,q1,q2,q3,q4,q5,q6,q7);hi=max(q0,q1,q2,q3,q4,q5,q6,q7)
                    if 0<i<nx-2 and 0<j<ny-2 and 0<l<nz-2:
                        cx=q[l,j,i-1]-q0-q1+q[l,j,i+2];cy=q[l,j-1,i]-q0-q2+q[l,j+2,i];cz=q[l-1,j,i]-q0-q4+q[l+2,j,i]
                        r-=.25*(a*(1-a)*cx+b*(1-b)*cy+c*(1-c)*cz)
                    r=min(max(r,lo),hi)
                out[z,y,x]=r
@njit(**FT)
def confine(u,v,w,eps,fx,fy,fz,m,wx,wy,wz):
    nz,ny,nx=u.shape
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

_r=np.random.default_rng(14); JETS=[(L.IGNP[0],L.IGNP[1]+.006,.013,.0)]
for _k in range(400):                                # x, y, radius, ignition time (matches the burn front in comp.py)
    _a,_q=_r.uniform(0,6.28),.098*np.sqrt(_r.uniform(0,1)); _x,_y=_q*np.cos(_a),_q*np.sin(_a)
    if len(JETS)<34 and all(np.hypot(_x-j[0],_y-j[1])>.019 for j in JETS): JETS.append((_x,_y,_r.uniform(.006,.0145),(max(np.hypot(_x-L.IGNP[0],_y-L.IGNP[1])-.003,0)/.150)**.8))
CFG=dict(
 match=dict(n=(150,84,132),dx=.030,org=(-1.98,-1.26,.0),sub=4,burn=10.,buoy=520.,eps=.12,frames=L.SHOTS['A']-L.IGN,pre=0),    # centimetres
 tinder=dict(n=(144,144,144),dx=.0023,org=(-.1656,-.1656,.0),sub=2,burn=7.6,buoy=12.,eps=.45,frames=L.SHOTS['B']-L.TOUCH,pre=0),
 camp=dict(n=(208,116,116),dx=.0095,org=(-.551,-.551,.0),sub=3,burn=1.75,buoy=8.0,eps=.36,frames=L.SHOTS['C']+L.SHOTS['D'],pre=30))
def run(out,name,frames=None,scale=1.):
    c=CFG[name]; n=tuple(sf.next_fast_len(int(round(a*scale)),real=True) for a in c['n']); dx=c['dx']/scale; org=np.array(c['org']); nz,ny,nx=n
    x=(org[0]+(np.arange(nx)+.5)*dx).astype('f4'); y=(org[1]+(np.arange(ny)+.5)*dx).astype('f4'); z=(org[2]+(np.arange(nz)+.5)*dx).astype('f4')
    Z,Y_,X=np.meshgrid(z,y,x,indexing='ij'); rng=np.random.default_rng(3)
    solid=np.zeros(n,bool); skin=np.zeros(n,'f4')
    if name=='camp':
        P=np.stack([X,Y_,Z],-1)
        for p,q,r in L.LOGS:
            d=q-p; t=np.clip(((P-p)@d)/(d@d),0,1); D=np.linalg.norm(P-p-t[...,None]*d,axis=-1); solid|=D<r*.9
            inside=np.hypot(X,Y_)<np.hypot(*(p[:2]))*(1-t)+.02; skin=np.maximum(skin,((D<r+1.6*dx)&(D>=r*.9)&inside)*(1-.55*t))
    fl=(~solid).astype('f4')
    kz=sf.fftfreq(nz)*2*np.pi; ky=sf.fftfreq(ny)*2*np.pi; kx=sf.rfftfreq(nx)*2*np.pi
    KZ,KY,KX=[a.astype('f4') for a in np.meshgrid(np.sin(kz),np.sin(ky),np.sin(kx),indexing='ij')]; K2=KZ**2+KY**2+KX**2; K2[K2<1e-9]=1e9
    LP=np.exp(-(np.abs(kz)[:,None,None]/2.6)**10-(np.abs(ky)[None,:,None]/2.6)**10-(np.abs(kx)[None,None]/2.6)**10).astype('f4')   # grid-scale modes escape the projection, so remove them
    u,v,w,T,Sm=[np.zeros(n,'f4') for _ in range(5)]; tmp=[np.zeros(n,'f4') for _ in range(5)]; vb=[np.zeros(n,'f4') for _ in range(7)]
    sponge=(1-np.clip((z-(z[-1]-.10*nz*dx))/(.10*nz*dx),0,1)**2).astype('f4')[:,None,None]
    R=np.hypot(X,Y_); edge=np.clip((R.max()/1.414*1.0-R)/(8*dx),0,1).astype('f4'); edge=.90+.10*edge
    # low-frequency noise volumes moving through the source make the tongues
    def smooth(sig):
        q=rng.normal(size=(24,)+n[1:]).astype('f4'); 
        fx=np.exp(-.5*(sf.fftfreq(ny)*2*np.pi*sig)**2)[:,None]*np.exp(-.5*(sf.fftfreq(nx)*2*np.pi*sig)**2)[None]
        q=sf.ifft2(sf.fft2(q)*fx).real; return (q/q.std()).astype('f4')
    N1=smooth({'camp':.035,'tinder':.013,'match':.16}[name]/dx); N2=smooth({'camp':.016,'tinder':.006,'match':.08}[name]/dx)
    burn=c['burn']; dt=1/L.FPS/c['sub']; F=frames or c['frames']; t0=time.time(); lum=[]
    for f in range(-c['pre'],F):
        for s in range(c['sub']):
            t=(f+s/c['sub'])/L.FPS
            nr=c.get('nr',1.); i=(t*5.*nr)%24; a=i%1; n1=N1[int(i)]*(1-a)+N1[(int(i)+1)%24]*a; i=(t*11.*nr)%24; a=i%1; n2=N2[int(i)]*(1-a)+N2[(int(i)+1)%24]*a
            nn=(.7*n1+.5*n2)[None]
            if name=='match':
                ff=L.IGN+f+s/c['sub']; hd,dr=L.match_pose(ff); _,fa,_=L.flame_A(ff); ch=max(.62*L.char_A(ff)-.12,.02)*float(L.ss(L.IGN+14,L.IGN+60,ff))
                qx,qy,qz=X-hd[0],Y_-hd[1],Z-hd[2]-.02; al=np.clip(qx*dr[0]+qy*dr[1]+qz*dr[2],-.05,ch); rr=np.sqrt((qx-al*dr[0])**2+(qy-al*dr[1])**2+(qz-al*dr[2])**2)
                rad=.215-.055*np.clip(al/.3,0,1)+.26*fa; k=np.roll(nn[0],int(f*7+s*3),0)[None]
                src=np.clip((rad*(1+.35*fa*k)-rr)/(2.5*dx)+.5,0,1)*(1+.10*L.flick(t,4,.8)+.55*fa)*min(1,.55+f/6)
                burn=10.+8.5*(1-float(np.clip(fa*1.6,0,1)))*float(L.ss(L.IGN+6,L.IGN+16,ff))
                if fa>.02:                                          # burning head throws gas outward
                    m=(rr<rad*1.3)*fa*dt*1500*(.5+.8*np.clip(k,0,3)); q=np.maximum(rr,.05); u+=m*qx/q; v+=m*qy/q; w+=m*np.maximum(qz/q,-.2)
            elif name=='tinder':
                g=f/F; src=np.zeros(n,'f4')
                for q,(jx,jy,jr,tg) in enumerate(JETS):              # clumps of straw catching as the burn front arrives
                    on=L.ss(tg-.05,tg+.34,g)*(.74+.50*L.flick(t,q*1.7,.75))
                    if on<=.05: continue
                    top=.010+.050*max(1-(jx*jx+jy*jy)/.0132,0); rr=np.hypot(X-jx-.006*L.flick(t,q+9,.6),Y_-jy-.005*L.flick(t,q+19,.6))/(jr*(.55+.45*on))
                    src=np.maximum(src,np.clip(1.6-1.6*rr,0,1)*(np.abs(Z-top)<2.4*dx)*min(on,1.05)*(.75+.25*np.clip(1-rr*.6,0,1)))
            else:
                grow=.50+.50*L.ss(-20,60,f); g2=1+.13*L.flick(t,8,.5)
                src=(Z<.10+.06*nn)*(Z>.03)*np.clip((.235*(.7+.3*grow)-R)/(3*dx),0,1)*np.clip(.62+.62*nn,0,1); src=np.maximum(src,skin*np.clip(.42+.75*nn,0,1)*(Z<.50*grow))*g2
            src=src.astype('f4'); T=np.maximum(T,np.minimum(src,1.05 if name!='match' else 1.6)); 
            w+=dt*c['buoy']*T
            if name=='tinder': w+=np.maximum(.42-w,0)*(dt*9)*(R<.12)*(Z>.03)          # standing updraft, avoids mushroom-shaped starting plumes
            tu=L.flick(t,3,.35)*.16+.05; tu=tu if name=='camp' else 14.*L.flick(t,3,.5) if name=='match' else 1.6*(L.flick(t,3,.6)+.8*np.sin(Z*55-t*9+X*20)); u+=dt*tu*(Z>(.1 if name=='camp' else .06 if name=='tinder' else .3))                          # light breeze
            confine(u,v,w,(c['eps'] if burn<12 else .05)*dt*L.FPS*.5,None or vb[0],vb[1],vb[2],vb[3],vb[4],vb[5],vb[6])
            for q in(u,v,w): q*=fl; q*=sponge; q*=edge; q[:1]=0
            U,V_,W=[sf.rfftn(q,workers=4) for q in(u,v,w)]; d=(KX*U+KY*V_+KZ*W)/K2; U-=KX*d; V_-=KY*d; W-=KZ*d
            if name=='match': U*=LP; V_*=LP; W*=LP
            u,v,w=[sf.irfftn(q,s=n,workers=4).astype('f4') for q in(U,V_,W)]
            if name=='match':
                for q in(u,v,w): np.clip(q,-170,170,out=q)
            k=dt/dx
            for q,o,m in((u,tmp[0],1),(v,tmp[1],1),(w,tmp[2],1),(T,tmp[3],1),(Sm,tmp[4],0)): advect(q,u,v,w,k,o,m)
            (u,tmp[0]),(v,tmp[1]),(w,tmp[2]),(T,tmp[3]),(Sm,tmp[4])=(tmp[0],u),(tmp[1],v),(tmp[2],w),(tmp[3],T),(tmp[4],Sm)
            lost=np.minimum(T,dt*burn*np.maximum(.55+.75*(1-T),.35)); T-=lost; T*=fl*edge; Sm+=.30*lost*(T<.25); Sm*=(1-.55*dt)*sponge*edge
        if f>=0:
            np.savez(f'{out}/{name}_{f:04d}.npz',T=T.astype('f2'),S=Sm.astype('f2'))
            zz=(T*Z).sum()/max(T.sum(),1e-6); lum.append((T.sum()*dx**3,(T*X).sum()/max(T.sum(),1e-6),zz))
            if f%12==0: print(f,round(time.time()-t0,1),'wmax',round(float(w.max()),2),'top',round(float(Z[T>.05].max()) if (T>.05).any() else 0,2),flush=True)
    np.savez(f'{out}/{name}_meta.npz',lum=np.array(lum),org=org,dx=dx,n=n)
if __name__=='__main__': os.makedirs(sys.argv[1],exist_ok=True); run(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None,float(sys.argv[4]) if len(sys.argv)>4 else 1.)

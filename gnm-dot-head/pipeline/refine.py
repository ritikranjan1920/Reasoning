import pickle,numpy as np,jax,jax.numpy as jnp,cv2,optax,time
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from gnm.shape import gnm_jax
from common import *
g=model(); gj=gnm_jax.GNM.from_gnm(g); tri=np.asarray(g.triangles)
obs,par=pickle.load(open('fit.pkl','rb')); P,Cam=par.gnm,par.camera
L=obs.landmarks; li=np.asarray(L.correspondences.indices); lp=L.points[0,:,0]; lw=np.asarray(L.weights[0,:,0])*L.mask[0,:,0]
print('lm w',lw.min(),lw.max(),li.shape,li.max())
idn=P.identity.value[0,0,0];ex=P.expression.value[0,:,0];R=P.rotations.value[0,:,0];T=P.translation.value[0,:,0];f=Cam.focal_length.value[0,:,0]
ex=np.concatenate([ex,ex[:1]]); R6=R[0].copy(); R6[0]=(Ro.from_euler('y',180,degrees=True)*Ro.from_rotvec(R[0,0])).as_rotvec()
hv=np.asarray(g(identity=idn,expression=ex[0],rotations=R[0],translation=T[0])); h6=np.asarray(g(identity=idn,expression=ex[0],rotations=R6,translation=T[0]))
hsel=hv[:,1]<np.median(hv[:,1]); T6=T[0]+(hv.mean(0)-h6.mean(0))
R=np.concatenate([R,R6[None]]);T=np.concatenate([T,T6[None]]);f=np.concatenate([f,f[:1]])
I=imgs(); 
YM=[690,690,690,700,700,735]; cont=[]
for i,im in enumerate(I):
  m=skinmask(im,i); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)[:,0].astype(float)
  k=(c[:,1]<YM[i])
  ex_={0:[(280,350,405,470),(690,745,405,470)],1:[(200,330,395,560)],2:[(730,850,395,560)],3:[(180,300,395,560)],4:[(730,850,395,560),(300,470,480,600)],5:[(250,280,500,570)]}[i]
  for x0,x1,y0,y1 in ex_: k&=~((c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1))
  cont.append(c[k])
def fwd(q):
  def one(e,r,t,ff):
    v=gj(identity=q['id'],expression=e,rotations=r,translation=t); return v[:,:2]/v[:,2:]*ff+512.
  return jax.vmap(one)(jnp.asarray(ex),q['R'],q['T'],q['f'])
fw=jax.jit(fwd)
def depth(q): return np.stack([np.asarray(g(identity=np.asarray(q['id']),expression=ex[i],rotations=np.asarray(q['R'][i]),translation=np.asarray(q['T'][i])))[:,2] for i in range(6)])
def corr(q,md):
  uv=np.asarray(fw(q),dtype=np.float64); z=depth(q); idx=np.zeros((6,1500),int);tg=np.zeros((6,1500,2));w=np.zeros((6,1500)); st=[]
  for i in range(6):
    ids,_=raster(uv[i],z[i].astype(np.float64),tri,1024,1024); m=(ids>=0).astype(np.uint8)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)[:,0]
    tr=ids[c[:,1],c[:,0]]; t3=tri[tr]; near=t3[np.arange(len(c)),np.argmin(((uv[i][t3]-c[:,None])**2).sum(-1),1)]
    d,j=cKDTree(uv[i][near]).query(cont[i]); k=(d<md)
    # image contour is inside the ink line: push out by ~3px along match direction handled by outline half width
    sel=np.where(k)[0]; sel=sel[np.linspace(0,len(sel)-1,min(1500,len(sel))).astype(int)]; n=len(sel)
    idx[i,:n]=near[j[sel]]; tg[i,:n]=cont[i][sel]; w[i,:n]=1; st.append(round(float(np.median(d)),2))
  return idx,tg,w,st
M0=np.asarray(g(identity=np.zeros(253,np.float32)),float); fn=np.cross(M0[tri[:,1]]-M0[tri[:,0]],M0[tri[:,2]]-M0[tri[:,0]]); vn0=np.zeros_like(M0)
for k in range(3): np.add.at(vn0,tri[:,k],fn)
vn0/=np.linalg.norm(vn0,axis=1,keepdims=True)+1e-12
ear=np.where(np.asarray(g.vertex_group_mask('ears')).astype(bool))[0]; pa=[];pb=[]
for i in ear:
  d=M0[ear]-M0[i]; h=-(d@vn0[i]); lat=np.linalg.norm(d+h[:,None]*vn0[i],axis=1); k=(h>.0003)&(h<.008)&(lat<.0015)&(vn0[ear]@vn0[i]<-.3)
  if k.any(): j=np.where(k)[0][np.argmin(h[k])]; pa.append(i); pb.append(ear[j])
pa,pb=np.array(pa),np.array(pb); th0=jnp.asarray(((M0[pa]-M0[pb])*vn0[pa]).sum(1)); print('ear pairs',len(pa))
def thick(i): v=gj(identity=i); return ((v[pa]-v[pb])*vn0[pa]).sum(1)
print('ear thickness mm: template min',float(th0.min()*1e3)); 
for nm,z in (('gnm fit',idn),): t_=np.asarray(thick(jnp.asarray(z)))*1e3; print(nm,'min',t_.min(),'inverted',(t_<0).sum())
id0=jnp.asarray(idn); T0=jnp.asarray(T); R0=jnp.asarray(R)
def loss(q,idx,tg,w,sw):
  uv=fwd(q); l=uv[:5][:,li]-lp; lm=(lw[...,None]*jnp.sqrt(1+(l/3)**2)).sum()/lw.sum()
  s=jnp.take_along_axis(uv,idx[...,None],1)-tg; si=(w[...,None]*jnp.sqrt(1+(s/3)**2)).sum()/w.sum()
  return 60*(jax.nn.relu(.7*th0-thick(q['id']))*1e3).__pow__(2).mean()+3*lm+sw*si+.02*((q['id']-id0)**2).mean()*10+.01*(q['id']**2).mean()+50*((q['R'][:,1:]-R0[:,1:])**2).sum()
sc=dict(id=3e-2,R=2e-3,T=5e-4,f=0.)
opt=optax.multi_transform({k:optax.adam(v) if v else optax.set_to_zero() for k,v in sc.items()},{k:k for k in sc})
q=dict(id=id0,R=R0,T=T0,f=jnp.asarray(f)); s=opt.init(q)
@jax.jit
def run(q,s,idx,tg,w,sw):
  def b(c,_):
    q,s=c; l,gr=jax.value_and_grad(loss)(q,idx,tg,w,sw); u,s=opt.update(gr,s); return (optax.apply_updates(q,u),s),l
  return jax.lax.scan(b,(q,s),None,length=40)
t=time.time()
for it in range(16):
  idx,tg,w,st=corr(q,60 if it<4 else 30); (q,s),l=run(q,s,idx,tg,w,2.0)
  e=np.linalg.norm(np.asarray(fw(q))[:5][:,li]-lp,axis=-1); print(it,'sil med px',st,'lm px',np.round((e*lw).sum(1)/lw.sum(1),2),'loss',float(l[-1]),'idrms',float(jnp.sqrt((q['id']**2).mean())),round(time.time()-t),flush=True)
t_=np.asarray(thick(q['id']))*1e3; print('new min',t_.min(),'inverted',(t_<0).sum()); q={k:np.asarray(v) for k,v in q.items()}; print(corr(q,30)[3]); np.savez('refined.npz',ex=ex,**q)
uv=np.asarray(fw(q)); out=[]
for i in range(6):
  ids,_=raster(uv[i].astype(np.float64),depth(q)[i].astype(np.float64),tri,1024,1024); o=I[i].copy()
  cs,_=cv2.findContours((ids>=0).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,cs,-1,(255,255,0),2)
  vis=np.unique(tri[np.unique(ids[ids>=0])]); 
  for v in vis: cv2.circle(o,tuple(np.round(uv[i][v]).astype(int).tolist()),1,(255,255,0),-1)
  out.append(cv2.addWeighted(o,.6,I[i],.4,0))
cv2.imwrite('ov2.jpg',cv2.resize(np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]),(1800,1200)))

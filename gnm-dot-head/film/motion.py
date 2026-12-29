"""Runs in the GNM environment: per-frame head vertices (expression + pose) for every shot -> motion.npz. Units cm, z up, face towards -y."""
import sys,os,numpy as np
from gnm.shape import gnm_numpy as G, semantic_sampler as SS
src,out=sys.argv[1:3]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); d=np.load(src+'/dots.npz'); q=np.load(src+'/refined.npz'); ex0=q['ex'][0]
es=SS.ExpressionSampler(); m=lambda e:es.sample_expression(e,num_samples=48,rng=np.random.default_rng(1)).mean(0)
wl,wr,sm=m(SS.Expression.WINK_LEFT),m(SS.Expression.WINK_RIGHT),m(SS.Expression.SMILE_WIDE)
# closed-lip smile: keep the smile's mouth shape but hold the lips together (GNM's lower-face basis is linear)
_E=lambda e:np.asarray(g(identity=q['id'],expression=e.astype('f4')),float); _v0=_E(ex0); _J=np.stack([_E(ex0+np.eye(383)[200+i])-_v0 for i in range(150)])
_u=np.where(np.asarray(g.vertex_group_mask('upper_lip')).astype(bool))[0]; _l=np.where(np.asarray(g.vertex_group_mask('lower_lip')).astype(bool))[0]
_d=np.linalg.norm(_v0[_u][:,None]-_v0[_l][None],axis=2); _j=_d.argmin(1); _k=_d.min(1)<.0025; _a,_b=_u[_k],_l[_j[_k]]
_x=.5*(sm[200:350]-ex0[200:350]); _g=(_J[:,_a]-_J[:,_b]).reshape(150,-1)*1e3; _lip=np.r_[_u,_l]; _c=_J[:,_lip].reshape(150,-1)*1e3*np.sqrt(len(_a)/len(_lip)); _w=6.
_A=_w*_w*_g@_g.T+_c@_c.T+.02*np.eye(150); grin=np.linalg.solve(_A,_c@(_c.T@_x)+.02*_x)
print('lip pairs',len(_a),'max gap change mm: raw',np.abs(_g.T@_x).max().round(2),'closed',np.abs(_g.T@grin).max().round(2),'corner lift mm',np.abs(_c.T@grin).max().round(2))
bl=np.r_[wl[:100],wr[100:200]]*2.1; W=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]],-1)*100
top=d['C'][:,1]>np.percentile(d['C'][:,1],85)
def pose(shut,smile,neck,head,gaze):
  e=ex0.copy(); e[:200]=ex0[:200]*(1-shut)+bl*shut; e[200:350]=ex0[200:350]+grin*smile; e[:200]+=sm[:200]*smile*.2*(1-shut)
  R=np.zeros((4,3)); R[0]=neck; R[1]=head; R[2]=R[3]=gaze
  return np.asarray(g(identity=q['id'],expression=e.astype('f4'),rotations=R.astype('f4'),translation=np.zeros(3,'f4')),float)
o={}
for s,n in (('A',84),('B',108),('C',120)):
  V=[];M=[]
  for f in range(n):
    b=np.sin(2*np.pi*f/24/4.2)          # breathing
    if s=='A': p=pose(1,0,[.004*b,0,0],[.12,0,0],[0,0,0])
    if s=='B': k=ss(50,107,f); p=pose(1,0,[.02*(1-k)+.004*b,0,0],[.20-.04*k,.10*(1-k),.0],[0,0,0])
    if s=='C':
      o1=ss(26,37,f); o1=o1*(1-.75*(ss(41,44,f)-ss(45,50,f)))-.9*(ss(88,91,f)-ss(93,99,f)); up=ss(18,52,f); k=ss(60,96,f)
      p=pose(1-np.clip(o1,0,1),ss(72,104,f),[.004*b,0,0],[.16*(1-up)-.02*up,.0-.05*ss(30,70,f)*(1-k),.015*k],[.05*(1-up),.12*(ss(40,46,f)-ss(58,63,f)),0])
    V.append(W(p)); a,c=d['C'][top],p[top]; ca,cb=a.mean(0),c.mean(0); U,_,Vt=np.linalg.svd((a-ca).T@(c-cb)); R=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; M.append(np.c_[R,cb-R@ca])
  o['V'+s]=np.array(V,'f4'); o['M'+s]=np.array(M)
np.savez(out,**o); print({k:v.shape for k,v in o.items()})

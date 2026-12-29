"""Triangulate glasses + AirPod in canonical head space from the posed views."""
import numpy as np,cv2
from scipy.interpolate import splprep,splev,PchipInterpolator
from common import *
g=model(); q=np.load('refined.npz'); tri=np.asarray(g.triangles)
idn=q['id']; Z=np.zeros((4,3))
C=np.asarray(g(identity=idn,expression=q['ex'][0],rotations=Z,translation=np.zeros(3)),float)
VV=np.stack([np.asarray(g(identity=idn,expression=q['ex'][i],rotations=q['R'][i],translation=q['T'][i]),float) for i in range(6)]); F=q['f'].astype(float)
def wt(n): return np.asarray(g.vertex_group(n)) if hasattr(g,'vertex_group') else None
top=C[:,1]>np.percentile(C[:,1],85)
print('bbox',C.min(0),C.max(0),'top n',top.sum())
RT=[]
for i in range(6):
  a,b=C[top],VV[i][top]; ca,cb=a.mean(0),b.mean(0); U,_,Vt=np.linalg.svd((a-ca).T@(b-cb)); D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); R=Vt.T@D@U.T; RT.append((R,cb-R@ca)); print(i,'rigid rms mm',1e3*np.sqrt((((a@R.T+RT[-1][1])-b)**2).sum(1).mean()))
def proj(X,i): c=X@RT[i][0].T+RT[i][1]; return c[...,:2]/c[...,2:]*F[i]+512
def ray(p,i):
  d=np.array([(p[0]-512)/F[i][0],(p[1]-512)/F[i][1],1.]); R,t=RT[i]; d=R.T@d; return -R.T@t,d/np.linalg.norm(d)
def trian(ob):
  A=np.zeros((3,3));b=np.zeros(3)
  for i,p in ob.items(): o,d=ray(p,i); M=np.eye(3)-np.outer(d,d); A+=M;b+=M@o
  X=np.linalg.solve(A,b); return X,{i:np.round(proj(X,i)-p,1).tolist() for i,p in ob.items()}
pts=dict(  # keys: view index (0-based). A = image-left lens in front view (subject right)
 hA={0:(300,436),1:(240,436),2:(463,434),3:(222,436),4:(648,432)}, AL={0:(335,445),1:(260,445),2:(485,445),4:(664,445)}, Ab={0:(400,538),1:(317,537),2:(560,537),4:(690,528)}, At={0:(405,419),1:(320,421),2:(560,420),4:(700,416)},
 AR={0:(489,447),1:(385,447),2:(628,447),4:(736,445)}, br={0:(518,443),1:(411,443),2:(656,443),3:(289,443),4:(747,443)},
 BL={0:(547,447),1:(440,447),2:(681,447),3:(302,445)}, Bt={0:(630,419),1:(520,420),2:(738,420),3:(352,418)}, Bb={0:(633,540),1:(520,540),2:(735,536),3:(357,533)}, BR={0:(700,445),1:(591,445),2:(792,445),3:(396,445)}, hB={0:(735,436),1:(613,434),2:(811,436),3:(413,432),4:(801,436)},
 eA={4:(412,430),5:(727,434)}, tA={4:(326,493),5:(699,497)}, eB={3:(630,430),5:(297,434)}, tB={3:(708,492),5:(329,497)},
 bud={2:(342,517),4:(414,514)}, stem={2:(358,576),4:(445,577)})
X={}
for k,v in pts.items(): X[k],e=trian(v); print(k,np.round(X[k]*1e3,1),e)
np.savez('props_pts.npz',C=C,RR=np.stack([r for r,_ in RT]),RTt=np.stack([t for _,t in RT]),F=F,VV=VV,**X)

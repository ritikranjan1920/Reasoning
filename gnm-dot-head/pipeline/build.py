"""Build the dot head: blue-noise dots bound to GNM triangles + 3D props, coloured from the six views."""
import numpy as np,cv2,json,base64,time
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from scipy.interpolate import splprep,splev
from gnm.shape import semantic_sampler as SS
from common import *
rng=np.random.default_rng(7); T0=time.time()
g=model(); q=np.load('refined.npz'); D=np.load('props_pts.npz'); C=D['C']; VV=D['VV']; F=D['F']; RR,RT=D['RR'],D['RTt']
tri=np.asarray(g.triangles).astype(int); vg=lambda n:np.asarray(g.vertex_group_mask(n)).astype(bool) if callable(g.vertex_group_mask) else None
I=imgs(); N6=6
def tg(n): return vg(n)[tri].all(1)
def nrm(V):
  a,b,c=V[tri[:,0]],V[tri[:,1]],V[tri[:,2]]; n=np.cross(b-a,c-a); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def vnrm(V):
  a,b,c=V[tri[:,0]],V[tri[:,1]],V[tri[:,2]]; n=np.cross(b-a,c-a); o=np.zeros_like(V)
  for k in range(3): np.add.at(o,tri[:,k],n)
  return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
proj=lambda X,i:(lambda c:c[...,:2]/c[...,2:]*F[i]+512)(X)
rig=lambda X,i:X@RR[i].T+RT[i]
# ---------- props geometry ----------
A_open=[(335,443),(337,430),(345,424),(380,422),(437,427),(483,438),(489,450),(485,477),(472,510),(457,529),(430,534),(403,535),(360,529),(345,509),(337,477)]
A_out=[(297,430),(313,421),(340,417),(370,416),(403,416),(450,419),(483,428),(500,432),(517.5,432),(517.5,453),(509,456),(503,463),(500,478),(487,513),(470,534),(450,541),(397,544),(360,539),(340,526),(330,503),(323,463),(317,449),(298,446)]
def smooth(p,n=160,s=6):
  p=np.array(p,float); t,_=splprep(np.vstack([p,p[:1]]).T,s=s,per=True); return np.array(splev(np.linspace(0,1,n,endpoint=False),t)).T
mir=lambda p:np.array(p)*[-1,1]+[1035,0]
opA=smooth(A_open); outer=np.vstack([np.array(A_out)[:9],mir(np.array(A_out)[:9])[::-1][1:]*1.0,mir(np.array(A_out)[9:])[::-1],np.array(A_out)[10:]]); outer=smooth(outer,400,20); opB=mir(opA)
o1=lambda p:np.stack([(p[:,0]-512)/F[0][0],(p[:,1]-512)/F[0][1],np.ones(len(p))],1)@RR[0]
org=-RR[0].T@RT[0]
_s=4000; _uv=np.stack([C[:,0]*_s+512,(.29-C[:,1])*_s+512],1); _,_z=raster(_uv,-C[:,2],tri[tg('skin_exterior')],1024,1024)
TILT=[0.]
def lift(p):  # view-0 pixel -> bowed frame surface z = 123-14(x/64)^2
  d=o1(np.asarray(p,float)); s=np.full(len(d),.3)
  for _ in range(20):
    X=org+d*s[:,None]; zt=.1255-.014*(X[:,0]/.064)**2+TILT[0]*np.clip((.3105-X[:,1])/.037,0,1); s+= (zt-X[:,2])/d[:,2]
  X=org+d*s[:,None]; X[:,1]-=.0007; return X
for _ in range(7):   # tip the lower rim forward until it clears the cheeks
  X=np.vstack([lift(opA),lift(opB)]); i_=np.round(np.stack([X[:,0]*_s+512,(.29-X[:,1])*_s+512],1)).astype(int); pen=(-_z[i_[:,1],i_[:,0]]+.0045-X[:,2]); pen=pen[(np.abs(X[:,0])>.018)].max()
  if pen<=0: break
  TILT[0]+=.0006
print('rim tilt mm',TILT[0]*1e3,'penetration',pen*1e3)
PX=[];PN=[];PC=[];PK=[]   # props dots: pos, normal, colour, kind(1 glasses,2 airpod,3 lens)
def add(x,n,c,k): PX.append(x);PN.append(n);PC.append(np.clip(c,0,255));PK.append(np.full(len(x),k))
S4=4; mask=np.zeros((1024*S4,1024*S4),np.uint8)
cv2.fillPoly(mask,[np.round(outer*S4).astype(int)],1); [cv2.fillPoly(mask,[np.round(o*S4).astype(int)],0) for o in(opA,opB)]
ys,xs=np.nonzero(mask); dt=cv2.distanceTransform(mask,cv2.DIST_L2,5)
def thin(p,r):  # dart throwing
  p=p[rng.permutation(len(p))]; t=cKDTree(p); alive=np.ones(len(p),bool)
  for i in range(len(p)):
    if alive[i]:
      j=t.query_ball_point(p[i],r); alive[j]=False; alive[i]=True
  return p[alive]
r_p=1.15  # px spacing in view 0 (~.45mm)
cand=np.stack([xs,ys],1)[rng.choice(len(xs),130000,replace=False)]/S4+rng.random((130000,2))/S4
fr=thin(cand,r_p*1.35); X=lift(fr); n=np.stack([.44*X[:,0]/.064,np.zeros(len(X)),np.ones(len(X))],1); n/=np.linalg.norm(n,axis=1,keepdims=True)
e=dt[(fr[:,1]*S4).astype(int),(fr[:,0]*S4).astype(int)]/S4; hi=(e<2.2)
base=np.array([52,50,58.]); up=np.zeros(len(fr)); yy=(fr[:,1]*S4).astype(int);xx=(fr[:,0]*S4).astype(int); up[mask[np.maximum(yy-int(3*S4),0),xx]==0]=1
col=base*(1+.9*(hi&(up>0))[:,None]+.25*hi[:,None])+rng.normal(0,4,(len(fr),1)); add(X,n,col,1)
bk=fr[rng.random(len(fr))<.45]; Xb=lift(bk); add(Xb-[0,0,.0036],np.tile([0,0,-1.],(len(bk),1)),np.tile(base*.8,(len(bk),1)),1)
for loop,sg in((outer,1),(opA,-1),(opB,-1)):
  L=lift(loop); L=np.vstack([L,L[:1]]); seg=np.linalg.norm(np.diff(L,axis=0),axis=1); cs=np.r_[0,np.cumsum(seg)]; m=int(cs[-1]/.00055)
  c0=L.mean(0)
  for k in range(7):
    s=(np.arange(m)+rng.random())*cs[-1]/m; P=np.stack([np.interp(s,cs,L[:,j]) for j in range(3)],1); tt=np.stack([np.gradient(P[:,j]) for j in range(3)],1); nn=np.cross(tt,[0,0,1.]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    area=np.sum(loop[:,0]*np.roll(loop[:,1],-1)-loop[:,1]*np.roll(loop[:,0],-1)); nn*=np.sign(area)*sg   # y flips between image and head space
    add(P-[0,0,.0036*(k+.5)/7],nn,np.tile(base*.95,(m,1))*(1+.7*np.maximum(nn[:,1:2],0)),1)
ears=vg('ears'); sk=vg('skin_exterior')&~ears; skp=C[sk]
def surfx(y,z,s):
  k=(np.abs(skp[:,1]-y)<.007)&(np.abs(skp[:,2]-z)<.007)&(skp[:,0]*s>0); return np.abs(skp[k,0]).max() if k.any() else 0
ARM={}
for s in(-1,1):
  t=np.linspace(0,1,60); zt=np.r_[np.linspace(.1145,.036,60),np.linspace(.036,.0015,35)[1:]]; yt=np.r_[np.full(60,.3055)+.0015*t,.307-.025*np.linspace(0,1,35)[1:]**1.25]
  xs_=np.array([surfx(y,z,s) for y,z in zip(yt,zt)]); lin=np.r_[np.linspace(.0665,.074,60),np.full(34,.068)]; xx=np.maximum(lin,xs_+.0028); xx=np.convolve(np.pad(xx,6,'edge'),np.ones(13)/13,'valid'); xx=np.maximum(xx,xs_+.0022)
  path=np.stack([s*xx,yt,zt],1); ARM[s]=path; print('arm x',s,np.round(xx[::12]*1e3,1),'surf',np.round(xs_[::12]*1e3,1))
  seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; h=np.interp(np.arange(94),[0,8,45,60,93],[.0082,.0078,.0072,.0052,.0062])
  tan=np.gradient(path,axis=0); tan/=np.linalg.norm(tan,axis=1,keepdims=True); sd=np.array([s,0,0.])
  for face,cnt in((1,6500),(-1,2600),(2,1700),(-2,1700)):
    u=rng.random(cnt*6)*seg[-1]; v=rng.random(cnt*6)-.5; pp=np.stack([u,v*.0075+(0)],1); pp=thin(pp,.00058); u=pp[:,0]; v=pp[:,1]/.0075
    P=np.stack([np.interp(u,seg,path[:,j]) for j in range(3)],1); H=np.interp(u,seg,h); tn=np.stack([np.interp(u,seg,tan[:,j]) for j in range(3)],1); up_=np.cross(tn,sd); up_/=np.linalg.norm(up_,axis=1,keepdims=True); up_*=np.sign(up_[:,1:2]+1e-9)
    if abs(face)==1: Pn=P+up_*(v*H)[:,None]+sd*face*.0014; n=np.tile(sd*face,(len(u),1)); hl=(v>.38)
    else: Pn=P+up_*(H*.5*np.sign(face))[:,None]+sd*(v*.0028)[:,None]; n=up_*np.sign(face); hl=np.full(len(u),face>0)
    if abs(face)==2: k=rng.random(len(u))<.6; Pn,n,hl=Pn[k],n[k],hl[k]
    c=np.tile(base,(len(Pn),1))*(1+.75*hl[:,None])
    add(Pn,n,c,1)
for o in(opA,opB): # faint lens glint: two diagonal bands
  a=rng.random((5200,2))*[170,130]+[o[:,0].min(),o[:,1].min()]; ins=np.array([cv2.pointPolygonTest(o.astype(np.float32),(float(x),float(y)),False)>0 for x,y in a]); a=a[ins]; u=(a[:,0]-o[:,0].min())+(a[:,1]-o[:,1].min())*.62
  k=((u>42)&(u<66))|((u>74)&(u<80)); a=thin(a[k],3.6); add(lift(a),np.tile([0,0,1.],(len(a),1)),np.tile([150,160,164.],(len(a),1)),3)
bud,stem=D['bud'],D['stem']; ax=stem-bud; Ln=np.linalg.norm(ax); ax/=Ln; bud=bud-[.0005,0,0]; e1=np.cross(ax,[1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1)
def capsule(p,ax,L,r,n,c):
  t=rng.random(n*5)*(L+2*r)-r; th=rng.random(n*5)*2*np.pi; pp=np.stack([t,np.cos(th)*r,np.sin(th)*r],1); over=np.where(t<0,-t,np.maximum(t-L,0)); rr=np.sqrt(np.maximum(r*r-over**2,0)); pp[:,1:]*=(rr/r)[:,None]
  pp=thin(pp,np.sqrt(2*np.pi*r*(L+2*r)/n)*.8); nn=pp.copy(); nn[:,0]-=np.clip(nn[:,0],0,L); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
  M=np.stack([ax,e1,e2],0); W=nn@M; sh=.62+.38*np.clip(W@np.array([-.55,.6,.58]),-.3,1)
  cc=np.array(c)*sh[:,None]; cc[(pp[:,0]>L+r*.55)]=[120,122,128]; add(p+pp@M,W,cc,2)
capsule(bud,ax,Ln,.0029,2600,[246,247,250]); capsule(bud-ax*.002+np.array([.0015,0,-.001]),ax,.003,.0058,2000,[246,247,250])
PX,PN,PC,PK=map(np.concatenate,(PX,PN,PC,PK)); print('props',len(PX),np.bincount(PK),round(time.time()-T0,1),flush=True)
# ---------- surface dots ----------
ext=tg('skin_exterior'); eyeI=tg('eye_interiors'); mouth=(tg('teeth')|tg('gums')|tg('tongue')|tg('mouth_sock')); cornea=tg('eye_exteriors')
skin=tg('skin'); inner=skin&~ext&~mouth
seen=np.zeros(len(tri),bool)
for i in range(5):
  ids,_=raster(proj(VV[i],i),VV[i][:,2],tri[~cornea],1024,1024); seen[np.where(~cornea)[0][np.unique(ids[ids>=0])]]=True
lipv=vg('lower_lip')|vg('upper_lip'); cn=C[tri].mean(1); lip=inner&(seen|lipv[tri].any(1)|((np.abs(cn[:,0])<.045)&(cn[:,1]>.225)&(cn[:,1]<.27)&(cn[:,2]>.08))); ext|=lip; inner&=~lip; print('lip tris added',lip.sum())
print('tris',len(tri),dict(ext=ext.sum(),eye=eyeI.sum(),mouth=mouth.sum(),cornea=cornea.sum(),inner=inner.sum()))
a,b,c=(C[tri[:,k]] for k in range(3)); area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; cen=(a+b+c)/3
dens=np.zeros(len(tri)); dens[ext]=1.; hm=tg('hockey_mask'); dens[ext&hm]=1.7
for n in('left_orbital_region','right_orbital_region','upper_lip_region','lower_lip_region','nose_region'): dens[ext&tg(n)]=2.6
dens[ext&tg('ears')]=1.5; dens[eyeI]=7.; dens[mouth]=.7
for _ in range(14):
  num=np.zeros(len(C)); den=np.zeros(len(C))
  for k_ in range(3): np.add.at(num,tri[ext,k_],(dens*area)[ext]); np.add.at(den,tri[ext,k_],area[ext])
  dens[ext]=(num/np.maximum(den,1e-15))[tri[ext]].mean(1)
low=np.clip((cen[:,1]-.10)/.10,0,1); dens[ext]*=(.45+.55*low)[ext]
# gear bay polygon from view 5 (index 4), full opening incl. metal rim / recess interior
rim=np.array([(474,283),(538,300),(550,318),(568,330),(583,362),(580,380),(558,397),(556,440),(570,455),(582,478),(600,496),(592,508),(576,507),(566,516),(548,502),(536,492),(506,490),(496,505),(464,500),(454,472),(428,440),(419,420),(421,370),(463,344),(453,318)],float)
bay=np.array([(480,293),(534,307),(548,325),(568,350),(570,368),(551,388),(551,440),(564,462),(572,480),(555,494),(540,486),(500,479),(471,477),(461,458),(434,432),(431,380),(469,351),(463,320)],float)
uv4=proj(VV[4],4); n4=nrm(VV[4]); cc4=VV[4][tri].mean(1); face4=(n4*cc4).sum(1)<0
inrim=np.array([cv2.pointPolygonTest(rim.astype(np.float32),(float(p[0]),float(p[1])),False)>=0 for p in uv4[tri].mean(1)])&face4&ext&(cen[:,0]<0)&~tg('ears')
dens[inrim]=3.2
pr=area*dens; pr/=pr.sum(); M=1400000; ti=rng.choice(len(tri),M,p=pr); r1,r2=rng.random(M),rng.random(M); su=np.sqrt(r1); B=np.stack([1-su,su*(1-r2),su*r2],1)
P0=(C[tri[ti]]*B[...,None]).sum(1)
@nb.njit(cache=True)
def darts(P,rad,passes,cell):
  n=len(P); mn=np.array([P[:,0].min(),P[:,1].min(),P[:,2].min()]); G=((P-mn)/cell).astype(np.int64); dm=np.array([G[:,0].max()+1,G[:,1].max()+1,G[:,2].max()+1]); head=np.full(dm[0]*dm[1]*dm[2],-1,np.int32); nx=np.full(n,-1,np.int32); acc=np.zeros(n,np.uint8); order=np.empty(n,np.int32); m=0
  for f in passes:
    for i in range(n):
      if acc[i]: continue
      r=rad[i]*f; k=int(np.ceil(r/cell)); ok=True
      for x in range(max(0,G[i,0]-k),min(dm[0],G[i,0]+k+1)):
        for y in range(max(0,G[i,1]-k),min(dm[1],G[i,1]+k+1)):
          for z in range(max(0,G[i,2]-k),min(dm[2],G[i,2]+k+1)):
            j=head[x*dm[1]*dm[2]+y*dm[2]+z]
            while j>=0:
              if (P[i,0]-P[j,0])**2+(P[i,1]-P[j,1])**2+(P[i,2]-P[j,2])**2<r*r: ok=False;break
              j=nx[j]
            if not ok: break
          if not ok: break
        if not ok: break
      if ok: acc[i]=1; order[m]=i; m+=1; h=G[i,0]*dm[1]*dm[2]+G[i,1]*dm[2]+G[i,2]; nx[i]=head[h]; head[h]=i
  return order[:m]
rad=.00092/np.sqrt(dens[ti]); od=darts(P0,rad,np.array([3.,2.1,1.5,1.]),.0011); ti,B,P0=ti[od],B[od],P0[od]; nD=len(ti); print('dots',nD,round(time.time()-T0,1),flush=True)
# ---------- colour ----------
vn0=vnrm(C); N0=(vn0[tri[ti]]*B[...,None]).sum(1); N0/=np.linalg.norm(N0,axis=1,keepdims=True)
sockT=vg('mouth_sock')[tri].any(1); solid=tri[~cornea&~sockT]; DBG=[]; LO=np.zeros((nD,3)); LW=np.zeros(nD); col=np.zeros((nD,3)); wsum=np.zeros(nD); fbc=np.zeros((nD,3)); fbw=np.zeros(nD)
frontal=np.clip((N0[:,2]-.45)/.3,0,1)*(P0[:,1]>.2); side=1
for i in range(N6):
  V=VV[i]; uv=proj(V,i); ids,zb=raster(uv,V[:,2],solid,1024,1024); vn=vnrm(V)
  P=(V[tri[ti]]*B[...,None]).sum(1); n=(vn[tri[ti]]*B[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True); nv=-(n*P).sum(1)/np.linalg.norm(P,axis=1)
  p=proj(P,i); x,y=p[:,0],p[:,1]; ok=(x>2)&(x<1021)&(y>2)&(y<1021); xi=np.clip(np.round(x),0,1023).astype(int); yi=np.clip(np.round(y),0,1023).astype(int)
  zz=cv2.erode(np.where(ids>=0,zb,9),np.ones((1,1))); vis=ok&(P[:,2]<zz[yi,xi]+.0022)&(nv>.12)
  im=I[i].copy(); kill=np.zeros((1024,1024),np.uint8)
  pm=np.zeros((1024,1024),np.uint8); s=PK<3
  if i in(0,5): s=s&(PK!=2)
  pc=rig(PX[s],i); zc=pc[:,2]; pp=np.round(proj(pc,i)).astype(int); inb=(pp>=0).all(1)&(pp<1024).all(1); pm[pp[inb,1],pp[inb,0]]=1
  pm=cv2.morphologyEx(cv2.dilate(pm,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((5,5))); pm=cv2.dilate(pm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
  POLY={0:[[(286,418),(330,418),(330,452),(286,452)],[(706,418),(748,418),(748,452),(706,452)]],1:[[(590,412),(718,420),(718,456),(596,456)]],2:[[(324,422),(470,414),(476,456),(324,456)]],3:[[(400,410),(645,416),(645,448),(400,448)],[(692,462),(726,470),(726,510),(692,510)]],4:[[(396,414),(660,410),(660,448),(396,448)],[(312,470),(345,460),(345,512),(312,512)]],5:[[(284,422),(310,422),(342,480),(342,508),(312,508),(284,450)],[(740,422),(714,422),(682,480),(682,508),(712,508),(740,450)]]}
  for p_ in POLY[i]: cv2.fillPoly(pm,[np.array(p_)],1)
  kill|=pm
  if i==0: kill[380:610,640:]=1; kill[285:430,625:]=1; kill[285:600,:385]=1; kill[430:480,560:668]=0; kill[430:480,375:475]=0; kill|=pm   # view 1 draws gears/earbud on the wrong side
  if i==5: kill[500:570,:285]=1
  inp=cv2.inpaint(im,pm,5,cv2.INPAINT_TELEA)
  bgd=(skinmask(I[i],i)==0)&(cv2.cvtColor(I[i],cv2.COLOR_BGR2GRAY)>45)&(np.arange(1024)[:,None]<700); bgd=cv2.dilate(cv2.morphologyEx(bgd.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))),np.ones((7,7)))
  hsv=cv2.cvtColor(I[i],cv2.COLOR_BGR2HSV); teal=((hsv[...,0]>70)&(hsv[...,0]<125)&(hsv[...,1]>30)&(hsv[...,2]>45)).astype(np.uint8); teal=cv2.dilate(cv2.morphologyEx(teal,cv2.MORPH_OPEN,np.ones((15,15))),np.ones((9,9)))
  w=np.where(vis,np.clip(nv,0,1)**2,0); pri=[1.9,.75,.75,1.,1.,1.][i]*np.ones(nD); pri=np.where(frontal>0,pri*(1 if i==0 else 1-.55*frontal),pri)
  if i in(1,2,3): pass
  if i==4: pri=np.where(inrim[ti],8.,pri)
  tf=cv2.distanceTransform(1-teal,cv2.DIST_L2,5); w=w*np.clip((nv-.12)/.35,0,1)*np.clip(tf[yi,xi]/30,.02,1)
  low_=P0[:,1]<.19
  if i in(3,4): pri=np.where(low_,.2*pri,pri)
  if i in(1,2): pri=np.where(low_,.3*pri,pri)
  w=w*pri; wL=w**1.6; w=w**6
  k=kill[yi,xi]>0; t=teal[yi,xi]>0; sm=np.stack([map_coordinates(inp[...,k_].astype(float),[y,x],order=1,mode='nearest') for k_ in(2,1,0)],1)
  valid=((teal==0)&(pm==0)).astype(float); body=cv2.cvtColor(I[i],cv2.COLOR_BGR2GRAY)>=0
  shirt=(skinmask(I[i],i)==0); cls=np.where(shirt&(np.arange(1024)[:,None]>640),1,0)
  lowI=np.zeros((1024,1024,3))
  for cc_ in(0,1):
    m_=valid*(cls==cc_); dn=cv2.GaussianBlur(m_,(0,0),22); lb_=np.stack([cv2.GaussianBlur(inp[...,k_]*m_,(0,0),22) for k_ in(2,1,0)],-1)/np.maximum(dn,1e-4)[...,None]; lowI[cls==cc_]=lb_[cls==cc_]
  lo=np.stack([map_coordinates(lowI[...,k_],[y,x],order=1,mode='nearest') for k_ in range(3)],1)
  hi_=sm-lo; a_=(.2+.7*(1-np.clip((nv-.35)/.5,0,1)))*np.clip((P0[:,1]-.165)/.10,0,1)*np.maximum(np.clip((lo[:,0]-45)/50,0,1),np.clip((P0[:,1]-.235)/.02,0,1))*((eyeI[ti]==0)&~inrim[ti]); ref=np.array([176,113,80.]); lo=lo*(1-a_[:,None])+ref*a_[:,None]
  wm=np.where(k|t,0,w); wl_=np.where(k|t,0,wL); col+=wm[:,None]*hi_; wsum+=wm; LO+=wl_[:,None]*lo; LW+=wl_; DBG.append(np.c_[wl_,lo.mean(1),nv,vis,t,k])
  if i!=0 or True: wf=np.where(t|~(pm[yi,xi]>0),0,w); fbc+=wf[:,None]*(hi_+lo); fbw+=wf
good=wsum>1e-7; col[good]=col[good]/wsum[good][:,None]+LO[good]/LW[good][:,None]; g2=~good&(fbw>1e-9); col[g2]=fbc[g2]/fbw[g2][:,None]; good|=g2; col=np.clip(col,0,255)
np.save('dbg.npy',np.stack(DBG)); kind=np.zeros(nD,int); kind[eyeI[ti]]=1; kind[mouth[ti]]=2
print('coloured',good.mean(),'eye',good[kind==1].mean())
lum=lambda c:c@[.3,.59,.11]
ks=(kind==0); src=ks&good; t=cKDTree(P0[src]); bad=np.where(ks&~good)[0]; _,j=t.query(P0[bad],k=40); cs=col[src][j]; o=np.argsort(lum(cs),1)[:,24]; col[bad]=cs[np.arange(len(bad)),o]
src=(kind==1)&good; bad=np.where((kind==1)&~good)[0]
irisT=tg('irises')|tg('pupils'); pup=tg('pupils')
if len(bad): col[bad]=np.where(pup[ti[bad]][:,None],[18,12,10],np.where(irisT[ti[bad]][:,None],np.where((P0[bad,0]>0)[:,None],[168,112,58],[52,34,28]),[214,206,200]))
tth=tg('teeth')[ti]; mk=kind==2; col[mk]=[118,48,44]; col[mk&tth]=[232,224,206]; col[mk&tg('tongue')[ti]]=[172,84,78]
# ---------- recess ----------
uvd=proj((VV[4][tri[ti]]*B[...,None]).sum(1),4); bm=np.zeros((1024,1024),np.uint8); cv2.fillPoly(bm,[np.round(bay).astype(int)],1); bd=cv2.distanceTransform(bm,cv2.DIST_L2,5)
sel=inrim[ti]; dd=np.zeros(nD); X_=np.clip(np.round(uvd).astype(int),0,1023); d_=bd[X_[:,1],X_[:,0]]*sel
bl=cv2.GaussianBlur(cv2.cvtColor(I[4],cv2.COLOR_BGR2GRAY),(0,0),2.2).astype(float); lb=np.clip((bl[X_[:,1],X_[:,0]]-35)/110,0,1)
dd=np.clip(d_/5,0,1)*(.0068-.0042*lb); recess=d_>0; rimm=sel&~recess; print('recess dots',recess.sum(),'rim',rimm.sum()); dd[rimm&(lum(col)>90)&(np.ptp(col,axis=1)<40)]=-.0007
occ=~cornea&~sockT&~(np.array([cv2.pointPolygonTest(bay.astype(np.float32),(float(p[0]),float(p[1])),True)>-4 for p in uv4[tri].mean(1)])&face4&(cen[:,0]<0)&~tg('ears'))
occ&=(ext|eyeI|inner|mouth)
# ---------- expressions ----------
es=SS.ExpressionSampler(); E=SS.Expression; ex0=q['ex'][0]; mean=lambda e,k=1:es.sample_expression(e,num_samples=48,rng=np.random.default_rng(1)).mean(0)*k
wl,wr=mean(E.WINK_LEFT),mean(E.WINK_RIGHT); bl_=np.zeros(383); bl_[:100]=wl[:100]; bl_[100:200]=wr[100:200]
X={'Smile':mean(E.SMILE_WIDE),'Surprise':mean(E.SURPRISE),'Blink':bl_,'Pucker':mean(E.PUCKER),'Snarl':mean(E.SNARL)}
Z=np.zeros((4,3)); ev=lambda e:np.asarray(g(identity=q['id'],expression=e.astype(np.float32),rotations=Z,translation=np.zeros(3)),float)
MT={k:ev(np.r_[v[:350],ex0[350:]]+np.r_[ex0[:350]*(0 if k!='Blink' else .0),np.zeros(33)])-C for k,v in X.items()}
if 1: d=(ev(np.r_[bl_[:200]*2.1,ex0[200:]])-C); MT['Blink']=d
print({k:(round(1e3*np.linalg.norm(v,axis=1).max(),1)) for k,v in MT.items()})
np.savez('dots.npz',C=C,tri=tri,occ=occ,ti=ti,B=B,col=col,kind=kind,depth=dd,PX=PX,PN=PN,PC=PC,PK=PK,names=list(MT),MT=np.stack(list(MT.values())),recess=recess)
print('done',nD,round(time.time()-T0,1))

import numpy as np,numba as nb,cv2
from gnm.shape import gnm_numpy as G
def model(): return G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD)
def imgs(): return [cv2.imread(f'face/{i}.jpg') for i in range(1,6)]+[cv2.imread('back.jpg')]
@nb.njit(cache=True)
def raster(p,z,tri,H,W):
  ids=np.full((H,W),-1,np.int32); zb=np.full((H,W),1e9)
  for t in range(len(tri)):
    a,b,c=tri[t]; ax,ay=p[a];bx,by=p[b];cx,cy=p[c]
    d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
    if abs(d)<1e-9: continue
    for y in range(max(0,int(np.floor(min(ay,by,cy)))),min(H-1,int(np.ceil(max(ay,by,cy))))+1):
      for x in range(max(0,int(np.floor(min(ax,bx,cx)))),min(W-1,int(np.ceil(max(ax,bx,cx))))+1):
        v=((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; w=((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d
        if v<-1e-6 or w<-1e-6 or v+w>1+1e-6: continue
        zz=z[a]*(1-v-w)+z[b]*v+z[c]*w
        if zz<zb[y,x]: zb[y,x]=zz; ids[y,x]=t
  return ids,zb
def skinmask(im,i):
  h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((h[...,0]<22)&(h[...,1]>70)&(h[...,2]>55)).astype(np.uint8)
  m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
  if i in(0,5): m[:,1:]|=m[:,1:][:,::-1]
  cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)
  o=np.zeros_like(m); cv2.drawContours(o,[c],-1,1,-1); return o

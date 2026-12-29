import numpy as np,json,base64,gzip
from gnm.shape import gnm_numpy as G
d=np.load('dots.npz'); C=d['C']; ctr=np.array([0,.275,.02]); sc=.2
b=lambda a:base64.b64encode(a.tobytes()).decode()
q=lambda x,s:np.clip(np.round(x/s*32767),-32767,32767).astype('<i2')
tri=d['tri']; used=np.zeros(len(tri),bool); used[np.unique(d['ti'])]=True; used|=d['occ']
mt=d['MT']; ms=float(np.abs(mt).max())
B8=np.round(d['B'][:,1:]*255).astype(np.uint8)
o=dict(n=len(d['ti']),m=len(d['PX']),nv=len(C),nt=len(tri),ctr=ctr.tolist(),sc=sc,ms=ms,names=d['names'].tolist(),
 V=b(q(C-ctr,sc)),M=b(q(mt,ms)),T=b(tri.astype('<u2')),O=b(d['occ'].astype(np.uint8)),
 I=b(d['ti'].astype('<u2')),B=b(B8),C=b(np.round(d['col']).astype(np.uint8)),D=b(np.clip(np.round(d['depth']*1e5),-800,800).astype('<i2')),
 PX=b(q(d['PX']-ctr,sc)),PN=b(np.round(d['PN']*127).astype(np.int8)),PC=b(np.round(d['PC']).astype(np.uint8)),PK=b(d['PK'].astype(np.uint8)))
s=json.dumps(o,separators=(',',':')); open('data.json','w').write(s); print(len(s)/1e6,'MB',o['n'],o['m'],o['names'])

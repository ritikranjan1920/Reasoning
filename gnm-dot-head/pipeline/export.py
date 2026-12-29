"""Write dot_head.ply (all dots, coloured) and dot_head_gnm.npz (GNM parameters + dot bindings)."""
import sys,numpy as np
from gnm.shape import gnm_numpy as G
o=sys.argv[1]; d=np.load('dots.npz'); q=np.load('refined.npz'); C,tri=d['C'],d['tri']
f=np.cross(C[tri[:,1]]-C[tri[:,0]],C[tri[:,2]]-C[tri[:,0]]); vn=np.zeros_like(C)
for k in range(3): np.add.at(vn,tri[:,k],f)
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
ti,B=d['ti'],d['B']; P=(C[tri[ti]]*B[...,None]).sum(1); N=(vn[tri[ti]]*B[...,None]).sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; P=P-N*d['depth'][:,None]
X=np.vstack([P,d['PX']]); NN=np.vstack([N,d['PN']]); c=np.round(np.vstack([d['col'],d['PC']])).astype('u1')
a=np.empty(len(X),dtype=[(n,'<f4') for n in('x','y','z','nx','ny','nz')]+[(n,'u1') for n in('red','green','blue')])
for i,n in enumerate('xyz'): a[n]=X[:,i]; a['n'+n]=NN[:,i]
for i,n in enumerate(('red','green','blue')): a[n]=c[:,i]
with open(o+'/dot_head.ply','wb') as h:
  h.write(('ply\nformat binary_little_endian 1.0\nelement vertex %d\n'%len(a)+''.join(f'property float {n}\n' for n in('x','y','z','nx','ny','nz'))+''.join(f'property uchar {n}\n' for n in('red','green','blue'))+'end_header\n').encode()); h.write(a.tobytes())
np.savez_compressed(o+'/dot_head_gnm.npz',identity=q['id'].astype('f4'),expression=q['ex'][0].astype('f4'),dot_triangle=ti.astype('i4'),dot_barycentric=B.astype('f4'),dot_depth=d['depth'].astype('f4'),dot_rgb=c[:len(ti)],prop_xyz=d['PX'].astype('f4'),prop_normal=d['PN'].astype('f4'),prop_rgb=c[len(ti):],prop_kind=d['PK'].astype('u1'))
# round trip: rebuild the dots from the saved file with GNM alone
z=np.load(o+'/dot_head_gnm.npz'); g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD)
v=g(identity=z['identity'],expression=z['expression']); p=(v[g.triangles[z['dot_triangle']]]*z['dot_barycentric'][...,None]).sum(1)
e=np.linalg.norm(p-(C[tri[ti]]*B[...,None]).sum(1),axis=1); print('round trip max error mm',e.max()*1e3,'dots',len(p),'+',len(d['PX']))
import trimesh; print('ply reads back',trimesh.load(o+'/dot_head.ply').vertices.shape)

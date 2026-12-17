import bpy as b,numpy as np
from pathlib import Path
C=Path(__file__).resolve().parent/'cache'
def arr(ob,field,n=3,t='f4'):
 a=np.empty((len(ob),n),t);ob.foreach_get(field,a.ravel());return a
out=[];faces=[];offset=0
for o in b.context.scene.objects:
 if o.type!='MESH' or o.name.startswith(('Carved','Plane')):continue
 print(o.name,len(o.data.vertices),flush=True)
 m=o.data;m.calc_loop_triangles()
 p=arr(m.vertices,'co');n=arr(m.vertices,'normal')
 ix=arr(m.loop_triangles,'vertices',3,'i4')
 if o.name=='Milkfrog':
  a=arr(m.color_attributes['Tint'].data,'color',4)
  np.savez(C/'closed.npz',p=p,n=n,tint=a,idx=ix)
 else:
  M=np.array(o.matrix_world);r=M[:3,:3]
  x=p@r.T+M[:3,3]+[0,float(np.load(C.parents[1]/'Pearl/origin458.npy')[1]),0]
  N=n@np.linalg.inv(r)
  col=next(t for t in o.active_material.node_tree.nodes if t.type=='BSDF_PRINCIPLED').inputs[0].default_value
  out.append(np.c_[x,N,np.tile([*col[:3],8 if o.name.startswith(('Ferrule','Socket')) else 45],(len(p),1))])
  faces.append(ix+offset);offset+=len(p)
np.savez(C/'ring.npz',v=np.vstack(out).astype('f4'),idx=np.vstack(faces).astype('i4'))

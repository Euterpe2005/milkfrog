import bpy as b,numpy as np,time
from pathlib import Path
D=Path(__file__).resolve().parent; C=D/'cache';S=b.context.scene;O=b.data.objects
root=O['Walk path'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
hinge=O['Push • hinge'];S.frame_set(1);rest=hinge.matrix_world.inverted()
dep=b.context.evaluated_depsgraph_get()
moving=[skin]+[o for o in skin.users_collection[0].objects if o.type=='MESH' and o!=skin]+[o for o in O if o.name.startswith(('Wing','Breast'))]
def fetch(ar,p,n):
 r=np.empty((len(ar),n),np.float32 if p!='vertices' else np.int32);ar.foreach_get(p,r.ravel());return r
def triangles(m):
 m.calc_loop_triangles();return fetch(m.loop_triangles,'vertices',3)
def color(o,m):
 a=m.color_attributes.get('Tint')
 return fetch(a.data,'color',4)[:,:3] if a else np.tile(o.active_material.diffuse_color[:3],(len(m.vertices),1))
def vert(o,init=False):
 e=o.evaluated_get(dep);m=e.data
 if init:
  code=1 if o==skin else 2 if o.name.startswith(('Pupil','Iris','Rim')) else 3 if o.name.startswith(('Tongue','Smile')) else 4
  return np.c_[color(o,m),np.full(len(m.vertices),code)],triangles(m)
 M=np.array(e.matrix_world,np.float32)
 p=fetch(m.vertices,'co',3);n=fetch(m.vertices,'normal',3)
 return np.c_[p@M[:3,:3].T+M[:3,3],n@np.linalg.inv(M[:3,:3])]
v=[];ix=[];off=0
for o in moving:
 x,y=vert(o,True);v.append(x);ix.append(y+off);off+=len(x)
np.savez(C/'actor.npz',col=np.vstack(v).astype('f4'),idx=np.vstack(ix))
info=[];now=time.time()
bodycount=off-sum(len(o.data.vertices) for o in moving if o.name.startswith(('Wing','Breast')))
for c in b.context.view_layer.layer_collection.children:
 if c.name[:2] in ('02','03','07','08','09'):c.exclude=True
dep=b.context.evaluated_depsgraph_get()
for mouth in [O['Smile'],O['Tongue']]:
 for mod in mouth.modifiers:mod.show_viewport=False
print('count',off,bodycount,flush=True)
with open(C/'actor.bin','wb') as file:
 for f in range(1,1825):
  if f in [1345,1609]:
   for mouth in [O['Smile'],O['Tongue']]:
    for mod in mouth.modifiers:mod.show_viewport=True
  S.frame_set(f);cam=S.camera
  M=cam.calc_matrix_camera(dep,x=3840,y=2160)@cam.matrix_world.inverted()
  if f==1 or f<313 or 406<=f<852 or f>=1345:
   pts=np.vstack([vert(o) for o in moving])
  else:
   pts[bodycount:]=np.vstack([vert(o) for o in moving[1:] if o.name.startswith(('Wing','Breast'))])
  assert len(pts)==off
  pts.tofile(file)
  if f in (1,31,58,99,157,275,462,558,741):
   np.save(C/('sample%d.npy'%f),np.array(info[-1]) if False else np.array([*np.array(M).ravel(),*cam.location,*np.array(hinge.matrix_world@rest).ravel(),*root.location,*list(rig.matrix_world@rig.pose.bones['Foot1'].head),*list(rig.matrix_world@rig.pose.bones['Foot-1'].head)]))
  feet=[list((rig.matrix_world@rig.pose.bones['Foot'+s].head)) for s in ['1','-1']]
  info.append([*np.array(M).ravel(),*cam.location,*np.array(hinge.matrix_world@rest).ravel(),*root.location,*feet[0],*feet[1]])
  if f%120==0 or f==1:print('baked',f,off,cam.name,time.time()-now,flush=True)
np.save(C/'camera.npy',np.float32(info))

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
import sys
mode=sys.argv[-1]
if mode=='init':
 np.savez(C/'actor.npz',col=np.vstack(v).astype('f4'),idx=np.vstack(ix))
 for na,sh in [('camera.npy',(1824,44)),('actor.bin',(1824,off,6))]:
  if na.endswith('bin'):buf=np.memmap(C/na,mode='w+',dtype='f4',shape=sh)
  else:buf=np.lib.format.open_memmap(C/na,mode='w+',dtype='f4',shape=sh)
  del buf
info=np.load(C/'camera.npy',mmap_mode='r+')
buf=np.memmap(C/'actor.bin',mode='r+',dtype='f4',shape=(1824,off,6))
now=time.time()
for c in b.context.view_layer.layer_collection.children:
 if c.name[:2] in ('02','03','07','08','09'):c.exclude=True
dep=b.context.evaluated_depsgraph_get()
if mode=='trial':
 frames=[109,291,439,456,481,506,570,1762]
elif mode=='init':
 frames=[39,69,109,136,210,291,414,431,439,449,456,462,470,476,481,489,498,506,528,570,691,743,809,923,1034,1203,1346,1513,1762]
else:frames=range(int(sys.argv[-2]),int(sys.argv[-1])+1)
if mode!='init' and max(frames)<1609:
 for mouth in [O['Smile'],O['Tongue']]:
  for mod in mouth.modifiers:mod.show_viewport=False
for j,f in enumerate(frames):
 S.frame_set(f);cam=S.camera
 M=cam.calc_matrix_camera(dep,x=3840,y=2160)@cam.matrix_world.inverted()
 if f<=856 or f>=1345 or mode=='init':
  pts=np.vstack([vert(o) for o in moving])
  buf[f-1]=pts
 elif f<=980:
  pts=np.vstack([vert(o) for o in moving if o.name.startswith(('Wing','Breast'))])
  buf[f-1,-len(pts):]=pts
 feet=[list(rig.matrix_world@rig.pose.bones['Foot'+s].head) for s in ['1','-1']]
 info[f-1]=[*np.array(M).ravel(),*cam.location,*np.array(hinge.matrix_world@rest).ravel(),*root.location,*feet[0],*feet[1]]
 if j%80==0 or (mode=='init' and f==456):
  print('Frame',f,'wrist',tuple(round(t,4) for t in rig.matrix_world@rig.pose.bones['Wrist1'].head),cam.name,round(time.time()-now,2),flush=True)
info.flush();buf.flush()
print('Complete',mode,len(frames),time.time()-now,flush=True)

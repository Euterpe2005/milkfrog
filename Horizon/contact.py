import bpy as b, numpy as np,time
from mathutils import Euler,Matrix,Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache'
S=b.context.scene; O=b.data.objects;rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
action=rig.animation_data.action
for l in action.layers:
 for st in l.strips:
  for cb in st.channelbags:
   for s in ['1','-1']:
    keys=sorted([fc for fc in cb.fcurves if fc.data_path=='pose.bones["Step'+s+'"].rotation_euler'],key=lambda fc:fc.array_index)
    basis=rig.data.bones['Step'+s].matrix_local.to_3x3()
    for x,y,z in zip(*(fc.keyframe_points for fc in keys)):
     A=(basis.transposed()@Euler((x.co.y,y.co.y,z.co.y)).to_matrix()@basis).to_euler()
     x.co.y,y.co.y,z.co.y=A
    for fc in keys:fc.update()
    print('channels',len(keys),basis,flush=True)
S.frame_set(2);S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'Horizon.blend'))
# Isolate the rig in memory for the contact pass, leaving the saved scene intact.
for c in b.context.view_layer.layer_collection.children:
 if c.name[:2]!='01':c.exclude=True
for o in list(skin.users_collection[0].objects):
 if o not in (skin,rig,O['Walk path']):o.hide_viewport=True
dep=b.context.evaluated_depsgraph_get()
nv=len(np.load(C/'actor.npz')['col']);count=len(skin.data.vertices)
buf=np.memmap(C/'actor.bin',mode='r+',dtype='f4',shape=(1824,nv,6))
info=np.load(C/'camera.npy');t0=time.time()
p=np.empty((count,3),'f4');n=np.empty_like(p)
for i in range(1,741):
 if 313<=i<493:continue
 S.frame_set(i)
 e=skin.evaluated_get(dep)
 m=e.data
 M=np.array(e.matrix_world,'f4')
 m.vertices.foreach_get('co',p.ravel());m.vertices.foreach_get('normal',n.ravel())
 buf[i-1,:count,:3]=p@M[:3,:3].T+M[:3,3];buf[i-1,:count,3:]=n@M[:3,:3].T
 for j,s in [(38,'1'),(41,'-1')]:info[i-1,j:j+3]=rig.matrix_world@rig.pose.bones['Foot'+s].head
 if i%60==0 or i==1:print(i,info[i-1,38:],time.time()-t0,flush=True)
 if i in (60,180,312,540,660,740):
  buf.flush();np.save(C/'camera.npy',info)
  (C/'contact.txt').write_text(str(i))
for j in [38,41]:
 a=info[:312,j:j+3];ok=np.abs(a[:,2]-.089)<.00001
 print('stance delta',np.max(np.abs(np.diff(a,axis=0)[ok[1:]&ok[:-1]])))

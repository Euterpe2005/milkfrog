import bpy as b,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
C=D/'cache'
sys.path.insert(0,str(D))
from touch import tilted
S=b.context.scene
O=b.data.objects
shots=np.load(C/'shots.npy');assert shots.shape==(2688,19)
g=O['Hero • grasp and release'];skin=O['Mallow • continuous skin']
assert len(g.data.shape_keys.key_blocks)==92 and S.frame_end==2688
print(S.sequence_editor.strips[0].frame_final_duration,S.sequence_editor.strips[0].sound.packed_file is not None,flush=True)
for frame in [1,343,405,406,437,458,478,490,497,498,740,827,828,1169,1396,1623,1844,1845,2004,2209,2413,2473,2590,2688]:
 S.frame_set(frame)
 cam=S.camera
 err=np.linalg.norm(np.array(cam.matrix_world.translation)-shots[frame-1,16:19])
 print(frame,cam.name,'camera offset',round(err,6),'skin',skin.hide_render,'grip',g.hide_render,'key',g.data.shape_keys.eval_time,flush=True)
 assert skin.hide_render==(406<=frame<=497) and skin.hide_render!=g.hide_render
 assert err<.12
print('Geometry',sum(len(o.data.polygons) for o in S.objects if o.type=='MESH'),'faces',flush=True)
ring=np.load(C/'ring.npz');hoop=ring['v'][:5120,:3]
ix=ring['idx'];ix=ix[np.max(ix,axis=1)<5120]
bv=BVHTree.FromPolygons(hoop.tolist(),ix.tolist(),all_triangles=True)
grip=np.load(C/'grip.npz');v=np.memmap(C/'grip.bin',dtype='f4',mode='r',shape=(92,len(grip['col']),6))
base=v[52,:,:3];inside=(base[:,0]>.499)&(base[:,1]>-.889)&(base[:,2]>1.276)&(base[:,2]<1.795)
idx=grip['idx'];tri=idx[np.any(inside[idx],axis=1)]
roi,sub=np.unique(tri.ravel(),return_inverse=True);sub=sub.reshape(-1,3).tolist()
camera=np.load(C/'camera.npy')
hits=[]
for i in range(406,498):
 m=camera[i-1,19:35].reshape(4,4)@tilted(i)
 pts=(v[i-406,roi,:3]-m[:3,3])@m[:3,:3]
 count=len(bv.overlap(BVHTree.FromPolygons(pts.tolist(),sub,all_triangles=True)))
 if count:hits.append((i,count))
print('Hand vs main hoop over 92 frames',hits,flush=True)
print('Validation complete',flush=True)

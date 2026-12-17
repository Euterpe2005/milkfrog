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
shots=np.load(C/'longshots.npy');assert shots.shape==(9288,19)
g=O['Hero • grasp and release'];skin=O['Mallow • continuous skin']
assert len(g.data.shape_keys.key_blocks)==92 and S.frame_end==9288
print(S.sequence_editor.strips[0].frame_final_duration,S.sequence_editor.strips[0].sound.packed_file is not None,flush=True)
from cut import cuts,inner
from ocean import migration,valley,cycle_phase
assert 'The Tide Keeper' not in O
assert len(S.timeline_markers)==44
cranes=list(b.data.collections['Mistfall | Passage of the cranes'].objects)
assert len(cranes)==48
assert all(len(o.data.shape_keys.key_blocks)==3 for o in cranes)
print('Cranes',len(cranes),'with paired strokes')
koi=[O['Koi | '+name] for name in ['Vermilion','Yamabuki','Silver']]
assert all(len(ob.data.shape_keys.key_blocks)==18 for ob in koi)
print('Koi',len(koi),'with tail and fin poses')
wheels=[O['Orrery | Meridian %d'%i] for i in range(1,6)]
assert len(wheels)==5 and len([o for o in O if 'Hillside thickets' in o.name])==6
print('Orrery',len(wheels),'independent meridians')
assert S.render.resolution_x==3840 and S.render.resolution_y==2160 and S.render.fps==48
assert S.sequence_editor.strips[0].frame_final_duration==S.frame_end
assert S.sequence_editor.strips[0].sound.packed_file
print('Camera beats',len(S.timeline_markers),'frame rate',S.render.fps,'resolution',S.render.resolution_x,S.render.resolution_y)
pod=[O['Migration • matriarch'],O['Migration • companion 1'],O['Migration • companion 2'],O['Migration • At daybreak'],O['Migration • Homeward']]
groups=[(7441,8444),(7441,8444),(7441,8444),(601,1299),(8445,9072)]
print('Whale',len(pod[0].data.vertices),'points',len(pod[0].data.shape_keys.key_blocks),'deformation poses')
for k in range(3):
 assert len(pod[k].data.shape_keys.key_blocks)==18
 assert len(pod[k].data.vertices)>120000
assert len(set(o.data.name for o in pod[:3]))==3
maxerr=[0.,0.]

probes=set(dict(cuts()))|{1117,1285,1453,1609,2053,8601}
for frame in sorted(probes|set([601,774,843,908,945,986,1012,1300,7544,7685,7826,8171,8399,8446,8456,8473,8680,8924,9072,1,71,132,196,258,306,312,343,405,406,437,458,478,490,497,498,740,827,828,1169,1396,1623,1844,1845,2004,2400,2401,3265,3744,3745,4561,4897,5281,5665,5689,5788,5857,6097,6949,7441,7897,8444,8445,8809,9073,9200,9288])):
 S.frame_set(frame)
 cam=S.camera
 assert all(o.hide_render!=(2401<=frame<=3744) for o in wheels)
 assert all(o.hide_render!=(4897<=frame<=6096) for o in koi)
 assert all(o.hide_render!=((456<=frame<=3744) or (6097<=frame<=9072)) for o in cranes)
 if 456<=frame<=3744 or 6097<=frame<=9072:
  assert all(0.<=o.data.shape_keys.key_blocks[1].value<1.04 for o in cranes)
 for k,(o,(lo,hi)) in enumerate(zip(pod,groups)):
  assert o.hide_render != (lo<=frame<=hi),(frame,k,o.hide_render)
  if not o.hide_render:
   if k<3:
    matrix=migration((frame-1)/48.,k)
    phase=cycle_phase((frame-7441)/48.,k)
   else:
    matrix=valley(frame if k==3 else frame-6044)
    phase=cycle_phase((frame-(1 if k==3 else 7441))/48.)
   shift=np.max(abs(matrix-np.asarray(o.matrix_world)))
   value=(o.data.shape_keys.eval_time-10.)*.1
   error=abs((value-phase+8.)%16.-8.)
   maxerr[0]=max(maxerr[0],float(shift));maxerr[1]=max(maxerr[1],float(error))
   assert shift<.039 and error<.02,(frame,k,shift,error)
 err=np.linalg.norm(np.array(cam.matrix_world.translation)-shots[frame-1,16:19])
 print(frame,cam.name,'camera offset',round(err,6),'skin',skin.hide_render,'grip',g.hide_render,'key',g.data.shape_keys.eval_time,flush=True)
 assert skin.hide_render==((406<=frame<=497) or (2401<=frame<8445))
 assert g.hide_render!=(406<=frame<=497)
 if 458<=frame<=760:
  m=np.load(C/'camera.npy')[frame-1,19:35].reshape(4,4)
  assert abs(O['Push • hinge'].rotation_euler.z-np.arctan2(m[1,0],m[0,0]))<.001
 assert err<.12
print('Max whale transform and phase errors',maxerr,flush=True)
print('Geometry',sum(len(o.data.polygons) for o in S.objects if o.type=='MESH'),'faces',flush=True)
ring=np.load(C/'ring.npz');hoop=ring['v'][:5120,:3]
ix=ring['idx'];ix=ix[np.max(ix,axis=1)<5120]
bv=BVHTree.FromPolygons(hoop.tolist(),ix.tolist(),all_triangles=True)
# Verify the published animation directly, even after removing regeneration files.
keys=g.data.shape_keys.key_blocks
assert not g.data.shape_keys.use_relative
# Ten shape-key units correspond to one timeline frame. Blender stores
# accumulated key times in floating point, so measure the error in frames.
print('Peak grip timing error in frames',max(abs(k.frame/10.-j) for j,k in enumerate(keys)),flush=True)
nv=len(g.data.vertices)
positions=np.empty((nv,3),dtype='f4')
def read_pose(j):
 block=keys[j]
 assert len(block.data)==nv and abs(block.frame/10.-j)<.0001, (j,block.frame)
 block.data.foreach_get('co',positions.ravel())
 assert np.isfinite(positions).all()
 return positions
base=read_pose(52)
inside=(base[:,0]>.499)&(base[:,1]>-.889)&(base[:,2]>1.276)&(base[:,2]<1.795)
indices=np.empty(len(g.data.loops),dtype='i4')
g.data.loops.foreach_get('vertex_index',indices)
assert len(indices)==len(g.data.polygons)*3
idx=indices.reshape(-1,3)
tri=idx[np.any(inside[idx],axis=1)]
roi,sub=np.unique(tri.ravel(),return_inverse=True);sub=sub.reshape(-1,3).tolist()
assert len(roi)>0 and sub
ref=None
if (C/'grip.bin').exists() and '--embedded' not in sys.argv:
 with np.load(C/'grip.npz') as gr:
  source=gr['idx'];col=gr['col']
 keep,order=np.unique(source[np.all(col[source,3]==1,axis=1)].ravel(),return_inverse=True)
 assert len(keep)==nv and np.array_equal(order.ravel(),indices)
 ref=np.memmap(C/'grip.bin',dtype='f4',mode='r',shape=(92,len(col),6))
camera=np.load(C/'camera.npy')
hits=[]
for i in range(406,498):
 m=camera[i-1,19:35].reshape(4,4)@tilted(i)
 pose=read_pose(i-406)
 if ref is not None:assert np.array_equal(pose,ref[i-406,keep,:3]),i
 pts=(pose[roi]-m[:3,3])@m[:3,:3]
 count=len(bv.overlap(BVHTree.FromPolygons(pts.tolist(),sub,all_triangles=True)))
 if count:hits.append((i,count))
print('Embedded hand animation checked',nv,'vertices x 92 poses, tested triangles',len(sub),flush=True)
if ref is not None:print('All 92 embedded position arrays match the renderer cache exactly.',flush=True)
print('Hand vs main hoop over 92 frames',hits,flush=True)
assert not hits
print('Validation complete',flush=True)

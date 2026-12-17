import bpy as b,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
C=D/'cache'
sys.path.insert(0,str(D))
from touch import tilted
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
assert not hits
print('Validation complete',flush=True)

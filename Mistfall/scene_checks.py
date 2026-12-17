"""Validate contact points, shot pitch and movement in the archived scene arrays."""
from pathlib import Path
import numpy as np
C=Path(__file__).resolve().parent/'cache'
def roots():
 total=0
 for path in sorted(C.glob('green-*.npz')):
  name=path.stem.removeprefix('green-')
  with np.load(path) as g:
   ids=g['faces'];bary=g['bary'].astype('f8')
   v=g['v'];n=len(ids)
  stems=v[v[:,9]==102,:3][:n*12].reshape(n,2,6,3).astype('f8').mean(axis=2)
  probe=(.912*stems[:,0]+.126*stems[:,1])/1.038
  with np.load(C/(name+'.npz')) as ground:
   points=ground['v'][ground['idx'][ids],:3].astype('f8')
  anchors=np.einsum('ki,kij->kj', bary,points)
  err=np.linalg.norm(probe-anchors,axis=1)
  assert np.all(bary>0) and np.max(abs(bary.sum(axis=1)-1)) < 2e-7
  assert err.max()<.00005
  total+=n
  print(name,n,'trunks, largest base contact error %.7f'%err.max())
 print('Total confirmed terrain intersections',total)
def cameras():
 v=np.load(C/'longshots.npy')
 i=np.load(C/'shots.npy')
 assert np.array_equal(np.r_[i[:2400],np.load(C/'voyage.npy'),i[2400:]],v)
 fwd=v[:,12:15].astype('f8')
 fwd/=np.linalg.norm(fwd,axis=1,keepdims=True)
 tilt=-np.degrees(np.arcsin(np.clip(fwd[:,2],-1,1)))
 speed=48*np.linalg.norm(np.diff(v[:,16:19],axis=0),axis=1)
 ang=48*np.degrees(2*np.arcsin(.5*np.linalg.norm(np.diff(fwd,axis=0),axis=1)))
 for name,a,b in [('City',1845,2400), ('Garden',5665,5856),('Temple',6949,7440),('Cloud sea and return',7441,9042)]:
  r=slice(a-1,b-1)
  print(name,'pitch down %.1f to %.1f degrees, angular speed peak %.3f deg/s, min speed %.4f'%(tilt[r].min(),tilt[r].max(),ang[r].max(),speed[r].min()))
 print('Steepest camera pitch down %.2f degrees at frame %d'%(tilt.max(),tilt.argmax()+1))
 turn=np.diff(ang[7440:9041])
 print('Whale tracking largest frame-to-frame angular speed change %.4f deg/s at frame %d'%(abs(turn).max(),abs(turn).argmax()+7443))
def fish():
 from koi import posed_fish,shoal,beat
 from scipy.spatial import cKDTree
 verts=np.load(C/'koi.npz')['v'][:,:3].astype('f8')
 top,closest,when=-10.,100.,-1
 for f in range(4897,6097):
  school=[]
  # All vertices while the fish fill the frame. Use every 23rd vertex for
  # distance tests, retaining all vertices for the waterline check.
  for k in range(3):
   m=shoal((f-1)/48.,k)
   posed=posed_fish(verts,beat(f,k))@m[:3,:3].T+m[:3,3]
   top=max(top,posed[:,2].max())
   school.append(posed[::23])
  for i,j in [(0,1),(0,2),(1,2)]:
   a,b=school[i],school[j]
   low=np.maximum(0.,np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0)))
   if np.linalg.norm(low)>=closest:continue
   distance=cKDTree(a).query(b,distance_upper_bound=closest)[0].min()
   if distance<closest:closest=distance;when=f
 print('Highest koi vertex %.6f, nominal pond height 2.95, closest sampled separation %.6f at frame %d'%(top,closest,when))
 assert top<2.95 and closest>.01

def entry():
 # Verify the clearance of the doorway and surrounding vines from each of
 # the actual hand cameras, including a margin at the edge of the frame.
 from touch import tilted
 shots=np.load(C/'longshots.npy').astype('f8')
 motion=np.load(C/'camera.npy')[:,19:35].reshape(-1,4,4).astype('f8')
 theta=np.degrees(np.unwrap(np.arctan2(motion[:,1,0],motion[:,0,0])))
 push=theta[457:665]
 print('Push begins at %.3f deg and reaches %.3f deg, peak speed %.4f deg/s'%
       (push[0],push[-1],48*np.diff(push).max()))
 assert np.all(np.diff(push)>0.) and np.max(np.abs(np.diff(push,2)))<.03
 with np.load(C/'bower.npz') as data:
  canopy=data['v']
 leaves=canopy[canopy[:,9]==90,:3]
 # All points within the 2.8-unit near section of the view have a smaller
 # Euclidean distance than this radius, including the motion of the camera.
 leaves=leaves[np.linalg.norm(leaves-shots[450,16:19],axis=1)<6.]
 near=np.inf
 for f in range(406,498):
  m=shots[f-1,:16].reshape(4,4)
  t=leaves@m[3,:3]+m[3,3]
  ids=np.flatnonzero((t>.03)&(t<min(near,4.)))
  if not len(ids):continue
  xy=leaves[ids]@m[:2,:3].T+m[:2,3]
  inside=ids[(abs(xy)<t[ids,None]*1.015).all(axis=1)]
  if len(inside):near=min(near,t[inside].min())
 print('Near vine vertices within the first 2.8 units of the grip view, frames 406-497:',0 if near>2.8 else 'review')
 assert near>2.8
 # A tiny difference between the armature's original hinge tail and the
 # clamped spline only occurs after the whole door has left the frame.
 door=np.load(C.parents[1]/'UHD/cache/door.npz')['v'][:,:3]
 skin=np.load(C.parents[1]/'Horizon/cache/inlay.npz')['v'][:,:3]
 brace=np.load(C/'ring.npz')['v'][:,:3]
 for f in range(759,829):
  r=tilted(f)
  points=np.vstack([door,skin,brace@r[:3,:3].T+r[:3,3]])
  m=shots[f-1,:16].reshape(4,4)@motion[f-1]
  edge=points@(m[0,:3]+m[3,:3])+m[0,3]+m[3,3]
  assert edge.max()<0.,(f,edge.max())
 print('Door assembly fully outside the left camera plane from 759 through 828')

if __name__=='__main__':
 entry()
 roots()
 cameras()
 fish()
 print('Scene checks complete')

import numpy as np
from math import sin,cos,exp
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def tilted(i):
 u=max(0,i-480)/48
 a=.069*ease((i-458)/20)+(.094*(1-cos(u*10)*exp(-u*4.6)) if u>0 else 0)
 m=np.eye(4);m[1:3,1:3]=[[cos(a),-sin(a)],[sin(a),cos(a)]]
 p=np.array([.67,-.226,1.773]);m[:3,3]=p-m[:3,:3]@p
 return m

def full():
 from pathlib import Path
 from scipy.spatial import cKDTree
 C=Path(__file__).resolve().parent/'cache'
 actor=np.load(C/'actor.npz');closed=np.load(C/'closed.npz')
 cut=np.load(C/'camera.npy')
 poses=np.memmap(C.parents[1]/'Tide/cache/actor.bin',mode='r',dtype='f4',shape=(1824,len(actor['col']),6))
 assert poses[496,0,0]!=0
 base=poses[457]
 point=closed['p'].copy();point[:,1]-=1.09
 dist,ids=cKDTree(base[:,:3]).query(point)
 col=actor['col'][ids].copy()
 inside=(point[:,0]>.515)&(point[:,1]>-.832)&(point[:,2]>1.263)&(point[:,2]<1.77)
 blend=np.clip((point[inside,1]+.592)/.221,0,1)
 blend=(blend*blend*(3.-2.*blend))[:,None]
 col[inside,:3]=col[inside,:3]*(1-blend)+np.array([.09,.054,.029])*blend
 print('Transfer',np.sum(inside),np.max(dist[~inside]),flush=True)
 tri=closed['idx']
 np.savez(C/'grip.npz',idx=tri,col=col)
 data=np.memmap(C/'grip.bin',mode='w+',dtype='f4',shape=(92,len(col),6))
 def sm(t):
  t=np.clip(t,0,1);return t*t*(3-2*t)
 pivot=np.array([.67,-.226,1.773])
 R=np.array([[1,0,0],[0,cos(.265),sin(.265)],[0,-sin(.265),cos(.265)]])
 center=pivot-R[:,2]*.148
 bottom=center-R[:,2]*.148
 local=point[inside].astype('f8')
 wt=sm((local[:,1]+.69)/.247)[:,None]
 rigid=(base[:,0]>.565)&(base[:,1]>-.395)&(base[:,2]>1.401)&(base[:,2]<1.689)
 flex=local-bottom
 def move(p,T):return p@T[:3,:3].T+T[:3,3]
 tris=tri[np.any(inside[tri],axis=1)]
 roi,sub=np.unique(tris.ravel(),return_inverse=True)
 sub=sub.reshape(-1,3)
 for i in range(406,498):
  cur=poses[i-1];H=cut[i-1,19:35].reshape(4,4);T=H@tilted(i)
  v=cur[ids].copy()
  # Estimate the moving hand basis from skinned vertices distal to the wrist.
  b=base[rigid,:3].astype(float);a=cur[rigid,:3].astype(float)
  u,d,vt=np.linalg.svd((b-b.mean(0)).T@(a-a.mean(0)))
  Q=u@vt
  bind=ease((i-414)/32)*(1-ease((i-482)/15))
  uncurl=(.56+.44*ease((i-413)/18))*(1-ease((i-444)/13))+ease((i-478)/10)
  opened=local.copy()
  x,y,z=flex.T
  h=.148-np.sqrt(np.maximum(.001,.148**2-x**2))
  phi=np.arctan2(y,z-h)
  rad=np.hypot(y,z-h)
  # Open the curl by varying curvature at fixed arc length.
  curve=1.-.82*uncurl
  arc=.048*(1./curve-1.)
  roll=np.maximum(phi,0.)
  turn=roll*curve
  below=sm((-phi-1.34)/1.49)*sm((y+.11)/.068)
  opened[:,1]+=(rad+arc)*np.sin(turn)-rad*np.sin(roll)-.012*below*uncurl
  opened[:,2]+=(rad+arc)*(np.cos(turn)-1)-rad*(np.cos(roll)-1)-.012*below*uncurl
  opened[:,2]+=.034*uncurl*sm((phi+1.05)/1.98)
  opened[:,1]-=.029*uncurl*sm((phi-.24)/2.8)
  # Soften both corners of the web and taper the exposed tips.
  tipMask=sm((phi-.53)/1.74)
  opened[:,1]-=.024*uncurl*tipMask*(x/.066)**2
  opened[:,0]-=.143*tipMask*x
  free=(opened-b.mean(0))@Q+a.mean(0)
  shift=.276*(1-ease((i-423)/26))+.323*ease((i-481)/18)
  target=move(opened-[0,shift,0],T)
  tip=free*(1-bind)+target*bind
  pts=v[inside,:3]*(1-wt)+tip*wt
  # Carry the forearm to the palm on one continuous centreline.
  blendArm=ease((i-417)/29)*(1-ease((i-483)/14))
  basis=T[:3,:3]
  def centre(t):
   return np.array([.648+.023*sm((t+.838)/.402),t,1.53-.012*np.exp(-((t+.72)/.12)**2)+.009*sm((t+.677)/.175)])
  def anchored(t):
   return move(centre(t)-[0,shift,0],T)
  m=local[:,1]
  u=sm((m+.823)/.403)[:,None]
  A0=centre(-.819)
  start=cur[ids[inside][np.abs(m+.819)<.008],:3].mean(0)
  correction=start-anchored(-.819)
  # Redistribute the bend along the entire forearm, with a smooth taper.
  dest=move(opened-[0,shift,0],T)+correction*(1-u)
  w=(blendArm*sm((m+.829)/.117))[:,None]
  pts=pts*(1-w)+dest*w
  # Preserve the thumb's gap, let the dorsal surface fair over the wrist.
  if blendArm>0.:
   blendD=sm((m+.592)/.133)*sm((-.30-m)/.067)*sm((z-.022)/.061)
   pts[:,2]-=blendArm*blendD*.003
  # Maintain clearance from the swinging bar as the web closes.
  A=T[:3,:3]@R;origin=move(center,T)
  rel=(pts-origin)@A
  radial=rel.copy();radial[:,1]=0
  surf=radial*(.148/np.maximum(.00001,np.linalg.norm(radial,axis=1)))[:,None]
  diff=rel-surf;r=np.linalg.norm(diff,axis=1)
  pts+=diff@A.T*np.maximum(0,.02042/np.maximum(.000001,r)-1)[:,None]
  v[inside,:3]=pts
  p=v[roi,:3];a,b,c=p[sub].transpose(1,0,2)
  n=np.cross(b-a,c-a)
  acc=sum(np.stack([np.bincount(sub[:,j],weights=k,minlength=len(p)) for k in n.T],1) for j in range(3))
  valid=inside[roi];norm=acc/np.maximum(.0000000001,np.linalg.norm(acc,axis=1,keepdims=True))
  for _ in range(12):
   smoothed=norm[sub].sum(axis=1)
   smoothNormals=sum(np.stack([np.bincount(sub[:,j],weights=k,minlength=len(p)) for k in smoothed.T],1) for j in range(3))
   norm[valid]=smoothNormals[valid]/np.maximum(.0000000001,np.linalg.norm(smoothNormals[valid],axis=1,keepdims=True))
  v[roi[valid],3:]=norm[valid]
  data[i-406]=v
  if i%4==2 or np.sum(r<.02):print(i,round(float(r.min()-.02),5),np.sum(r<.02),round(float(np.linalg.norm(a-b,axis=1).max()),4),flush=True)
 data.flush()
if __name__=='__main__':full()

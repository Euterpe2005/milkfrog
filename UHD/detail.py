from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent/'cache'
r=np.random.default_rng(516)
a=np.load(D/'cedars.npz');p=a['v']
lim=(p[:,1]>-9)&(p[:,1]<6)&(p[:,2]>.04)&(p[:,4]>.06)
base=p[lim]
s=r.choice(len(base),58000)
spray=base[s,:3]+r.normal(size=(len(s),3))*[.096,.096,.061]
size=r.uniform(.02,.081,(len(s),1))
col=base[s,3:6]*r.uniform(.68,1.45,(len(s),1))
col[r.random(len(s))<.17]*=[2.2,1.33,.34]
theta=r.uniform(0,6.28,(len(s),1))
v=np.c_[np.cos(theta),np.sin(theta),r.uniform(-.19,1.5,len(s))]*size
w=np.c_[-np.sin(theta),np.cos(theta),r.uniform(-.1,.31,len(s))]*size*.36
leaf=np.stack([spray-w,spray+w,spray+v],1).reshape(-1,3)
data=np.c_[leaf,np.repeat(col,3,axis=0),np.full(len(leaf),17)]
np.savez(D/'brush.npz',v=data.astype('f4'),idx=np.arange(len(data),dtype='i4').reshape(-1,3))
# Timberwork, railings, lattices and tiled ridges
verts=[];index=[]
def beam(a,b,w,c):
 v=np.array(a);d=np.array(b)-v;d/=np.linalg.norm(d)
 right=np.cross(d,[0,0,1] if abs(d[2])<.93 else [0,1,0])
 right*=w/np.linalg.norm(right);up=np.cross(d,right)
 start=len(verts)
 for pt in [a,b]:
  for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]:verts.append([*(pt+right*x+up*y),*c,13])
 for i in range(4):
  j=(i+1)%4
  index.extend([[start+i,start+j,start+j+4],[start+i,start+j+4,start+i+4]])
dark=[.056,.024,.015];red=[.24,.039,.014];gold=[.69,.38,.097]
for x,y,z,r,n in [(6.8,32,2.8,2.32,5),(3.6,32,2.7,1.03,3),(10.,31.,2.6,1.24,3),(-7.,20.,1.85,1.,3)]:
 for j in range(n):
  w=r*(1-.56*j/n)
  def pt(a,d,h):return np.array([x+np.cos(a)*w*d,y+np.sin(a)*w*d,z+h*w])
  for k in range(32):
   a=k*np.pi/16;b=a+np.pi/16
   for h,d,rad,c in [(.1,.81,.025,red),(.27,.81,.011,gold),(.12,.601,.017,dark),(.325,.601,.016,dark),(.535,.601,.022,dark),(.607,.71,.026,red),(.718,.895,.024,dark)]:
    beam(pt(a,d,h),pt(b,d,h),w*rad,c)
   beam(pt(a,.81,.1),pt(a,.81,.29),w*.012,red)
   if k%2==0:beam(pt(a,.64,.55),pt(a,.95,.744),w*.027,dark)
   else:beam(pt(a,.601,.1),pt(a,.601,.57),w*.021,dark)
   if k%4==0:beam(pt(a,.65,.73),pt(a,1.12,.859),w*.023,gold)
  z+=.97*w
def bridge(t,h,side):
 return np.array([-6.9+13.7*t+side*.23,20+12*t-side*.26,2+t+1.42*np.sin(t*np.pi)+h])
for s in (-1,1):
 for j in range(120):
  t=j/120.
  for z in [-.12,.21]:beam(bridge(t,z,s),bridge(t+1/120.,z,s),.023,dark)
  beam(bridge(t,-.13,s),bridge(t,.38,s),.0165,red)
  if j%4==0:beam(bridge(t,-.14,s),bridge(t+4/120.,-.48,s),.037,dark)
  beam(bridge(t,-.48,s),bridge(t+1/120.,-.48,s),.054,dark)
np.savez(D/'joinery.npz',v=np.array(verts,'f4'),idx=np.array(index,'i4'))

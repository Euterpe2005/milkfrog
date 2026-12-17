"""Feathered flight rig. Preserve the timing and depth planes of the old flock."""
from atelier import *
import atelier
from scipy.spatial import cKDTree
from ocean import migration,posed,cycle_phase
old=np.load(C/'flock.npz')['v']
keys=np.sort(np.unique(old[:,7],return_index=True)[1])
assert len(keys)==48
centres=[];phases=[];cohorts=[];wings=[]
Z=V([0.,0.,1.])
def panelbird(points,tint,wing=False):
 p=V(points)
 h=np.minimum(1.,abs(p[:,:,1])*.93) if wing else np.zeros(p.shape[:2])
 panel(center+w*p,np.stack([h,h*0+phase,h*0+g+.1*tint],axis=2),49)
def sphere(q,r,tint):
 v=np.linspace(-1.569,1.569,10)[:,None];a=np.linspace(0,tau,15)[None,:]
 panelbird(V(q)+V(r)*np.stack([np.cos(v)*np.cos(a),np.cos(v)*np.sin(a),np.sin(v)+a*0],2),tint)
def stem(x,y,a,b,tint):
 d=unit(V(y)-V(x));r=unit(np.cross(d,Z));q=np.cross(d,r)
 t=np.linspace(0,tau,9)[:,None]
 rim=np.cos(t)*r+np.sin(t)*q
 panelbird([V(x)+rim*a,V(y)+rim*b],tint)
for i in keys:
 body=old[i:i+54,:3]
 center=.5*(body.min(0)+body.max(0));phase=float(old[i,7]);g=int(old[i,8])
 w=float(np.ptp(body[:,0])/.685)
 centres.append(center);phases.append(phase);cohorts.append(g);wings.append(w)
 count=len(atelier.verts)
 sphere([0.,0.,0.],[.367,.098,.109],1)
 sphere([.237,0.,-.031],[.221,.061,.064],2)
 stem([-.211,0,.031],[-.454,0,.094],.069,.032,1)
 stem([-.454,0,.094],[-.657,0,.136],.039,.034,3)
 sphere([-.667,0,.131],[.078,.055,.047],1)
 sphere([-.674,0,.166],[.046,.043,.021],4)
 stem([-.726,0,.125],[-.902,0,.106],.023,.0021,5)
 for sign in (-1,1):
  stem([.24,.029*sign,-.05],[.704,.059*sign,-.064],.014,.0046,3)
  s=np.linspace(.0,1.,31)[:,None];d=np.linspace(-1.,1.,9)[None,:]
  width=(.171+.023*np.sin(3.*s))*(1.-s**4)
  a=-.124*np.sin(4.7*s)+.081*s
  h=.089*np.sin(pi*s)+.03*(1.-d*d)
  panelbird(np.stack([a+width*d,sign*(s*.99+.029+d*0),h+.019-.056*d*s],2),1,True)
  for j in range(14):
   root=.14+j*.062
   t=np.linspace(0,1.,7)[:,None];u=np.linspace(-1,1,4)[None,:]
   tip=.187+.063*sin(j*.76)+.102*(j>7)
   dx=-.116*sin(root*4.7)+.064+t*tip
   reach=root+.037*u*(1.-t**4)+t*(.023+.112*root**5)
   hh=.093*sin(pi*root)+.064-.136*t**1.74-.019*u*u
   panelbird(np.stack([dx+.019*u,sign*reach,hh],2),3 if j>7 else 2,True)
 for a in atelier.verts[count:]:
  a[:,9]=49
  a[:,3:6]=unit(a[:,3:6])
  # The relative Y and Z coordinates place each hinge at the flight muscle.
  a[:,6]=np.where(a[:,6]>.0,np.clip(abs(a[:,1]-center[1])/w,0.,1.),0.)
before=np.vstack(atelier.verts)
phaseIndex=np.searchsorted(np.sort(np.array(phases)),before[:,7])
mapped=np.argsort(np.array(phases))[phaseIndex]
pivot=np.column_stack([np.array(wings)[mapped],before[:,1:3]-np.array(centres)[mapped,1:3]]).astype('f4')
save('cranes')
with np.load(C/'cranes.npz') as a:
 verts=a['v'];faces=a['idx']
assert len(verts)==len(pivot)
np.savez(C/'cranes.npz',v=verts,idx=faces,flight=pivot)
# Verify the flight path against the posed whale skin, including the flippers.
if __name__=='__main__':
 v=np.load(C/'whale.npz')['v'][:,:3].astype('f8')
 p=np.array(centres);g=np.array(cohorts);ph=np.array(phases)
 closest=np.ones((3,len(p)))*1.e5
 hit=np.zeros_like(closest)
 for f in range(7398,8494,2):
  t=(f-1)/48.
  q=p+np.array([12.-1.25*(t-155),32.,15.])
  q[g==1,1]-=1.96
  q[:,2]+=.41*np.sin(.61*19+g*3.)+.086*np.sin(1.11*19+ph)+.036*np.sin((t-50)*6.11+ph)
  for k in range(3):
   mat=migration(t,k)
   x=(q-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T
   if np.min(np.linalg.norm(x/[9.,6.,3.],axis=1))>1.18:continue
   local=posed(v[::27],cycle_phase(t-155,k)*np.pi/8)
   gap=cKDTree(local).query(x)[0]*np.linalg.norm(mat[:3,0])-np.array(wings)*1.217
   hit[k,gap<closest[k]]=f
   closest[k]=np.minimum(closest[k],gap)
 print('Approximate minimum margin to sampled skin',closest.min(),np.unravel_index(closest.argmin(),closest.shape),hit.flat[closest.argmin()],flush=True)

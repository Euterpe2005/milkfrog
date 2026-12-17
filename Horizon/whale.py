from atelier import *
from scipy.interpolate import PchipInterpolator as P
# Long soft profile from rounded rostrum to narrow caudal peduncle
a=np.array([[0,.012,.02,.06],[.012,.54,.25,.07],[.04,.946,.51,.066],[.091,1.22,.83,.08],[.155,1.38,1.08,.092],[.24,1.49,1.275,.036],[.31,1.47,1.37,0],[.414,1.29,1.326,-.015],[.55,.938,1.025,.0],[.68,.601,.722,.041],[.78,.348,.473,.026],[.897,.183,.281,-.032],[.947,.194,.154,-.046],[.98,.037,.03,-.067]])
spline=P(a[:,0],a[:,1:],axis=0)
def skin(t,theta,out=.0):
 t,theta=np.broadcast_arrays(t,theta);r=spline(t);z=np.sin(theta);u=np.cos(theta)
 return np.stack([6.91-14*t,u*(r[...,0]+out),r[...,2]+z*(r[...,1]+out)],-1)
t=np.linspace(0,.98,184)[:,None];theta=np.linspace(0,tau,121)[None,:]
x=skin(t,theta)
al=np.broadcast_to(np.array([.019,.086,.128]),x.shape).copy()
al+=np.clip((-np.sin(theta)-.24-.14*np.cos(24*t))*4,0,1)[...,None]*np.array([.38,.474,.446])
panel(x,al,30)
for s in [-1,1]:
 def side(t,ang,d=.0):
  p=skin(np.array(t),np.array(ang),d);p[...,1]*=s;return p
 # Pleated throat, lips, tubercles and eye socket
 for j in range(15):
  u=j/15
  v=np.linspace(.014+.04*u,.474-.121*u,38)
  chain(side(v,-.154-1.412*u-.386*np.sin(v*5.48)*(1-u),.006),.012,[.092,.19,.218],31)
 t=np.linspace(.001,.214,34)
 chain(side(t,-.082-.115*np.sin(10*t),.002),.031,[.004,.009,.013],31)
 chain(side(t,-.041-.115*np.sin(10*t),.019),.011,gold,33)
 eye=side(.213,-.063,.008)
 ball(eye,[.172,.074,.137],[.006,.022,.05],31,24)
 ball(eye+[.023,s*.057,0],[.083,.031,.082],gold,33,20)
 ball(eye+[.033,s*.083,0],[.046,.018,.057],[.006,.009,.018],31,15)
 for j in range(55):
  t=U(.019,.183);ang=U(.052,1.56);rad=U(.017,.05)
  ball(side(t,ang),[rad*1.2,rad,rad],[.039,.144,.17],30,6)
 for j in range(205):
  t=U(.033,.879);ang=U(.019,1.55);r=U(.004,.027)
  ball(side(t,ang,.005),[r*1.2,r,r],gold if j%6 else [.24,.99,1],33,6)
 # Extended sickle fins, with scalloped leading edge and tapered tail flukes
 for tail in [False,True]:
  v=np.linspace(0,1,59)[:,None];a=np.linspace(0,tau,27)[None,:];g=np.sin(v*pi)
  if not tail:
   W=.10+.565*(1-v)**.6+.176*g+.041*np.sin(v*72)
   X=3.41-4.11*v+W*np.cos(a)*(1-v**8);Y=s*(1.08+3.18*v-.71*v**3+.13*np.cos(a)*v);Z=-.18-2.1*v+1.57*v**3+.196*np.sin(a)*(1-v**3)+.21*np.cos(a)
  else:
   W=(.296+.79*g**.67)*(1-v**5)
   X=-6.345-.161*v-1.33*v**2+W*np.cos(a);Y=s*(.03+2.81*v+.064*np.cos(a));Z=.02+.62*v**2-.079*v+.168*np.sin(a)*(1-v**2)+.16*g*np.cos(a)
  p=np.stack([X,Y,Z],-1)
  c=np.broadcast_to(np.array([.028,.127,.168]),p.shape).copy()
  c+=np.clip(-np.sin(a)*4,0,1)[...,None]*np.array([.41,.51,.52])
  panel(p,c,32 if not tail else 30)
  chain(p[:,0,:],.016,gold,33)
  for j in range(70):
   rad=U(.009,.024);pt=p[rng.integers(3,56),rng.integers(0,26)]
   ball(pt,[rad]*3,[.46,.92,1],33,6)
 # Pattern of gold and blue bioluminescent streaks
 for j in range(5):
  t=np.linspace(.32+j*.045,.88,44)
  chain(side(t,.4+.13*j+.19*np.sin(12*t+j*.42),.001),.0095,gold if j%2 else [.19,.78,.86],33)
# Dorsal fin
v=np.linspace(0,1,22)[:,None];a=np.linspace(0,tau,23)[None,:]
panel(np.stack([-1.9-1.07*v+.93*np.cos(a)*(1-v)**2,.161*np.sin(a)*(1-v),.74+.68*v+np.cos(a)*.039],-1),[.02,.083,.146],30)
save('whale')
src=np.load(C/'whale.npz')['v'];x,y,z=src[:,:3].T
u=np.clip((6.91-x)/14,0,1)
amp=.11+1.68*u**2.96
out=[]
for j in range(16):
 a=tau*j/16
 p=src[:,:6].copy()
 angle=(.025+.41*u**3)*np.cos(a-u*5.56)
 fin=np.maximum(0,abs(y)-1.35)*(x>-.75)
 p[:,2]+=amp*np.sin(a-u*5.56)+fin*.31*np.sin(a+.72)
 p[:,1]+=.38*np.sin(a*.0+a-u*5.56+1.35)*u**2
 p[:,0]-=.167*u**3*np.sin(a*2)
 p[:,3]=src[:,3]*np.cos(angle)-src[:,5]*np.sin(angle)
 p[:,5]=src[:,5]*np.cos(angle)+src[:,3]*np.sin(angle)
 out.append(p)
np.save(C/'swim.npy',np.array(out,'f4'))

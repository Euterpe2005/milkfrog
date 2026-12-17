"""World-space animation for the two valley traversals and the highland pod."""
from math import sin,cos,pi
import numpy as np
def transform(position,yaw,pitch,bank,scale):
 a,b,c=cos(bank),cos(pitch),cos(yaw);d,e,g=sin(bank),sin(pitch),sin(yaw)
 m=np.eye(4);m[:3,3]=position
 m[:3,:3]=np.array([[b*c,d*e*c-a*g,a*e*c+d*g],[b*g,d*e*g+a*c,a*e*g-d*c],[-e,d*b,a*b]])*scale
 return m

# Match the two sets by one fixed similarity. Rendering both cameras through the
# same transform keeps the animal's projected nose, flippers and tail coincident.
scale_ratio=1.18/1.066
handoff=1004./48.
valley_origin=np.array([-8.65,27.8,8.48])
summit_origin=np.array([11.26,61.56,24.15])
def to_highland(p):
 return (np.asarray(p)-valley_origin)*scale_ratio+summit_origin
def to_valley(p):
 return (np.asarray(p)-summit_origin)/scale_ratio+valley_origin
def hermite(a,b,da,db,s,length):
 return (1.+2.*s)*(1.-s)**2*a+s*s*(3.-2.*s)*b+length*s*(1.-s)*((1.-s)*da-s*db)
def lead(u):
 v=u-handoff
 th=.87*v+.34
 dy=.32*.87*cos(.34)
 if v>=0:
  pos=valley_origin+np.array([1.744*v,-.22*v-.034*v*v,.548*v-.017*v*v+.32*(sin(th)-sin(.34))])
  yaw=-.095-.026*v
  pitch=-.204+.017*v
 else:
  s=u/handoff
  x=hermite(-13.93,11.26,1.19,1.744*scale_ratio,s,handoff)
  y=hermite(53.1,61.56,.504,-.22*scale_ratio,s,handoff)
  z=hermite(13.19,24.15,.935,.548*scale_ratio,s,handoff)+.94*sin(s*2.*pi)**3+.32*scale_ratio*(sin(th)-sin(.34))
  pos=to_valley([x,y,z])
  yaw=hermite(.29,-.095,.036,-.026,s,handoff)
  pitch=hermite(-.208,-.204,.025,.017,s,handoff)+.192*sin(s*pi)**2
 return pos,yaw,pitch-.093*cos(th),.158*sin(v*.673-.14)
def valley(local):
 # Classify by the centre frame. Negative shutter offsets on frame 2401
 # already belong to the returning whale, well past the first traversal.
 if local<2400.5:
  u=(local-827.)/48.
  pos=(-12.24+3.62*u,26.3-.72*u+.13*sin(.72*u),7.52+.51*u+.33*sin(1.02*u-.47))
  return transform(pos,-.19+.046*cos(.81*u),-.116-.084*cos(1.02*u-.47),.17*sin(.77*u+.37),1.038)
 return transform(*lead(handoff+(local-2401.)/48.),1.066)

def migration(t,k):
 u=t-155.
 if k==0:
  p,y,a,b=lead(u)
  return transform(to_highland(p),y,a,b,1.18)
 # The younger whale stays in the lower far channel. The outrider crosses
 # higher in the light rather than sitting directly atop the lead animal.
 x=[0,-2.34+1.31*u,-16.56+.73*u][k]
 y=[0,66.36+.18*u,77.5+.213*u][k]
 z=[0,15.24+.287*u-.011*u*u,25.2+.844*u-.008*u*u][k]
 z+=.428*sin(.757*u+.96*k)
 yaw=[0.,.162,.318][k]+.065*cos(u*.31+k*1.32)
 pitch=-.18+.0081*u-.09*cos(u*.757+k*.96)
 roll=.217*sin(u*.51+k*1.27)-.058*cos(.706*u)
 return transform((x,y,z),yaw,pitch,roll,[1.18,.53,.84][k])

def cycle_phase(t,k=0):
 return t*(3.57+.177*k)+2.13*k+.34*sin(t*.69+1.9*k)
def swim(program,t,k=0):
 program['stroke']=float(cycle_phase(t,k)*pi/8.)

def posed(points,a):
 # Same parametric skin as the vertex shader, for editable shape keys.
 p=points.copy()
 x,y,z=points.T
 u=np.clip((6.91-x)/14.,0.,1.)
 f=np.clip((abs(y)-1.31)/2.87,0,1)*np.clip((x+1.25)/.94,0,1)
 bend=u**2.93
 phi=a-u*5.56
 p[:,2]+=(.087+1.54*bend)*np.sin(phi)+.646*f*np.sin(a+.72)+.216*f*f*np.sin(2.*a-1.39)
 p[:,1]+=.31*np.sin(phi+1.35)*u*u
 p[:,0]-=.157*bend*np.sin(a*2.-.31)+f*.13*np.cos(a+.72)
 return p

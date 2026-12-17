import numpy as np
from math import sin,cos,pi,tau
def smooth(x):
 u=max(0.,min(1.,x));return u*u*(3-2*u)
def interp(t,arr):
 v=np.array(arr[0][1:],float)
 for a,b in zip(arr,arr[1:]):v+=smooth((t-a[0])/(b[0]-a[0]))*(np.array(b[1:])-a[1:])
 return v
def pose(t,name):
 if name=='whale':
  u=t-20
  pos=(-13.62+2.082*u,27.9-.25*u-.039*u*u,8.12+.568*u-.017*u*u+.305*sin(t*1.12))
  rot=(.181*sin(u*.59)-.077,-.161+.059*sin(t*1.1),-.15-.017*u)
  scale=1.04
 elif name=='festival':
  pos=(.33*sin(t*.17),0,.176*(t-21));rot=(0,0,0);scale=1.
 else:
  side=-1 if name=='wing0' else 1 if name=='wing1' else 0
  pos=interp(t,[(0,-.91,-9.31,1.34),(1.66,-1.12,-5.54,2.13),(3.21,.53,-3.37,2.62),(4.52,1.16,-1.96,1.89),(6.57,.72,-.34,1.84),(7.1,.685,-.30,1.865),(7.54,.685,-.30,1.865),(8.41,.086,-.241,1.924),(9.61,.0,-.26,1.948),(10.34,.25,-.594,2.39),(11.48,.92,.79,2.45),(14.04,-1.13,4.57,2.89),(18,2.65,10.62,4.92),(20,8.8,14.62,8.2),(31,-3.41,8.14,4.5),(33.5,-1.14,5.47,2.47),(35,-.582,4.988,2.16),(36.03,-.403,4.869,2.187),(36.67,-.244,4.891,2.456),(37.28,.439,4.973,2.676),(38,1.05,5.06,2.82)])
  land=smooth((t-6.48)/.49)*(1-smooth((t-7.42)/.45))
  pos[2]+=(.084*sin(6*t)+.031*cos(9*t))*(1-land)*(1-.45*smooth((t-6)/.49))
  rot=(.11*sin(t*4),.34*cos(t*3.12),side*(.46+.638*sin(25.7*t+.171*sin(3.1*t)))*(1-.74*land)+.21*sin(t*2))
  scale=.858-.372*smooth((t-32)/1.5)
  if t>32:rot=(rot[0],rot[1],rot[2]+pi)
 return pos,rot,scale
def matrix(t,name):
 p,(a,b,c),k=pose(t,name);x,y,z=cos(a),cos(b),cos(c);u,v,w=sin(a),sin(b),sin(c)
 m=np.eye(4);m[:3,3]=p;m[:3,:3]=np.array([[y*z,u*v*z-x*w,x*v*z+u*w],[y*w,u*v*w+x*z,x*v*w-u*z],[-v,u*y,x*y]])*k
 return m


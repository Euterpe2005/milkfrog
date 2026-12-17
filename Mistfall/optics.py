import numpy as np
from math import sin,pi
def shots(cut):
 def unit(a):return a/np.linalg.norm(a)
 def camera(i,loc,target,lens):
  z=unit(np.array(loc)-target);x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
  m=np.eye(4);m[:3,:3]=np.array([x,y,z]);m[:3,3]=-m[:3,:3]@loc
  f=lens/18.
  proj=np.array([[f,0,0,0],[0,f*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  cut[i-1,:16]=(proj@m).ravel();cut[i-1,16:19]=loc
 for i in range(313,406):
  t=(i-313)/93
  camera(i,[1.19-.35*t,-1.69+.31*t,1.56+.29*t],np.array([.67-.415*t*t,-.2,1.746+.114*t]),52+2*t)
 for i in range(406,498):
  t=(i-406)/92
  u=t*t*(3.-2.*t)
  camera(i,[1.854-.106*t,-1.941+.163*t,1.985+.157*u],np.array([.597+.066*u,-.508+.392*u,1.287+.254*(1.-(1.-t)**3)]),39.+8.*u)
 for i in range(1345,1609):
  t=(i-1345)/264
  camera(i,[-.49+.59*t,.764-.49*t,2.044+.62*t],np.array([.08+t*2.276,8.46,4.031+1.72*t]),18.56-3.41*t)
 return cut

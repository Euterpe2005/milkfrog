import numpy as np
from scipy.interpolate import CubicSpline
from math import sin,cos,pi
# Output frames 828..1844 take a continuous dive past the falls and rise over the inner city.
FIRST=828
LAST=1844
EXTRA=864
def route(cut):
 p=cut[FIRST-2,16:19]
 def unit(v):return v/np.linalg.norm(v)
 view=cut[FIRST-2,:16].reshape(4,4)
 aim=unit(view[3,:3])
 lens=18*np.linalg.norm(view[0,:3])
 # time, eye XYZ, aim XYZ, roll, focal length
 keys=np.array([
 [0,*p,*(p+aim*8),0,lens],
 [1.,1.16,5.87,4.55,.55,14.,4.99,1.,21.4],
 [2.6,-1.29,10.76,3.14,-4.,18.5,1.45,5.1,19.],
 [4.35,-3.69,14.76,1.49,-3.86,20.1,1.61,-6.6,17.8],
 [5.8,-1.56,19.6,1.11,.45,26.21,2.3,-7.8,17.6],
 [7.25,-.59,25.91,2.01,-.21,34.1,2.69,1.63,16.7],
 [8.7,-1.66,32.7,3.59,-6.,41.81,8.61,5.81,18.],
 [10.3,-6.58,40.52,7.89,-10.56,49.2,11.68,2.51,18.5],
 [11.87,-9.74,48.2,10.47,-10.65,58.2,10.09,0.,18.],
 [13.55,-10.46,57.7,8.94,-12.61,70.,4.85,-2.6,18.],
 [15.22,-11.79,66.44,5.38,-13.83,75.35,4.73,1.71,17.8],
 [16.81,-13.68,75.46,4.34,-14.22,84.7,5.74,1.,16.16],
 [18.3,-13.66,82.6,8.95,-16,102,13.5,-2.5,17.4],
 [19.86,-14.42,85.42,17.53,-16,110.,14.44,-1.3,15.22],
 [21.2,-14.77,86.39,22.79,-16,110.,13.73,0.,13.64]])
 interp=CubicSpline(keys[:,0],keys[:,1:],bc_type='natural')
 a=np.zeros((LAST-FIRST+1,19),'f4')
 for j in range(len(a)):
  t=(j+1)/48;v=interp(t);loc=v[:3];tar=v[3:6];r=v[6]*pi/180;f=v[7]/18
  z=unit(loc-tar);x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
  m=np.eye(4);m[:3,:3]=np.array([x*cos(r)+y*sin(r),y*cos(r)-x*sin(r),z])
  m[:3,3]=-m[:3,:3]@loc
  proj=np.array([[f,0,0,0],[0,f*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  a[j,:]=[*((proj@m).ravel()),*loc]
 return a

import numpy as np
from scipy.interpolate import CubicSpline
from math import sin,cos,pi
# Output frames 828..1844 take a continuous dive past the falls and rise over the inner city.
FIRST=828
SUMMIT=1844
LAST=2400
EXTRA=1420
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
 a=np.zeros((SUMMIT-FIRST+1,19),'f4')
 for j in range(len(a)):
  t=(j+1)/48;v=interp(t);loc=v[:3];tar=v[3:6];r=v[6]*.108*pi/180;f=v[7]/18
  z=unit(loc-tar);x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
  m=np.eye(4);m[:3,:3]=np.array([x*cos(r)+y*sin(r),y*cos(r)-x*sin(r),z])
  m[:3,3]=-m[:3,:3]@loc
  proj=np.array([[f,0,0,0],[0,f*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  a[j,:]=[*((proj@m).ravel()),*loc]
 # Cut to a crane high above the palace axis and drift back along the canal.
 overhead=[]
 for t in np.linspace(0.,1.,LAST-SUMMIT):
  angle=.49-.364*t
  tilt=np.radians(20.5+7.*t)
  z=np.array([sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)])
  x=np.array([cos(angle),sin(angle),0.]);y=np.cross(z,x)
  loc=np.array([-16.,107.,12.45])+z*(54.+6.*t)
  f=(18.6-1.85*t)/18.
  m=np.eye(4);m[:3,:3]=np.array([x,y,z]);m[:3,3]=-m[:3,:3]@loc
  proj=np.array([[f,0,0,0],[0,f*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  overhead.append([*((proj@m).ravel()),*loc])
 return np.vstack([a,overhead])

def stabilize(cut,course):
 from scipy.ndimage import gaussian_filter1d as smooth
 rows=np.vstack([cut[497:827,:19],course[:SUMMIT-FIRST+1]])
 # Blend headings in world space across the crane rise and both bridge approaches.
 def blur(x,s):
  n=4*s
  a=np.concatenate([2*x[:1]-x[n:0:-1],x,2*x[-1:]-x[-2:-n-2:-1]])
  return smooth(a,s,axis=0)[n:-n]
 loc=blur(rows[:,16:19],9)
 for i in range(240):
  t=i/240;w=(1-t)**3
  loc[i]+=[.68*w,.79*w,.378*w]
 view=rows[:,:16].reshape(-1,4,4)
 f=blur(np.linalg.norm(view[:,0,:3],axis=1),22)
 direction=rows[:,12:15].copy()
 for i in range(240):
  t=i/240;w=(1-t)**3
  direction[i]=np.array([.336*w,0.+4.23*t-1.*(1-t),1.34+.8*t])-loc[i]
  direction[i]/=np.linalg.norm(direction[i])
 # Suppress alternating pans while retaining the approach to each landmark.
 forward=blur(direction,29)
 roll=blur(view[:,0,2]/f,18)
 for i,(eye,d) in enumerate(zip(loc,forward)):
  z=-d/np.linalg.norm(d);x=np.cross([0,0,1.],z);x/=np.linalg.norm(x)
  y=np.cross(z,x);r=roll[i]
  m=np.eye(4);m[:3,:3]=np.array([x*cos(r)+y*sin(r),y*cos(r)-x*sin(r),z])
  m[:3,3]=-m[:3,:3]@eye
  proj=np.array([[f[i],0,0,0],[0,f[i]*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  rows[i]=[*((proj@m).ravel()),*eye]
 cut[497:827,:19]=rows[:330];course[:SUMMIT-FIRST+1]=rows[330:]
 return course

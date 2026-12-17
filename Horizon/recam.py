from math import *
import numpy as np
def cameras(i):
 if i<406:
  t=(i-313)/93
  return (1.21-.36*t,-1.67+.3*t,1.36+.45*t),(.67-.409*t*t,-.2,1.56+.276*t),52+2*t
 if i<1345:
  t=(i-981)/364
  return (-6.63+7.8*t,11.69+4.73*t,4.13+3.04*t),(-11.1+16.4*t,31.5,7.52+7.33*t),27-7.1*t
 t=(i-1345)/264
 return (-.63+.68*t,.33-.26*t,1.49+.21*t),(.15+t*1.68,8.46,4.56+1.09*t),19.5-2.65*t
if __name__=='__main__':
 from pathlib import Path
 C=Path(__file__).parent/'cache';a=np.load(C/'camera.npy')
 def unit(u):return u/np.linalg.norm(u)
 for i in list(range(313,406))+list(range(981,1609)):
  loc,tar,lens=cameras(i)
  z=unit(np.array(loc)-np.array(tar));x=unit(np.cross([0,0,1],z));y=np.cross(z,x);M=np.eye(4)
  M[:3,:3]=np.array([x,y,z]);M[:3,3]=-M[:3,:3]@loc
  F=lens/18
  proj=np.array([[F,0,0,0],[0,F*16/9,0,0],[0,0,-1.00017309,-.09000779],[0,0,-1,0]])
  a[i-1,:16]=(proj@M).ravel();a[i-1,16:19]=loc
 np.save(C/'camera.npy',a)
 print(len(a),'frames')

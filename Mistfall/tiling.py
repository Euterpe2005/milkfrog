"""Smooth the repeat boundary of the shared procedural material field."""
import numpy as np
def tile(path):
 img=np.fromfile(path,dtype='u1').reshape(1024,1024,4).astype('f4')
 # Offset patches cross the outer boundaries. The internal join in each
 # rolled patch has zero weight wherever the original field is intact.
 mean=img.mean((0,1),keepdims=True)
 v=img-mean
 for dim in (0,1):
  coord=(np.arange(len(img),dtype='f4')+.5)/len(img)
  t=np.minimum(1.,np.minimum(coord,1.-coord)/.127)
  t=(t*t*t*(10.+t*(-15.+6.*t))).reshape((-1,1,1) if dim==0 else (1,-1,1))
  v=(v*t+np.roll(v,len(img)//2,axis=dim)*(1.-t))/np.sqrt(t*t+(1.-t)**2)
 return np.rint(np.clip(v+mean,0.,255.)).astype('u1')
if __name__=='__main__':
 from pathlib import Path
 p=Path(__file__).resolve().parents[1]/'UHD/cache/noise.bin'
 for a in (np.fromfile(p,'u1').reshape(1024,1024,4),tile(p)):
  for axis in (0,1):
   b=np.moveaxis(a.astype('f4'),axis,0)
   print(axis,'repeat mean',abs(b[0]-b[-1]).mean(0).round(2),'internal mean',abs(np.diff(b,axis=0)).mean((0,1)).round(2))

"""Bake a multi-scale field of warm light from emissive geometry in the two cities."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
C=Path(__file__).resolve().parent/'cache'
shape=(160,512,384)
light=np.zeros(shape,'f4')
def splat(p,w):
    vox=((p+[60,-8,4])*4).astype(int)
    ok=((vox>=0)&(vox<shape[::-1])).all(1)
    np.add.at(light,tuple(vox[ok].T[::-1]),w[ok])
for name in ['palace','meridian','quays','harbour']:
    a=np.load(C/(name+'.npz'))['v']
    t=a[a[:,9]==43].reshape(-1,4,10)
    area=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1)
    for u in [.16,.5,.84]:
        for v in [.16,.5,.84]:
            p=t[:,0,:3]*(1-u)*(1-v)+t[:,1,:3]*u*(1-v)+t[:,2,:3]*(1-u)*v+t[:,3,:3]*u*v
            splat(p,area*(.057+np.minimum(1,t[:,0,8]*1.3)**2)/9)
    bulbs=a[a[:,9]==19]
    splat(bulbs[:,:3],np.full(len(bulbs),.00186))
indirect=gaussian_filter(light,1.22)*12+gaussian_filter(light,3.9)*5
np.clip(indirect*255,0,255).astype('u1').tofile(C/'bounce.bin')
print('Illuminated voxels',np.sum(indirect>.05),np.percentile(indirect[indirect>.01],[15,50,95]))

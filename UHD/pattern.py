import numpy as np
from scipy.ndimage import zoom,gaussian_filter
from pathlib import Path
D=Path(__file__).resolve().parent/'cache'
r=np.random.default_rng(29)
def tex(n):
 a=r.normal(size=(n,n)).astype('f4')
 return zoom(a,1024/n,order=2,mode='grid-wrap')
t=[tex(2**i) for i in range(2,11)]
f=sum(.74**i*v for i,v in enumerate(t))
rock=f+.63*abs(t[1]+.6*t[2]+.46*t[3]+.28*t[4])
a=np.stack((f*.105+.5,rock*.12+.36,.5+1.28*(rock-np.roll(rock,1,axis=0)),.5+1.28*(rock-np.roll(rock,1,axis=1))),axis=-1)
np.uint8(255*np.clip(a,0,1)).tofile(D/'noise.bin')
v=gaussian_filter(r.normal(size=(128,128,128)),2.2,mode='wrap')
np.uint8(np.clip(128+v*47/v.std(),0,255)).tofile(D/'vapor.bin')

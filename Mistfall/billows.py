"""Tileable 3-D cellular noise for eroded cumulus and waterfall spray."""
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np
cache=Path(__file__).resolve().parent/'cache'
rng=np.random.default_rng(49162)
size=128
field=np.zeros((size,size,size,4),'u1')
for i,n in enumerate([5,10,21,37]):
 points=(np.indices((n,n,n)).reshape(3,-1).T+rng.uniform(.02,.98,(n**3,3)))/n
 tree=cKDTree(points,boxsize=1)
 for z in range(0,size,8):
  coords=np.indices((8,size,size)).reshape(3,-1).T
  coords[:,0]+=z
  d=tree.query((coords+.5)/size,workers=3)[0].reshape(8,size,size)
  field[z:z+8,:,:,i]=np.clip(255.-d*255*n*.974,0,255)
field.tofile(cache/'billow.bin')
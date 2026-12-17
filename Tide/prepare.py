import numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
C=Path(__file__).resolve().parent/'cache'
a=np.load(C.parents[1]/'UHD/cache/wild.npz');v=a['v'];ii=a['idx']
i=ii[v[ii[:,0],9]==10]
edges=np.vstack([i[:,[0,1]],i[:,[1,2]]])
n,c=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v))),directed=False)
x,y,z=v[:,:3].T
obstacles=(x>-31)&(x<4)&(y>55)&(y<126)&(v[:,9]==10)
mask=np.isin(c[ii[:,0]],np.unique(c[obstacles]))
mask|=(v[ii[:,0],9]==11)&(v[ii[:,0],1]>54)&(v[ii[:,0],0]<6)
np.savez(C/'wild.npz',v=v,idx=ii[~mask])
print('Reclaimed river bed',sum(mask))

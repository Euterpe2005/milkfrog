"""Rebuild the shot-independent door motion from Tide's baked actor track."""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
D=Path(__file__).resolve().parent
c=np.load(D.parent/'Tide/cache/camera.npy')
t=np.arange(458,761)
angle=CubicSpline([458,468,480,495,524,552,588,628,665,710,760],[0,1.28,5.14,11.18,29.59,48.33,72.36,92.66,98.4,98.17,97.98],bc_type='clamped')
a=np.radians(angle(t))
v=c[457:760,19:35].reshape(-1,4,4)
v[:,0,0]=v[:,1,1]=np.cos(a)
v[:,1,0]=np.sin(a)
v[:,0,1]=-np.sin(a)
v[:,0,3]=1.5*(np.cos(a)-1)
v[:,1,3]=1.5*np.sin(a)
np.save(D/'cache/camera.npy',c)

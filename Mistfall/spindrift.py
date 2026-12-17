"""Coherent entrainment and detached spray from the individual spillways."""
from functools import lru_cache
import numpy as np
valley=[(6.8,32,2.99,5.72),(-6.9,20,2.03,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4)]
temple=[(-12,38,13.54,5.25),(14,45,16.03,6.8),(-16,61,21.03,7.22),(16,66,22.61,6.33),(-6.95,78,24.11,10.07),(10.06,78,23.92,9.97)]
def particles(highland):
 rng=np.random.default_rng(173118 if highland else 38168)
 result=[]
 for i,(x,y,z,r) in enumerate(temple if highland else valley):
  # Each notch in the weir retains its own preferred run, emission speed
  # and cone of directions. Coherent packets disperse later in the fall.
  many=128 if i<3 else 62
  count=234 if i<3 else 117
  n=count*many
  band=np.repeat(rng.uniform(-.55,.23,many),count)
  lane=np.repeat(rng.uniform(.027,.124,many),count)
  dx=band+rng.normal(0.,lane*.39)
  launch=np.repeat(rng.uniform(.148,.358,many),count)
  x0=x+r*dx
  y0=y-r*(1.135-.092*dx*dx+rng.normal(.031,.027,n))
  z0=z+r*(.024+rng.normal(0,.005,n))
  vx=r*(rng.normal(.031,.037,n)+np.repeat(rng.normal(.0,.031,many),count))
  vy=-r*(launch+rng.normal(.0,.037,n))
  vz=np.clip(rng.normal(.051,.424,n),-.83,1.43)
  age=np.mod(np.repeat(rng.uniform(.0,1.,many),count)+rng.normal(0,.139,n),1.)
  life=rng.uniform(1.09,1.814,n)
  radius=rng.uniform(.00069,.00331,n)*np.clip(r*.23,.77,1.82)
  result.append(np.column_stack([x0,y0,z0,vx,vy,vz,age,life,radius,np.full(n,95.)]))
 return np.repeat(np.concatenate(result).astype('f4'),3,axis=0)

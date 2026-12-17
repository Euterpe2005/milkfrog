import numpy as np
from pathlib import Path
from math import pi,tau,sin,cos,sqrt,atan2
D=Path(__file__).resolve().parent;C=D/'cache'
rng=np.random.default_rng(7326);U=rng.uniform
V=np.array
def unit(a):return a/np.maximum(.0000001,np.linalg.norm(a,axis=-1,keepdims=True))
def grid(m,n):
 j=np.arange(m*n).reshape(m,n)[:-1,:-1].ravel()
 return np.vstack([np.stack((j,j+1,j+n),1),np.stack((j+1,j+n+1,j+n),1)])
def reset():
 global verts,indices,offset,sticks,rigs;rigs=[]
 verts=[];indices=[];offset=0;sticks=[]
reset()
def make(p,n,c,k,idx):
 global offset
 p=p.reshape(-1,3);n=n.reshape(-1,3)
 c=np.broadcast_to(c,p.shape) if np.ndim(c)<2 else np.asarray(c).reshape(-1,3)
 verts.append(np.column_stack([p,n,c,np.full(len(p),k)]).astype('f4'))
 indices.append(np.array(idx,dtype='i4')+offset);offset+=len(p)
def panel(p,c,k=18):
 p=np.array(p);n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
 make(p,n,c,k,grid(*p.shape[:2]))
def stick(a,b,w,c,k=18,w2=None):sticks.append((a,b,w,w if w2 is None else w2,c,k))
def chain(ps,w,c,k=18):
 for a,b in zip(ps,ps[1:]):stick(a,b,w,c,k)
def ball(p,size,c,k=18,n=10):
 z=np.linspace(-pi*.4999,pi*.4999,n//2+2)[:,None];a=np.linspace(0,tau,n+1)[None,:]
 r=np.stack([np.cos(a)*np.cos(z),np.sin(a)*np.cos(z),np.sin(z)+a*0],2)
 make(p+r*size,unit(r/size),c,k,grid(*r.shape[:2]))
def save(name):
 if sticks:
  a,b,w,h,c,k=map(np.array,zip(*sticks));d=unit(b-a)
  ref=np.zeros_like(d);ref[:,2]=1;ref[abs(d[:,2])>.965]=[1,0,0]
  r=unit(np.cross(d,ref));s=np.cross(d,r);n=6
  angle=np.arange(n)*tau/n+.41
  normal=r[:,None]*np.cos(angle)[None,:,None]+s[:,None]*np.sin(angle)[None,:,None]
  p=np.concatenate([a[:,None]+normal*w[:,None,None],b[:,None]+normal*h[:,None,None]],1)
  j=np.arange(n);idx=np.vstack([np.stack([j,(j+1)%n,j+n],1),np.stack([j+n,(j+1)%n,(j+1)%n+n],1)])
  ix=(np.arange(len(a))[:,None,None]*n*2+idx).reshape(-1,3)
  verts.append(np.column_stack([p.reshape(-1,3),np.tile(normal,(1,2,1)).reshape(-1,3),np.repeat(c,2*n,axis=0),np.repeat(k,2*n)]).astype('f4'))
  indices.append(ix.astype('i4')+offset)
 v=np.vstack(verts);ii=np.vstack(indices)
 assert np.isfinite(v).all()
 if rigs:
  entries=np.asarray(rigs,'f4')
  entries[:,2:4]=entries[:,2:4]*12+offset
  np.savez(C/(name+'.npz'),v=v,idx=ii,rigs=entries)
 else:np.savez(C/(name+'.npz'),v=v,idx=ii)
 print(name,len(v),len(ii),flush=True);reset()
gold=[.87,.425,.084];bronze=[.29,.118,.019];silk=[.95,.25,.035];wood=[.16,.025,.012];red=[.5,.038,.019];black=[.034,.022,.02];stone=[.16,.162,.18];teal=[.021,.108,.108];jade=[.011,.239,.24]
def lamp(p,h):
 p=V(p);ball(p,[h*.33,h*.33,h*.455],silk,19,8)
 for s in [-1,1]:
  stick(p+[0,0,h*.34*s],p+[0,0,h*.45*s],h*.251,bronze)
 stick(p-[0,0,h*.43],p-[0,0,h*.88],h*.038,red,18,h*.072)


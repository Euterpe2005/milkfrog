import numpy as np
from scipy.sparse import csr_matrix,eye
from pathlib import Path
D=Path(__file__).parent/'cache'
a=np.load(D/'rest.npz');v=a['v'];e=a['e'];w=a['w'];names=list(a['names'])
x,y,z=v.T;x=abs(x)
def sm(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
n=len(v)
A=csr_matrix((np.ones(len(e),np.float32),e.T),shape=(n,n));A=A+A.T
A=(A.multiply(.73/np.asarray(A.sum(1)))+.27*eye(n,dtype='f')).tocsr()
def heat(v,n):
 for i in range(n):v=A@v
 return v
def blend(a,b,t):return a+(b-a)*t[:,None]
# Diffusion along connected edges cannot jump the gap between an arm and the flank.
arms=w[:,[2,5]].copy()
arms*=sm((.29-np.abs(y-.026))/.11)[:,None]*sm((x-.319)/.155)[:,None]
arms=blend(arms,heat(arms,355),sm((z-1.24)/.27))
arms=heat(arms,53)
legs=w[:,[3,6]]+w[:,[4,7]]
legs*=sm((.82-z)/.16)[:,None]
legs=blend(legs,heat(legs,280),sm((z-.43)/.17))
legs=heat(legs,30)
tot=np.maximum(1,(arms+legs).sum(1))[:,None]
arms/=tot;legs/=tot
torso=np.maximum(0,1-arms.sum(1)-legs.sum(1))
head=sm((z-1.43)/.555)
hips=sm((1.315-z)/.58)
W={'Body':torso*(1-head-hips),'Look':torso*head,'Pelvis':torso*hips}
for i,s in enumerate(['-1','1']):
 lower=sm((1.465-z)/.287)
 W['Reach'+s]=arms[:,i]*(1-lower)
 W['Forearm'+s]=arms[:,i]*lower
 shin=sm((.578-z)/.268)
 foot=sm((.216-z)/.11)
 W['Step'+s]=legs[:,i]*(1-shin)
 W['Shin'+s]=legs[:,i]*(shin-foot)
 W['Foot'+s]=legs[:,i]*foot
mask=sm((z-.18)/.36)*sm((1.975-z)/.24)
back=sm((.02-y)/.18)*mask
s=heat(v,49)
v=blend(v,s,.68*mask+.32*back)
v=blend(v,heat(v,94),.60*back+.14*mask)
W['Polish']=np.maximum(.8*back,mask*(.48+.52*sm((x-.15)/.27)))
print('Weight check',len(v),min(W['Body']),np.max(abs(sum(list(W.values())[:-1])-1)))
np.savez(D/'weights.npz',v=v,**W)

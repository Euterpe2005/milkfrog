from pathlib import Path
import numpy as np
from scipy.ndimage import zoom
C=Path(__file__).resolve().parent/'cache'
rng=np.random.default_rng(442)
u=rng.uniform
tau=np.pi*2
sin=np.sin;cos=np.cos
def grid(a,b):
 I=np.arange(a*b,dtype='i4').reshape(a,b)[:-1,:-1].ravel()
 return np.vstack([np.stack([I,I+1,I+b],1),np.stack([I+b,I+1,I+b+1],1)])
def noise(m,n,j,k):
 t=rng.normal(size=(j,k))
 return zoom(t,(m/j,n/k),order=3)
def tile(m,n,j,k):
 t=noise(m,n,j,k);t[:,-1]=t[:,0]
 return t
def save(name,items):
 v=[];idx=[];off=0
 for p,c,t,i in items:
  p=p.reshape(-1,3)
  v.append(np.c_[p,c.reshape(-1,3)+p*0,np.full(len(p),t)]);idx.append(i+off);off+=len(p)
 np.savez(C/(name+'.npz'),v=np.vstack(v).astype('f4'),idx=np.vstack(idx).astype('i4'))
 print(name,off,flush=True)
rocks=[];falls=[];pines=[]
def mountain(x,y,z,r,detail=1,water=False):
 m,n=[(30,43),(76,117),(132,205)][detail]
 a=np.linspace(0,tau,n)[None,:];t=np.linspace(0,1,m)[:,None]
 height=z+u(15,26)
 # Eroded pillars, upper shelves and stratified rock strata
 w=np.interp(t,[0,.06,.145,.21,.35,.7,1],[0,.42,.83,.99,1.04,1.18,1.81])
 d=tile(m,n,5,15)*.113+tile(m,n,8,34)*.06+tile(m,n,22,56)*.029+tile(m,n,m,n)*.009
 d+=tile(m,n,38,4)*.022
 w=w*(1+d)
 if water:w=w*(1-.21*(sin(a)<-.86)*np.minimum(1,np.maximum(0,(t-.18)*6)))
 depth=np.interp(t,[0,.06,.145,.18,.24,1],[0,.012*r,.042*r,.089*r,.21*r,height])
 h=z-depth+np.minimum(1,t*7)*r*(.04*tile(m,n,9,20)+.021*tile(m,n,24,38)+.009*tile(m,n,m,n))
 h[0]=z
 X=x+r*w*cos(a)+r*t**2*u(-.54,.54);Y=y+r*w*sin(a)+r*t**2*u(-.36,.36)
 p=np.stack([X,Y,h],2);p[:,-1]=p[:,0]
 c=np.array([.144,.142,.137])*(.85+d[...,None]*1.36)
 c=np.maximum(.02,c);c[t[:,0]<.16]*=[.55,.8,.38]
 rocks.append((p,c,10,grid(m,n)[:,::-1]))
 if detail:
  count=int(r*(20 if detail==2 else 8))
  for i in range(count):
   j=rng.integers(int(.05*m),int(.206*m));k=rng.integers(n)
   if water and abs(X[j,k]-x+.16*r)<.21*r and Y[j,k]<y:continue
   pines.append((*p[j,k],u(.065,.27)*min(6,r)+.11))
 if water:
  for off,width in [(-.17,.28),(-.39,.041),(.074,.061)]:
   rows,cols=82,31
   a=np.linspace(-1,1,cols)[None,:];v=np.linspace(0,1,rows)[:,None]
   X=x+r*(off+width*a*.5*(1+.41*v)+.03*v**2)
   Y=y-r*(.55+.66*(1-np.exp(-v*33))+.17*v-.07*a*a)+noise(rows,cols,17,14)*.018
   Z=z+.025*r-(z+13)*v**1.86+noise(rows,cols,29,10)*.017
   falls.append((np.stack([X,Y,Z],2),np.stack([a+v*0,v+a*0,.63+.37*cos(a*1.57)+v*0],2),12,grid(rows,cols)[:,::-1]))
for data in [(6.8,32,2.99,5.72),(-6.9,20,2.03,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4)]:
 mountain(*data,2,True)
for d in [(-11,17,4.8,2.8),(14,23,7,3.3),(-4,44,-1,4),(2,59,4,5),(-16,55,6,5),(22,58,15,8),(-30,52,11,8),(34,52,24,9),(-21,56,13,4),(10,66,9,8),(-38,65,25,8)]:
 mountain(*d)
for i in range(100):
 y=u(48,187);ratio=u(-1.22,1.22);r=u(.025,.137)*y
 z=y*u(.04,.39)*(.18+.82*min(abs(ratio+.18)*2.04,1))+u(-4,2)
 mountain(y*ratio,y,z,r,0)
save('range',rocks);save('water',falls)

for s in (-1,1):
 for j in range(24):
  pines.append((s*u(2.18,4.98),u(.46,5.3),-.26,u(.67,3.2)))
 for j in range(18):
  pines.append((s*u(2.41,4),u(-11.5,-7.4),-.25,u(1.4,4.3)))
def timber():
 a=np.asarray(pines);n=len(a);h=a[:,3,None]
 i=np.arange(n)[:,None]
 # Asymmetrical spirals of overlapping boughs
 j=np.arange(40)[None,:];t=u(.14,.99,(n,40));ang=j*2.4+u(0,6,(n,1))
 size=(1.13-t)*u(.12,.35,t.shape)
 arr=[]
 for d,w,z in [(0,0,0),(.82,-.39,-.14),(1.18,0,.13),(.85,.39,-.1),(.44,0,.49)]:
  arr.append(np.stack((a[:,0,None]+h*size*(d*cos(ang)-w*sin(ang)),a[:,1,None]+h*size*(d*sin(ang)+w*cos(ang)),a[:,2,None]+h*(t+size*z)),2))
 p=np.stack(arr,2)
 ids=(np.arange(n*40)[:,None,None]*5+np.array([[0,4,1],[1,4,2],[2,4,3],[3,4,0]])).reshape(-1,3)
 col=(np.array([.045,.13,.065])+u(0,1,(n,1,1))*np.array([.092,.07,-.03]))*u(.55,1.35,(n,40,1))
 col=col[:,:,None,:]*np.array([.48,.79,1.25,.84,1.1])[None,None,:,None]
 tree=[(p,col,11,ids)]
 j=np.arange(4)[None,:]*1.57
 q=np.stack((a[:,0,None]+h*.017*cos(j),a[:,1,None]+h*.017*sin(j),a[:,2,None]+h*j*0),2)
 b=a[:,:3].copy();b[:,2]+=a[:,3]
 tree.append((np.concatenate([q,b[:,None,:]],1),np.array([.09,.047,.024]),11,(np.arange(n)[:,None,None]*5+np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])).reshape(-1,3)))
 save('cedars',tree)
timber()
# Jagged folded limestone inside the cave
m,n=325,391
a=np.linspace(-.19,np.pi+.19,n)[None,:];y=np.linspace(-7.65,.39,m)[:,None]
def crag():
 return noise(m,n,9,17)*.31+noise(m,n,17,42)*.17+noise(m,n,49,61)*.071+noise(m,n,100,135)*.032+noise(m,n,m,n)*.013
r=crag()+.13*sin(y*3.92+3*a)
X=(2.63+r)*cos(a);Z=(4.11+r)*sin(a);Y=y+.38*crag()
save('vault',[(np.stack([X,Y,Z],2),np.array([.105,.131,.155])*(1+.48*r[:,:,None]),5,grid(m,n))])

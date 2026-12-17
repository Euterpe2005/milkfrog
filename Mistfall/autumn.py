"""Japanese maple canopies. The branch tips are from the original valley rig."""
from atelier import *
# Preserve the 31 original branch junctions and attach every petiole.
source=np.load(D.parent/'Horizon/cache/maples.npz')
mesh=source['v'];index=source['idx']
wood=mesh[:,9]==18
branches=mesh[wood]
assert len(branches)==50*31*12
tips=branches[:,:3].reshape(50,31,2,6,3).mean(3)
stems=tips[:,1:].reshape(50,6,5,2,3)[:,:,1:,:,:].reshape(50,24,2,3)
size=(tips[:,0,1,2]-tips[:,0,0,2])/.36
# Keep the fine distant silhouettes. At the threshold each bough is a
# fluted sweep with a thicker collar and a continuous irregular taper.
far=wood.copy()
far[np.flatnonzero(wood)[:4*31*12]]=False
B=np.cumsum(far,dtype='i4')-1
make(mesh[far,:3],mesh[far,3:6],mesh[far,6:9],87,B[index[far[index[:,0]]]])
uvs=[np.zeros((far.sum(),3),'f4')]
bark=np.random.default_rng(57517)
vertical=np.array([0.,0.,1.])
knots=[]
for tree in range(4):
 for limb,(a,b) in enumerate(tips[tree]):
  level=0 if limb==0 else 1 if limb%5==1 else 2
  core=branches[(tree*31+limb)*12:][:12]
  r0=np.linalg.norm(core[0,:3]-a)*(.85,.81,.76)[level]
  r1=np.linalg.norm(core[6,:3]-b)*(.84,.76,.71)[level]
  H=(21,16,11)[level];W=(20,14,9)[level]
  d=unit(b-a)
  x=unit(np.cross(d,vertical));y=unit(np.cross(x,d))
  length=np.linalg.norm(b-a)
  amp=length*bark.uniform(.058,.168)
  t=np.linspace(0.,1.,H)[:,None]
  u=bark.uniform(0.,tau)
  bend=x*np.sin(t*pi+u)+y*(.43*np.cos(t*pi+u*2.)-.31)
  fuzz=.212*np.sin(4.27*pi*t+u)*x+.196*np.sin(5.25*pi*t+u)*y
  path=a+(b-a)*t+amp*np.sin(pi*t)*(bend+fuzz)
  if level==1:
   path[:,2:3]+=.145*length*np.sin(pi*t)*(t-.72)
   knots.append((tree,path[9].copy(),x.copy()))
  v=unit(np.gradient(path,axis=0))
  Y=unit(np.cross(x,v));X=unit(np.cross(v,Y))
  theta=tau*np.linspace(0.,1.,W+1)[None]+.327*np.sin(2.*t+u)
  n=X[:,None,:]*np.cos(theta)[:,:,None]+Y[:,None,:]*np.sin(theta)[:,:,None]
  growth=(.11*np.sin(5.*theta+1.34*t)+.067*np.cos(3*theta+u+t*3.82)+.04*np.sin(9.*theta-.61*t))
  thick=(r0*(1.-t)+r1*t)*(1.+growth+.34*np.exp(-t*21.)+.13*np.exp((t-1.)*16.))
  xyz=path[:,None,:]+n*thick[:,:,None]
  tan=np.gradient(xyz,axis=0)
  surf=unit(np.cross(tan,np.gradient(xyz,axis=1)))
  surf*=np.where((n*surf).sum(2)[:,:,None]>=0,1.,-1.)
  surf[:,0]=surf[:,-1]=unit(surf[:,0]+surf[:,-1])
  lichen=np.maximum(0.,surf[:,:,2])**3*np.maximum(0.,np.sin(3*theta+u+t*5.4))
  tone=np.array([.149,.058,.033])[None,None,:]*(.91+growth*1.72)[:,:,None]+np.array([.038,.093,.023])*lichen[:,:,None]
  make(xyz,surf,tone,87,grid(H,W+1)[:,[0,2,1]])
  uvs.append(np.zeros((H*(W+1),3),'f4'))
  if level<2:
   ball(path[-1],r1*np.array([1.23,1.22,1.24]),[.088,.031,.021],87,12)
   uvs.append(np.zeros((8*13,3),'f4'))
random=np.random.default_rng(101075)
u=random.uniform
z=V([0.,0.,1.])
def shoot(a,b,width,end,color,kind=88):
 # Small tapering branchlets have a triangular section. The camera can
 # travel all the way around a cluster without a stem disappearing.
 d=unit(b-a);right=unit(np.cross(d,z+[.002,.003,0]))
 up=unit(np.cross(right,d))
 t=tau*np.arange(3)[None,:,None]/3.
 n=right[:,None,:]*np.cos(t)+up[:,None,:]*np.sin(t)
 p=np.concatenate([a[:,None,:]+n*width[:,None],b[:,None,:]+n*end[:,None]],axis=1)
 face=V([[0,1,3],[3,1,4],[1,2,4],[4,2,5],[2,0,5],[5,0,3]])
 make(p,np.tile(n,(1,2,1)),np.repeat(color,6,axis=0),kind,(np.arange(len(a))[:,None,None]*6+face[None]).reshape(-1,3))
 uvs.append(np.zeros((len(a)*6,3),'f4'))
def canopy(rows,close):
 K=9 if close else 6
 L=12 if close else 7
 base=stems[rows].reshape(-1,2,3)
 height=np.repeat(size[rows],24*K)[:,None]
 a0=np.repeat(base[:,1],K,axis=0)
 axis=np.repeat(unit(base[:,1]-base[:,0]),K,axis=0)
 angle=np.arange(len(a0))[:,None]*2.39996+u(-.47,.47,(len(a0),1))
 ray=unit(np.hstack([np.cos(angle),np.sin(angle),u(-.99,.76,angle.shape)])+axis*.46)
 tip=a0+ray*height*u(.073,.193,angle.shape)
 shoot(a0,tip,height*.00366,height*.00085,np.tile([.114,.041,.012],(len(a0),1)))
 # Alternate the leaves across each twig. A short petiole joins the
 # actual blade hub and follows the same spatial wind function.
 s=np.tile((np.arange(L)+1.)/L,len(tip))[:,None]
 orig=np.repeat(a0,L,0)*(1.-s)+np.repeat(tip,L,0)*s
 axis=np.repeat(ray,L,0);h=np.repeat(height,L,0)
 lateral=unit(np.cross(axis,z))
 hand=np.tile(np.where(np.arange(L)%2,1.,-1.),len(tip))[:,None]
 d=unit(lateral*hand*u(.36,1.24,s.shape)+axis*u(.16,.71,s.shape)+z*u(-.62,.57,s.shape))
 sz=h*u(.023,.054,s.shape)*(.77+.23*s)
 hub=orig+sz*d*u(.34,.74,s.shape)
 shoot(orig,hub,h*.00092,h*.00049,np.tile([.226,.042,.012],(len(orig),1)))
 along=unit(d+z*u(-.26,.21,s.shape))
 transverse=unit(np.cross(along,z)+z*u(-.82,.73,s.shape))
 normal=unit(np.cross(transverse,along))
 transverse=unit(np.cross(along,normal))
 if close:
  # Seven lobes, asymmetric notches at their margins, swept stem side.
  deg=[0.,7.,9.,11.,19.,26.,28.,31.,38.,44.,51.,58.,62.,68.,79.,95.,107.,125.,143.]
  rad=[1.,.72,.75,.52,.31,.56,.65,.61,.87,.56,.21,.41,.46,.68,.34,.129,.31,.41,.16]
 else:
  deg=[0.,19.,38.,54.,73.,93.,121.,143.]
  rad=[1.,.32,.87,.23,.68,.14,.41,.16]
 theta=np.radians([0.]+[-f for f in deg[:0:-1]]+deg)
 length=np.array([0.]+rad[:0:-1]+rad)[None,:]
 uv=np.stack([length*np.sin(theta),length*np.cos(theta)],axis=-1)
 uv=uv*(1.+u(-.081,.081,(len(hub),len(theta),1)))
 x,y=uv[:,:,0:1],uv[:,:,1:2]
 folded=(.253*x*x+.081*np.abs(x)-y*y*u(.067,.335,s.shape)[:,None]+.042*y*np.sin(9.*x))
 xyz=hub[:,None]+sz[:,None]*(x*transverse[:,None]+y*along[:,None]+folded*normal[:,None])
 normals=unit(normal[:,None]-.46*x*transverse[:,None]+.37*y*along[:,None])
 # Cohorts of copper, crimson and amber on the same tree, with light tips.
 autumn=np.repeat(u(.02,.97,(len(tip),1)),L,0)
 tone=np.clip(autumn+u(-.14,.14,s.shape),0,1)
 tint=np.hstack([.226+.51*tone,.007+.154*tone**2+.113*tone**7,.006+.014*tone])
 tint*=u(.49,1.24,s.shape)*(.77+.33*s)
 color=tint[:,None,:]*(.72+.409*length[:,:,None])
 r=np.arange(1,len(theta))
 face=np.stack([np.zeros_like(r),np.roll(r,-1),r],axis=1)
 idx=(np.arange(len(orig))[:,None,None]*len(theta)+face[None]).reshape(-1,3)
 make(xyz,normals,color,86,idx)
 uvs.append(np.concatenate([uv,folded],2).reshape(-1,3).astype('f4'))
 print('Near' if close else 'Grove',len(hub),'petioles, root error',np.max(abs(xyz[:,0]-hub)),flush=True)
canopy(slice(0,4),True)
canopy(slice(4,None),False)
# Juvenile shoots break up the open crotches below the canopy.
sprouts=np.stack([a for tree,a,x in knots])
sprig=np.stack([x for tree,a,x in knots])
sign=bark.choice([-1.,1.],size=(len(knots),1))
ends=sprouts+sprig*sign*bark.uniform(.138,.284,(len(knots),1))+vertical*bark.uniform(.013,.192,(len(knots),1))
shoot(sprouts,ends,np.full((len(ends),1),.0111),np.full((len(ends),1),.00394),np.tile([.122,.041,.016],(len(ends),1)))
stems=np.stack([sprouts,ends],axis=1)[None]
size=np.array([.954])
canopy(slice(0,1),True)
save('acer')
p=C/'acer.npz'
with np.load(p) as data:
 v=data['v'];idx=data['idx']
uv=np.vstack(uvs)
assert len(v)==len(uv) and np.isfinite(uv).all()
np.savez(p,v=v,idx=idx,leafuv=np.rint(np.clip(uv,-1,1)*127.).astype('i1'))

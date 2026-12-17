"""Foreground fern, flower and wet-ivy meshes, built from the cave survey."""
from atelier import *
from scipy.spatial import cKDTree
seed=np.random.default_rng(230564)
u=seed.uniform
P=np.array
Z=P([0.,0.,1.])
uvall=[]
def batch(p,c,k,uv=None):
 gap=atelier.offset-sum(len(a) for a in uvall)
 assert gap>=0
 if gap:uvall.append(np.zeros((gap,3),'f4'))
 n,r,m,_=p.shape
 normal=unit(np.cross(np.gradient(p,axis=2),np.gradient(p,axis=1)))
 f=(grid(r,m)[None]+np.arange(n)[:,None,None]*(r*m)).reshape(-1,3)
 make(p,normal,np.broadcast_to(c,p.shape),k,f)
 if uv is None:uv=np.zeros((1,1,1,3))
 uvall.append(np.broadcast_to(uv,p.shape).reshape(-1,3).astype('f4'))
def sheet(length,width):
 return np.linspace(0.,1.,length)[None,:,None,None],np.linspace(-1.,1.,width)[None,None,:,None]
def xyz(a,b,c):return np.concatenate(np.broadcast_arrays(a,b,c),axis=-1)
def point(x):return np.asarray(x).reshape(-1,1,1,3)
def draw(n):return (n,1,1,1)
def vector(a):return xyz(np.cos(a),np.sin(a),0.)
# Keep the original cut brass of the pedestal lamps.
a=np.load(C/'garden.npz');g=a['v'];ix=a['idx']
sel=np.isin(g[:,9],[8,18])
clean=np.cumsum(sel,dtype='i4')-1
make(g[sel,:3],g[sel,3:6],g[sel,6:9],g[sel,9][0],clean[ix[sel[ix[:,0]]]])
import atelier
atelier.verts[-1][:,9]=g[sel,9]
uvall.append(np.zeros((sel.sum(),3),'f4'))

# Ferns along the damp threshold. Primary fronds are continuous petioles.
N=135
root=xyz(u(1.258,2.414,draw(N))*np.where(np.arange(N)%2,1.,-1.)[:,None,None,None],u(-10.4,5.04,draw(N)),-.045)
root[:,:,:,0]*=1.+.108*(root[:,:,:,1]>.1)
R=7
start=np.repeat(root,R,axis=0)
radius=np.repeat(u(.225,.745,draw(N)),R,axis=0)*u(.53,1.21,draw(N*R))
theta=np.arange(N*R)[:,None,None,None]*2.4+u(-.36,.36,draw(N*R))
d=vector(theta);side=np.cross(d,Z)
up=u(1.03,1.71,draw(N*R));fall=up*u(.5,.98,draw(N*R))
def stem(q):return start+radius*(d*q*.78+Z*(up*q-fall*q*q))
v=np.linspace(0.,1.,14)[None,:,None,None]
path=stem(v)
for q,w in zip(path[:,:,0,:],radius.ravel()):
 chain(q,.0045*w,[.044,.14,.022],46)
# Paired narrow pinnae. Form a shallow trough with individual tips and veins.
r=np.repeat(np.arange(N*R),20)
sign=np.tile([-1,1],len(r)//2)[:,None,None,None]
t=np.tile(np.repeat(np.linspace(.211,.966,10),2),N*R)[:,None,None,None]
# Sample the actual piecewise linear twig, right down to the junction.
i=(t.ravel()*13.).astype('i4')
frac=t*13.-i[:,None,None,None]
o=point(path[r,i,0])*(1.-frac)+point(path[r,i+1,0])*frac
a=unit(.43*d[r]+side[r]*sign*(.73+.23*t)+Z*(.49-.23*t+u(-.24,.36,draw(len(r)))))
b=unit(np.cross(a,Z))
w=radius[r]*.209*np.sin(t*np.pi)**.62*u(.83,1.24,draw(len(r)))
s,x=sheet(6,3)
p=o+w*(s*a+.211*b*x*np.sin(np.pi*s)**.7+Z*(.124*np.sin(np.pi*s)+.068*abs(x)*np.sin(np.pi*s)-.057*s**3))
c=P([.043,.193,.069])*u(.56,1.37,draw(len(r)))*(.66+.43*s)
batch(p,c,89,xyz(x,s,t))
# Low glossy broad leaves under the fern crowns.
n=1830
q=np.repeat(root,14,axis=0)[:n].copy()
q[:,:,:,:2]+=u(-.126,.126,(n,1,1,2))
a=vector(u(0.,tau,draw(n)));b=np.cross(a,Z)
w=u(.119,.47,draw(n))
s,x=sheet(13,7)
base=s*a*.723+Z*(s*u(1.29,1.97,draw(n))-.986*s**2)
width=np.sin(np.pi*s)**.674*(.101+.076*s)
p=q+w*(base+b*x*width+Z*((.043*x*x-.013*(1.-abs(x)))*np.sin(np.pi*s)+.017*np.sin(13*s+3.*x)*s**2))
tone=u(0.,1.,draw(n))
batch(p,xyz(.02+.101*tone*tone,.101+.173*tone,.084-.054*tone)*(.53+.59*s),90,xyz(x,s,tone))
# Hanging vines start inside the nearest rock of the vaulted ceiling.
a=np.load(D.parent/'UHD/cache/cave.npz')['v']
roof=a[(a[:,9]==5)&(a[:,2]>2.84)&(a[:,2]<5.73),:3]
tree=cKDTree(roof)
roots=[]
for j in range(108):
 base=P([(-1 if j%2 else 1)*u(1.69,2.78),u(-9.,-.39),u(3.49,4.32)])
 top=roof[tree.query(base)[1]]
 if abs(top[0])>1.47:roots.append(top)
root=point(roots);n=len(root)
nstep=24
s=np.linspace(0.,1.,nstep+1)[None,:,None,None]
angle=u(0,tau,draw(n))
curve=root+xyz(.088*np.sin(s*6.83+angle),.092*np.cos(s*7.2+angle),-s*u(.56,2.46,draw(n)))
curve+=root-curve[:,:1]
# Keep vines rooted in the same stone. Shorten the hanging section in the
# shoulder-camera corridor so the last leaves cannot pass across the grip.
corridor=(abs(root[:,0,0,0]-1.66)<.46)&(abs(root[:,0,0,1]+1.42)<.47)
hanging=np.maximum(.01,root[:,0,0,2]-curve[:,-1,0,2])
scale=np.where(corridor,np.clip((root[:,0,0,2]-2.604)/hanging,.27,1.),1.)
curve[:,:,:,2]=root[:,:,:,2]+(curve[:,:,:,2]-root[:,:,:,2])*scale[:,None,None]
print('Pruned at shoulder',np.flatnonzero(scale<1.).tolist())
for line in curve[:,:,0,:]:chain(line,.0042,[.034,.092,.03],46)
base=point(curve[:,3:,:,:])
n=len(base)
s,x=sheet(11,7)
a=vector(np.arange(n)[:,None,None,None]*2.4+u(-.43,.43,draw(n)))
b=np.cross(a,Z);w=u(.094,.192,draw(n))
stem0=base+w*(.27*a-.1*Z)
for r,v in zip(base[:,0,0,:],stem0[:,0,0,:]):stick(r,v,.0025,[.028,.13,.021],46,.0014)
fold=np.sin(np.pi*s)**.73
width=fold*(.493-.272*s+.133*np.sin(6.*s))
p=stem0+w*(a*(.927*s-.455*s*s+.09*fold*x*x)+b*x*width-Z*(.559*s+.33*s*s-.169*x*x*fold)+.031*a*np.sin(8.*s+4.*x)*s)
tone=u(0.,1.,draw(n))
batch(p,xyz(.02+.066*tone,.116+.145*tone,.122-.081*tone),90,xyz(x,s,tone))
for q in curve[::3,-1,0]:ball(q,[.009,.009,.014],[.966,.69,.33],92,8)
# Small drifts of moon orchids and fire-coloured stamens.
n=188
centres=xyz(np.where(np.arange(n)%2,1.,-1.)[:,None,None,None]*u(1.23,2.341,draw(n)),u(-10.21,5.26,draw(n)),.0)
head=centres+xyz(u(-.106,.132,draw(n)),u(-.119,.13,draw(n)),u(.115,.39,draw(n)))
size=u(.021,.065,draw(n))
petals=7
for q,r,z in zip(centres[:,0,0],head[:,0,0],size.ravel()):
 stick(q-.047*Z,r,.0027,[.092,.21,.024],46,.0016)
 ball(r+.106*z*Z,[.216*z,.216*z,.154*z],[.91,.33,.017],91,8)
 for a0 in np.arange(5)*tau/5:
  center=r+z*P([.168*cos(a0),.168*sin(a0),u(.17,.29)])
  stick(r,center,z*.014,[.99,.59,.04],91,z*.007)
  ball(center,[.033*z,.035*z,.052*z],[.97,.56,.025],91,5)
r=np.repeat(np.arange(n),petals)
s,x=sheet(9,5)
a=vector(np.arange(len(r))[:,None,None,None]*tau/petals+u(-.049,.049,draw(len(r))))
b=np.cross(a,Z)
width=np.sin(np.pi*s)**.53*(.16+.252*s)
p=head[r]+size[r]*(a*s+b*x*width+Z*(.166*s+.152*s*s+.136*x*x*np.sin(np.pi*s)+s*u(-.21,.21,draw(len(r)))))
tint=P([[.921,.612,.647],[.761,.099,.167],[.98,.847,.616],[.979,.291,.034],[.97,.861,.667]])[seed.integers(0,5,n)]
batch(p,point(tint[r])*(.44+.64*s),91,xyz(x,s,1.))
for q in p[::11,6,2,:]:
 r=u(.00087,.00341);ball(q+Z*r*.47,[r,r,.914*r],[.72,.958,1.],92,7)
# Translucent, fluted caps and stalks. Each cap is joined to its own stem.
clusters=24
q=xyz(np.where(np.arange(clusters)%2,1.,-1.)[:,None,None,None]*u(1.19,2.09,draw(clusters)),u(-8.,-.32,draw(clusters)),-.043)
n=clusters*6
q=np.repeat(q,6,axis=0)+xyz(u(-.14,.14,draw(n)),u(-.166,.166,draw(n)),0.)
h=u(.119,.338,draw(n));r=h*u(.107,.277,draw(n))
t=xyz(u(-.19,.19,draw(n)),u(-.13,.13,draw(n)),1.)
s,x=sheet(7,8)
p=q+h*s*t+r*vector(np.pi*x)*(.142-.071*s)
batch(p,P([.071,.353,.33])*(.32+.76*s),94,xyz(x,s,0.))
s,x=sheet(10,23)
e=vector(np.pi*x)
profile=np.sin(.028+s*1.603)*(.953+.042*np.cos(11.*x*np.pi))
cap=q+h*t+r*(e*profile+Z*(.657*np.cos(1.79*s)-.21*s*s+.043*np.sin(4.*np.pi*x)*s))
batch(cap,P([.055,.497,.533])*(.746+.33*s),93,xyz(x,s,0.))
# Two staggered rows of thread wraps and wire collars on each brass pendant.
for sg in (-1,1):
 for y in [-8.,-6.44,-4.7,-2.86,-1.44]:
  ctr=P([sg*(1.89+.16*cos(y)),y,0.])
  for k in range(4):
   a0=pi*(k+.5)/2.
   stem=ctr+.25*P([cos(a0),sin(a0),0])
   for j in range(12):
    d=P([cos(tau*j/12.),sin(tau*j/12.),0])
    stick(stem+Z*.918+.003*d,stem+Z*u(.764,.807)+u(.012,.025)*d,.00194,[.439,.017,.007],18,.001)
   for z0 in [.919,.909,.884,.878]:
    chain([stem+Z*z0+.011*P([cos(w),sin(w),0]) for w in np.linspace(0,tau,13)],.00161,[.792,.419,.067],8)
# The damper the ledge the flatter the schist and the longer the sedges.
# This patch stops short of the actor's walkway.
m=116
side=np.where(np.arange(m)%2,-1.,1.)
centres=np.stack([side*u(.81,3.92,m),u(5.03,5.49,m),u(-.092,-.039,m)],axis=-1)
dist=np.minimum(1.,(abs(centres[:,0])-.77)*1.24)[:,None]
size=u(.38,1.,(m,1))*(.37+.63*dist)*P([.394,.314,.302])
for a,sz in zip(centres,size):
 v=np.linspace(-pi*.499,pi*.499,9)[:,None]
 w=np.linspace(0,tau,19)[None,:]
 d=np.stack([np.cos(w)*np.cos(v),np.sin(w)*np.cos(v),np.sin(v)+w*0],axis=2)
 d=np.sign(d)*abs(d)**.77
 zeta=u(0,tau)
 d*=1.+(.061*np.cos(5*w+2.*v)+.106*np.sin(3.*w+v+zeta))[:,:,None]
 p=d*sz
 p[:,:,2]+=p[:,:,0]*u(-.184,.184)+p[:,:,1]*u(-.31,.31)
 p+=a
 nrm=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
 pigment=np.maximum(0.,np.sin(w*3.+v*2.49+zeta)*.71+.39)*np.maximum(0.,nrm[:,:,2])
 c=P([.103,.119,.134])*u(.5,1.)+P([.062,.132,.019])*pigment[:,:,None]
 make(p,nrm,c,5,grid(9,19))
# A few wind-bent clumps on the lip. Blades fold along a central rib.
clumps=73
n=clumps*19
origins=np.stack([u(.84,3.72,clumps)*np.where(np.arange(clumps)%2,-1.,1.),u(4.91,5.431,clumps),np.full(clumps,-.038)],axis=1)
root=point(np.repeat(origins,19,0))+u(-.041,.041,(n,1,1,3))*P([1.,1.,0.])
t,x=sheet(7,3)
d=vector(u(0.,tau,draw(n)))
h=u(.104,.432,draw(n))*np.clip(abs(root[:,:,:,0:1])-.23,.61,1.)
reed=u(.17,1.23,draw(n))
spread=.0087*u(.57,1.49,draw(n))*(1.-.98*t*t)
p=root+h*(Z*(t-.57*reed*t**3)+d*reed*(.112*t+.713*t*t))+spread*(np.cross(Z,d)*x-.49*abs(x)*d)
tone=u(0.,1.,draw(n))
c=xyz(.047+.126*tone,.121+.139*tone,.064-.029*tone)*(.341+.804*t)
batch(p,c,89,xyz(x,t,tone))
uv=np.vstack(uvall)
save('bower')
file=C/'bower.npz'
with np.load(file) as a:
 vertices=a['v'];i=a['idx']
uv=np.pad(uv,((0,len(vertices)-len(uv)),(0,0)))
assert np.isfinite(uv).all() and np.max(i)<len(vertices)
np.savez(file,v=vertices,idx=i,leafuv=np.rint(uv*127.).astype('i1'))
print('Joined cave vines',len(roots),'pinnae',18900,'orchids',188,flush=True)

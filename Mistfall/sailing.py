"""Sewn battened canvas, ribbed hulls, rigging and the brass sky instrument."""
from atelier import *
import atelier
Z=V([0.,0.,1.])
berths=[]
def berth(p,h,a,zone):
 # Test the whole keel, with room for the flared rails and a small roll.
 forward=V([cos(a),sin(a)])
 samples=np.linspace(-.93,.93,13)
 radius=(.333-.191*samples**4)*h+.131
 def clearance(q):
  spine=q[None,:2]+samples[:,None]*h*forward
  if zone=='lake':
   if abs(q[0])<5.11 or abs(q[0])>19.46 or q[1]<15.:return None
   if np.min(np.linalg.norm(spine-[0,73],axis=1)-radius)<11.64:return None
   for sign in [-1.,1.]:
    for y in (31.,47.,63.):
     if np.min(np.linalg.norm(spine-[sign*6.45,y],axis=1)-radius)<1.69:return None
  if zone=='harbour':
   if np.min(np.linalg.norm(spine-[-16.,111.],axis=1)-radius)<16.23:return None
   path=V([[-12.39,61.],[-12.81,63.5],[-13.02,66.9],[-13.,70.9],[-13.42,74.3],[-13.84,77.3],[-13.71,80.2],[-14.3,84.9]])
   if np.min(np.linalg.norm(spine[:,None]-path[None],axis=2)-radius[:,None])<.511:return None
  for r,d in berths:
   if (np.linalg.norm(spine[:,None]-r[None],axis=2)<radius[:,None]+d[None]).any():return None
  return spine
 for k in range(397):
  t=k*2.4
  q=p+sqrt(k)*(.179 if zone=='harbour' else .533)*V([cos(t),sin(t),0.])
  test=clearance(q)
  if test is not None:
   berths.append((test,radius))
   return q
 raise ValueError(('No space',p,h))
def junk(p,h,a,colour,zone='lake'):
 if zone!='market':p=berth(p,h,a,zone)
 first,rod=atelier.offset,len(atelier.sticks)
 f=V([cos(a),sin(a),0]);r=np.cross(f,Z)
 def q(t,w,z):return p+h*(f*t+r*w*(1.-t**4)+Z*(z+.182*t**4-.017*t))
 for sign in [-1,1]:
  u=np.linspace(-1,1,29)
  ribs=[(0,-.15),(.199,-.07),(.248,.011),(.272,.089),(.293,.179),(.315,.233),(.321,.253),(.308,.268),(.276,.248),(.0,.23)]
  panel([[q(t,w*sign,z) for t in u] for w,z in ribs],[[[t,z,w] for t in u] for w,z in ribs],81)
  for w,z,col,d in [(.291,.146,red,.013),(.318,.222,gold,.009),(.321,.251,bronze,.017),(.307,.261,gold,.006),(.309,.349,wood,.008)]:
   chain([q(t,w*sign,z) for t in u],d*h,col)
  for t in np.linspace(-.94,.94,15):
   stick(q(t,.303*sign,.236),q(t,.308*sign,.354),h*.008,bronze)
   if h>1.6:
    ball(q(t,.319*sign,.226),V([.011,.011,.01])*h,gold,18,5)
  for l in [-.73,.74]:
   stick(q(l,sign*.274,.244),q(l,sign*.274,.454),h*.011,wood)
   lamp(q(l,sign*.274,.427),h*.109)
  for j in range(3):
   x=-.847+j*.135
   panel([[q(x+t,sign*.181,z) for t in [0.,.121]] for z in [.247,.41]],wood)
   panel([[q(x+t,sign*.184,z) for t in [.017,.107]] for z in [.263,.379]],[[[0.,0.,.68],[1.,0.,.68]],[[0.,1.,.68],[1.,1.,.68]]],43)
  for v in [-.843,-.452]:
   stick(q(v,sign*.18,.25),q(v,sign*.18,.441),h*.011,bronze)
 panel([[q(t,w,.417-.057*(w/.233)**2) for t in [-.893,-.409]] for w in np.linspace(-.238,.238,9)],teal)
 for w in np.linspace(-.227,.227,11):
  stick(q(-.898,w,.417-.057*(w/.233)**2),q(-.407,w,.417-.057*(w/.233)**2),h*.0054,bronze)
 for s in [-1,1]:
  chain([q(t,0.,z) for t,z in [(s*.96,.189),(s*.963,.272),(.993*s,.379),(.988*s,.483)]],h*.022,red)
  ball(q(s*.99,0.,.479),h*V([.036,.031,.036]),gold,18,8)
 tag=float(colour[1]>.3)+.21+.15*sin(p[0]*4.+p[1]*13.)
 for t,w in [(-.356,.612),(.247,1.)]:
  stick(q(t,0,.241),q(t,0,1.99*w),.021*h,wood,18,h*.012)
  def sail(u,v):
   b=(.409 if w>.7 else .468)+v*(1.84*w-(.409 if w>.7 else .468))
   bow=w*(.085+.086*sin(v*pi))
   return q(t+w*(u*(.473-.183*v*v)+.061*u*u-.113*v),-bow*(1-u*u),b+.109*w*u)
  for j in range(7):
   us=np.linspace(-1.,1.,21)
   vs=(j+np.linspace(0.,1.,5))/7.
   panel([[sail(u,v)-r*h*.019*w*sin((v*7.-j)*pi)*(1-u*u) for u in us] for v in vs],[[[u,v,tag] for u in us] for v in vs],60)
   chain([sail(u,vs[0]) for u in us[::2]],.0063*h,wood)
  chain([sail(u,1.) for u in us[::2]],.0091*h,bronze)
  for edge in (-1.,1.):
   knots=[sail(edge,v) for v in np.linspace(0.,1.,8)]
   chain(knots,.005*h,[.372,.216,.089])
   stick(knots[0],q(t+edge*.49,edge*.24,.264),h*.0038,bronze)
   stick(knots[-1],q(t,0,1.99*w),h*.0038,black)
   for i in range(2):
    stick(q(t,0,(1.53+.43*i)*w),q(edge*(.94-.61*i),.156*edge,.261),h*.0028,[.154,.102,.046])
 # Track the immediate mesh and deferred rods together for a coherent heave.
 atelier.rigs.append([first,atelier.offset,rod,len(atelier.sticks),*p])
def openwork(orbit,rad,index):
 # Chased brass tick marks, stone beads and leaf-shaped hour markers.
 for k in range(120):
  a=tau*k/120
  u=(orbit(a+.004,rad)-orbit(a-.004,rad))
  n=unit(np.cross(orbit(a,1.),u))
  b=orbit(a,rad)
  offset=n*.104
  length=.118 if k%5==0 else .051
  for sign in (1.,-1.):
   stick(orbit(a,rad-length)+offset*sign,orbit(a,rad+length)+offset*sign,.019,bronze if k%5 else gold)
  if k%10==0:
   for sign in (1.,-1.):
    chain([orbit(a,rad-.078),orbit(a+.018*sign,rad-.301),orbit(a,rad-.534)],.019,bronze)
   ball(orbit(a,rad-.27),V([.074]*3),jade,18,12)
 for pos in (.14,.52,.75,.91):
  a=tau*pos+index*.273
  x=unit(orbit(a,1.))
  y=unit(orbit(a+.006,1.)-x)
  n=unit(np.cross(x,y))
  center=orbit(a,rad)
  ball(center,V([.168]*3),jade if pos<.55 else red,18,13)
  for w in [-.074,.074]:
   chain([center+w*x+(.15*n*cos(t)+.15*y*sin(t)) for t in np.linspace(0,tau,19)],.017,gold)

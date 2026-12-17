"""Rotating pierced-bronze astrolabe, authored in the orrery's own frame."""
from atelier import *
import atelier
# Every ring is a continuous closed sweep. Both the thickness and the narrow
# bevels survive the close pass across the gilded calendar.
gilt=V([.962,.493,.103])
copper=V([.413,.121,.038])
lacquer=V([.041,.083,.088])
pale=V([.897,.702,.319])
stone=V([.012,.421,.484])
azure=V([.009,.131,.278])
X,Y,Z=np.eye(3)
def tube(path,N,w,colour,kind,section=9):
 path=V(path)
 u=path[1]-path[-2]
 tangent=unit(np.vstack((u,path[2:]-path[:-2],u)))
 right=unit(np.cross(tangent,N))
 up=unit(np.cross(right,tangent))
 theta=np.linspace(0,tau,section+1)[None,:,None]
 norm=np.cos(theta)*right[:,None]+np.sin(theta)*up[:,None]
 pts=path[:,None]+norm*w
 face=grid(*pts.shape[:2])
 if np.dot(np.cross(pts[0,1]-pts[0,0],pts[1,0]-pts[0,0]),norm[0,0])<0:face=face[:,[0,2,1]]
 make(pts,norm,colour,kind,face)
def mount(ctr,d,u,n,r,kind,colour):
 # Rounded stone with two chased rims and a central golden boss.
 angles=np.linspace(0,tau,29)
 e=np.outer(np.cos(angles),u)+np.outer(np.sin(angles),n)
 ball(ctr,r*V([1.,1.,1.]),colour,kind,19)
 for h,width,col in [(-.47,.056,gilt),(.47,.056,gilt),(-.164,.042,copper),(.164,.042,copper)]:
  tube(ctr+d*(r*h)+r*sqrt(1-h*h)*e,d,r*width,col,kind,7)
 for s in [-1,1]:
  tube(ctr+s*r*.804*d+r*.617*e,d,r*.083,pale,kind)
  ball(ctr+s*d*r*.968,[.236*r]*3,gilt,kind,10)
 for a in angles[:-1:4]:
  ball(ctr+r*(cos(a)*u+sin(a)*n),[r*.103]*3,pale,kind,8)
def wheel(j,rad,tilt):
 kind=96+j
 # Home orientation of the ring plane. Each zenith is separately inclined.
 A=V([cos(tilt),sin(tilt),0.])
 B=Z
 normal=np.cross(A,B)
 def point(a,r,z=0.):return (A*cos(a)+B*sin(a))*r+z*normal
 def band(r,z,w,colour,segments=296):
  path=[point(a,r,z) for a in np.linspace(0,tau,segments+1)]
  tube(path,normal,w,colour,kind,8)
 scale=1. if j<4 else .59
 # Stacked fillets, two raised rails and a dark enamel centre field.
 profile=V([[-.177,-.063],[-.146,-.114],[-.125,-.12],[.125,-.12],[.146,-.114],[.177,-.063],[.177,.063],[.146,.114],[.125,.12],[-.125,.12],[-.146,.114],[-.177,.063],[-.177,-.063]])*scale
 angle=np.linspace(0,tau,325)
 d=np.outer(np.cos(angle),A)+np.outer(np.sin(angle),B)
 for h,(a,b) in enumerate(zip(profile,profile[1:])):
  xyz=np.stack([(rad+q[0])*d+normal*q[1] for q in (a,b)],axis=1)
  nr=unit(d*(b[1]-a[1])-normal*(b[0]-a[0]))
  colour=([lacquer,azure,copper,lacquer,azure][j] if h in (2,8) else (gilt if h not in (5,11) else copper))
  make(xyz,np.broadcast_to(nr[:,None],xyz.shape),colour,kind,grid(len(d),2)[:,[0,2,1]])
 for side in [-1,1]:
  band(rad+side*.161*scale,.0,.034*scale,gilt)
  for front in [-1,1]:band(rad+side*.116*scale,front*.123*scale,.021*scale,pale)
 count=[180,156,132,108,72][j]
 for i in range(count):
  a=tau*i/count
  length=(.086 if i%3==0 else .036)*scale
  for s in (-1.,1.):
   stick(point(a,rad-length,s*.123*scale),point(a,rad+length,s*.123*scale),(.017 if i%3==0 else .011)*scale,gilt if i%3 else pale,kind)
   if i%6==0:ball(point(a,rad,s*.144*scale),[.052*scale]*3,stone if i%12 else gilt,kind,9)
  if i%12:continue
  # Pointed lotus petal markers with a channel of turquoise enamel.
  for side in (-1.,1.):
   t=np.linspace(0.,1.,10)
   path=[point(a+side*.137*scale*np.sin(pi*v)**1.7/rad,rad-(.174+.352*v)*scale) for v in t]
   chain(path,.023*scale,gilt,kind)
  ball(point(a,rad-.303*scale),[.067*scale]*3,stone if j%2==0 else silk,kind,11)
  stick(point(a,rad-.131*scale),point(a,rad-.427*scale),.015*scale,pale,kind)
 for h in range(2 if j<4 else 3):
  a=(.266+1.577*j+pi*h) if j<4 else .517+tau*h/3.
  centre=point(a,rad)
  x=unit(centre);y=unit(np.cross(normal,x))
  radius=(.399 if h==0 else .219) if j<4 else [.184,.112,.078][h]
  mount(centre,x,y,normal,radius,kind,[azure,stone,lacquer,copper,azure][(j+h)%5])
def build():
 reset()
 for j,r in enumerate([8.15,6.99,5.83,4.67,2.756]):wheel(j,r,.68*j+.21)
 ball([0.,0.,0.],[1.74]*3,silk,65,136)
 save('armillary')
 with np.load(C/'armillary.npz') as data:
  v=data['v'];idx=data['idx']
 assert np.all(v[idx[:,0],9:]==v[idx[:,2],9:])
 extents=[np.linalg.norm(v[v[:,9]==96+j,:3],axis=1) for j in range(5)]
 gap=min(extents[j].min()-extents[j+1].max() for j in range(4))
 assert gap>.095 and extents[-1].min()>1.99
 print('Smallest clearance between independent wheels',gap)
if __name__=='__main__':build()

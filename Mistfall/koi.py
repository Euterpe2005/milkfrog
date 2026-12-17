"""Nishikigoi model, locomotion and the location of the surface impulse."""
from atelier import *
from math import exp
Z=V([0.,0.,1.])
def build():
 reset()
 # Shoulder and caudal peduncle profiles. Local X points to the snout.
 t=np.linspace(.0,1.,119)[:,None]
 a=np.linspace(0,tau,73)[None,:]
 def height(u):
  return .109*np.sqrt(np.maximum(.0,np.sin(u*pi)))*(1.44-1.18*u)+.017*u**4
 def keel(u):return -.018+.046*np.sin(pi*u)**1.79-.011*u
 def x(u):return .419-.754*u
 def outline(t,a):
  h=height(t)
  return np.stack(np.broadcast_arrays(x(t),h*.719*np.cos(a),keel(t)+h*np.sin(a)),axis=-1)
 p=outline(t,a)
 normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
 normal[:,0]=normal[:,-1]=unit(normal[:,0]+normal[:,-1])
 tint=np.stack(np.broadcast_arrays(t,np.sin(a),np.cos(a)),axis=-1)
 make(p,normal,tint,103,grid(*p.shape[:2]))
 # Fins are surfaced, with a separate swept ray field. Their basal row is
 # inside the trunk so there is no gap at the shoulder as they oscillate.
 def fin(pt,n,kind):
  u=np.linspace(0.,1.,21)[:,None]
  v=np.linspace(-1.,1.,n)[None]
  xyz=np.stack(np.broadcast_arrays(*pt(u,v)),axis=-1)
  rib=.5+.5*np.cos(pi*v*(n-1)/3.)
  data=np.stack(np.broadcast_arrays(u,rib,float(kind)),axis=-1)
  norm=unit(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=0)))
  make(xyz,norm,data,104,grid(*xyz.shape[:2]))
 fin(lambda u,v:(-.308-u*(.137+.134*abs(v)**1.5)+.0045*u**2*np.cos(v*43),.014*u*np.cos(v*6),-.026+v*(.016+.115*u)+.025*u*u),57,0)
 for side in (-1.,1.):
  for j,base in enumerate([.22,-.081]):
   r=1.-j*.37
   fin(lambda u,v:(base+r*(.035*v-.139*u+.036*u*v),side*(.036+r*(.135*u+.048*u*v-.041*u*v*v)),-.017-.031*u+.034*r*u*v+.039*u*u),37,1)
 fin(lambda u,v:(.021+.184*v-.066*u, .007*np.sin(v*8)*u,keel(.52-.191*v)+height(.51-.19*v)*(.815+.754*u*(1.-.56*v*v))),46,2)
 for side in (-1.,1.):
  eye=V([.349,side*.055,.013])
  ball(eye,[.0175,.013,.017],[.65,.31,.042],105,19)
  ball(eye+[.0045,.009*side,.003],[.011,.007,.012],[.005,.012,.018],105,18)
  ball(eye+[.007,.013*side,.01],[.003]*3,[1.,.831,.566],105,10)
  chain([[.402-.048*u*u,side*(.014+.052*u),-.041-.021*u+.007*u*u] for u in np.linspace(0,1,12)],.00117,[.638,.311,.088],105)
  # Crescent gill cover and operculum.
  path=[outline(np.array(.143+.047*cos(h)),np.array(pi-h if side<0 else h)) for h in np.linspace(-1.07,1.,29)]
  chain(path,.00142,[.361,.142,.049],105)
 for a0 in [0.,pi]:
  chain([[.416+.003*cos(a),.018*cos(a),-.024+.008*sin(a+a0)] for a in np.linspace(0,pi,19)],.0031,[1.,.54,.301],105)
 save('koi')
def shoal(t,k):
 # Path tangents point into the turn. The central fish briefly skims the film.
 s=t-120.16
 if k==0:
  x=-1.688+.368*s
  y=32.371+.228*sin(s*1.03+.287)
  z=2.665+.093*exp(-1.82*(s-.24)**2)
  yaw=atan2(.235*cos(s*1.03+.287),.368)
  pitch=-.139*exp(-2.47*(s-.14)**2)
  size=1.04
 elif k==1:
  x=-1.373-.392*s
  y=32.988+.118*cos(s*1.491+.86)
  z=2.673+.048*cos(s*1.41)
  yaw=pi+atan2(.176*sin(s*1.491+.86),.392)
  pitch=-.036*cos(1.47*s);size=.824
 else:
  x=-2.216+.36*s
  y=31.84+.082*sin(s*1.62)-.308*(1.-exp(-.386*max(0.,abs(s)-1.24)**2))
  z=2.649+.038*sin(s)
  yaw=atan2(.133*cos(s*1.62),.36)
  pitch=.046*cos(1.25*s);size=.718
 m=np.eye(4);m[:3,3]=[x,y,z]
 m[:3,:3]=V([[cos(yaw)*cos(pitch),-sin(yaw),cos(yaw)*sin(pitch)],[sin(yaw)*cos(pitch),cos(yaw),sin(yaw)*sin(pitch)],[-sin(pitch),0.,cos(pitch)]])*size
 return m
def beat(f,k):
 return ((f-1)/48.-120.16)*(7.41+.61*k)+2.41*k
def posed_fish(xyz,t):
 dest=xyz.copy()
 u=np.clip((.419-xyz[:,0])/.991,0.,1.)
 phi=t-5.49*u
 dest[:,1]+=(.009+.157*u**2.596)*np.sin(phi)
 dest[:,0]+=(.034*u**2.194)*np.sin(phi)**2
 dest[:,2]+=.009*u*np.sin(t*.71+2.*u)
 return dest

def remove_plain_lights(verts,faces):
 # The old distant six-sided lamp and its foot overlap in this new lens.
 x,y,z=verts[:,:3].T
 omit=(abs(x+2.74)<.314)&(abs(y-32.65)<.337)&(z<3.28)&(z>2.897)&np.isin(verts[:,9],[18,19])
 return faces[~omit[faces[:,0]]]
def floating_flowers():
 reset()
 rng=np.random.default_rng(565)
 u=rng.uniform
 def petal(center,phi,length,width,height,tint,kind):
  a=np.linspace(.002,.998,8 if kind==109 else 15)[:,None];b=np.linspace(-1.,1.,5 if kind==109 else 9)[None,:]
  radial=V([cos(phi),sin(phi),0.]);across=np.cross(Z,radial)
  rib=(np.sin(pi*a)**.653)*(1.+.247*a)
  y=b*rib*width
  x=(a-.04*np.cos(3.142*b)*a**3+.046*b*a)*length
  z=height*(.22*a+.86*a*a)+width*abs(b)**1.6*rib*.369
  xyz=center+x[:,:,None]*radial+y[:,:,None]*across+z[:,:,None]*Z
  col=V(tint)*(.53+.52*a+.088*b*b)[:,:,None]
  panel(xyz,col,kind)
 for base,rad in [((-2.863,32.71,2.951),.136),((-1.009,31.863,2.951),.105)]:
  origin=V(base)
  ball(origin,[rad*.69,rad*.69,.029],[.367,.078,.027],106,26)
  for k,count in enumerate([11,8,6]):
   for j in range(count):
    p=tau*j/count+k*.403
    petal(origin+Z*.016,p,rad*(1.23-.329*k),rad*(.266-.041*k),rad*(.316+.154*k),[[.831,.063,.041],[1.,.232,.047],[1.,.54,.128]][k],106)
  ball(origin+[0,0,.041],V([.267,.267,.149])*rad,[1.,.634,.163],106,25)
  ball(origin+[0,0,.066],V([.047,.047,.134])*rad,[.041,.019,.014],106,12)
  a=np.linspace(0,tau,21)[None];t=np.linspace(.001,.999,19)[:,None]
  w=.136*np.sqrt(np.sin(pi*t))*(1.-t*.67)
  p=origin+V([.0,.0,.057])+rad*np.stack(np.broadcast_arrays(w*np.cos(a)-.117*t**2,w*np.sin(a)+.047*t,.522*t),2)
  panel(p,[1.,.428,.061],107)
 for j in range(34):
  x,y=u(-3.26,-.161),u(31.542,33.708)
  if -.1<y-32.39<.21 and x<-1.02:continue
  size=u(.021,.056)
  petal(V([x,y,2.953]),u(0.,tau),size,size*u(.296,.503),.0041,u(.59,1.05)*V([.994,.521,.562]),108)
 # Three folded rings, lit from within, replace the plain wooden silhouettes.
 from garden import float_centres
 near_u=u
 colour=np.random.default_rng(8320)
 u=colour.uniform
 centres=list(float_centres())
 for j,origin in enumerate(centres):
  clearance=min(np.linalg.norm(pt-origin) for l,pt in enumerate(centres) if j!=l)
  rad=min(u(.171,.218),.47*clearance)
  if rad<.112:continue
  turn=u(.0,tau)
  # Crimson, old rose and cream papers, with darker dye near the seam.
  base=[V([.817,.061,.025]),V([.879,.189,.081]),V([.981,.492,.214]),V([.711,.037,.063])][j%4]
  for k,count in enumerate([10,8,6]):
   for part in range(count):
    a=tau*part/count+turn+.239*k
    col=base*(.7+.26*k)+V([.045,.032,.007])*k
    petal(origin+Z*(.013+.024*k),a,rad*(1.-.196*k),rad*(.363-.051*k),rad*(.281+.076*k),col,109)
 u=near_u
 print('Lotus lamp centres',len(centres))
 from garden import flower_details
 flower_details()
 save('petalraft')

if __name__=='__main__':
 build()
 floating_flowers()
 with np.load(C/'koi.npz') as data:
  v=data['v'][:,:3]
 print('Koi surface probe')
 for k in range(3):
  level=[]
  for f in range(5632,5861,3):
   m=shoal((f-1.)/48.,k)
   points=posed_fish(v,beat(f,k))
   level.append(float(np.max(points@m[2,:3]+m[2,3])))
  print(k,'upper bound',round(max(level),4))

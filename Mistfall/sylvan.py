"""Cedar silhouettes on the actual cliff triangles, independent of layout RNG."""
from atelier import V,unit,make,stick
import numpy as np
from math import sin,cos,tau
Z=V([0.,0.,1.])
rnd=np.random.default_rng(49029)
# Keep the detailed geometry confined to the actual gorge flight line.
leafRng=np.random.default_rng(90314)
track=V([[-3.35,12.1,2.55],[-3.5,15.1,1.36],[-1.97,18.31,1.54],[-1.01,21.,1.94],[-.66,24.38,2.26],[-1.18,30.21,2.96],[-4.76,38.,6.54]])
def near_gorge(q):
 if q[1]>40. or q[1]<8. or abs(q[0])>11.:return False
 v=track[1:]-track[:-1];b=q-track[:-1]
 t=np.clip(np.einsum('ij,ij->i',b,v)/np.sum(v*v,1),0,1)
 return np.min(np.sum((b-t[:,None]*v)**2,1))<4.44**2

def frond(q,size,tint,count=9):
 # Small boughs carry alternating curved needles. Their attachment points
 # lie on the very twigs drawn below, so the crown still reads up close.
 rng=leafRng
 n=count;length=rng.uniform(.49,1.1,(n,1))*size
 a=np.arange(n)*2.4+rng.uniform(-.22,.21,n)+rng.random()*tau
 d=unit(np.stack([np.cos(a),np.sin(a),rng.uniform(-.25,.52,n)],1))
 side=np.cross(d,Z)
 tips=q+length*d
 for t in tips:stick(q,t,.011*size,[.106,.057,.022],44,.0027*size)
 m=16 if count>6 else 11
 b=q+length[:,None,:]*d[:,None,:]*(np.arange(m)+.24)[None,:,None]/m
 sign=(1.-2.*(np.arange(m)%2))[None,:,None]
 vectors=unit(d[:,None,:]*rng.uniform(.28,.91,(n,m,1))+side[:,None,:]*sign*rng.uniform(.32,.74,(n,m,1))+Z*rng.uniform(-.34,.69,(n,m,1)))
 normal=unit(np.cross(vectors,Z))
 amount=size*rng.uniform(.083,.267,(n,m,1))
 peak=amount*Z*rng.uniform(.04,.25,(n,m,1))
 left=normal*amount*rng.uniform(.056,.147,(n,m,1))
 center=b+vectors*amount*.47
 end=b+vectors*amount+peak*.26
 xyz=np.stack([b,center+left+peak*.6,center+peak,center-left+peak*.6,end],2)
 normals=unit(vectors[:,:,None,:]*.52+Z+normal[:,:,None,:]*V([-.13,.86,.0,-.71,.21])[None,None,:,None])
 colors=V(tint)*rng.uniform(.66,1.31,(n,m,1,1))*V([.31,.66,1.17,.79,1.36])[None,None,:,None]
 ix=V([[0,1,2],[2,1,4],[0,2,3],[2,4,3]])
 make(xyz,normals,colors,74,(ix+np.arange(n*m)[:,None,None]*5).reshape(-1,3))
def tuft(q,size,color,count=26,angle=0.):
 if near_gorge(q):return frond(q,size,color,9 if count>=16 else 5)
 # Bent sprays point out from a woody axis. Each carries a small fan of leaflets.
 a=rnd.uniform(-3.1,3.1,count)+angle
 edge=np.stack([np.cos(a),np.sin(a),rnd.uniform(-.14,.46,count)],1)
 side=np.cross(edge,Z)
 h=rnd.uniform(.37,1.17,(count,1))*size
 b=q+.16*h*edge
 tip=q+edge*h+Z*h*rnd.uniform(-.17,.27,(count,1))
 mid=q+edge*h*.61
 d=h*side*rnd.uniform(.12,.31,(count,1))
 p=np.stack([b,mid-d,mid+h*.126*Z,mid+d,tip],1)
 col=V(color)*rnd.uniform(.7,1.32,(count,1,1))*V([.26,.74,1.1,.76,1.24])[None,:,None]
 n=unit(Z+edge[:,None,:]*.67+side[:,None,:]*V([0.,-.63,.05,.63,0.])[None,:,None])
 ix=V([[0,1,2],[2,1,4],[2,3,4],[0,2,3]])
 make(p,n,col,73,(ix+np.arange(count)[:,None,None]*5).reshape(-1,3))
def shelf(rock,x,y,h,r,distant=False):
 if h<10. or y>144 or abs(x)>66:return
 # At most 25 individual trees per summit, plus low scrub among the ridges.
 n=int(np.clip(r*2.75,11,25)) if not distant else 8
 for j in range(n):
  turn=rnd.uniform(0,tau) if j%3 else rnd.uniform(3.5,6.1)
  v=int(rnd.uniform(2.,11.+8.*(j%3==2)))
  u=int(turn*(rock.shape[1]-1)/tau)
  a,b,c=rock[v,u],rock[v,u+1],rock[v+1,u]
  origin=a*.31+b*.32+c*.37
  # The base and the first stem straddle the very same surface triangle.
  assert np.isfinite(origin).all()
  size=rnd.uniform(.018,.064)*h+.36
  lean=V([cos(turn),sin(turn),0.])*rnd.uniform(.013,.34)+V([-.081,0,0])
  tint=V([[.041,.107,.065],[.076,.135,.061],[.037,.096,.082],[.134,.127,.043],[.215,.064,.023]][int(rnd.choice(5,p=[.33,.27,.28,.09,.03]))])*rnd.uniform(.46,1.46)
  if j%4==3 or distant:
   tuft(origin,.51*size,tint,8 if distant else 22)
   continue
  top=origin+size*(Z+lean)
  stick(origin-Z*.092*size,top,.026*size,[.073,.043,.026],44,.003*size)
  # Irregular whorls, a broad foot and an asymmetric wind-pruned crown.
  levels=6
  a0=rnd.uniform(0,tau)
  for k in range(levels):
   u=(k+.3)/levels
   start=origin+(top-origin)*(.23+.65*u)
   beta=a0+k*2.4
   spread=size*rnd.uniform(.207,.376)*(1.-.68*u)
   tip=start+spread*V([cos(beta),sin(beta),.29])+.116*size*Z
   stick(start,tip,.012*size,[.094,.059,.025],44,.002*size)
   tuft(tip,spread*.96,tint*(.66+.52*u),9)
  tuft(top,.127*size,tint*1.16,10)

def fracture(rock,layer):
 # Sculpt ridged ledges in the existing parameterisation. Anchor indices stay valid.
 m,n=rock.shape[:2]
 s=np.linspace(0,1,m)[:,None]
 a=np.linspace(0,tau,n)[None,:]
 z=rock[:,:,2]
 phase=rock[0,0,0]*.351+rock[0,0,1]*.093
 r=np.ptp(rock[:,:,0])*.31
 shelves=.028*np.tanh(2.6*np.sin(47*s+.82*np.cos(a*4+phase)))+.018*np.sin(75*s+phase)
 flutes=.055*np.sin(9*a+phase+1.7*s)+.031*np.sin(22*a+30.*s)+.014*np.cos(27.*a+5.*s)
 width=(shelves+flutes)*r*np.minimum(1.,8.*s)
 rock[:,:,0]+=width*np.cos(a)
 rock[:,:,1]+=width*np.sin(a)
 rock[:,:,-1]+=.057*r*np.sin(5.*a+3.46*s+phase)*np.minimum(1.,8.*s)
 # Remove single-vertex height inversions before anchoring the trees. Preserve
 # the original skyline, drainage ridges and a graded sequence of ledges.
 from scipy.ndimage import gaussian_filter
 core=rock[:,:-1]
 old=core.copy()
 # Filter round the circumference and keep the seam periodic. The vertical
 # pitch is bounded separately to keep granite flutes from folding back.
 rockmass=gaussian_filter(old,(.91,1.025,0),mode=('nearest','wrap','nearest'))
 ridge=gaussian_filter(old,(.44,.65,0),mode=('nearest','wrap','nearest'))
 wt=(.42+.58*np.minimum(1.,s*10.))[:,:,None]
 core[:,:,:2]=old[:,:,:2]+wt*(.677*(rockmass[:,:,:2]-old[:,:,:2])+.31*(ridge[:,:,:2]-old[:,:,:2]))
 peak=old[0,:,2].mean()
 floor=np.median(old[-1,:,2])
 pitch=(peak-floor)/(m-1)
 filt=gaussian_filter(old[:,:,2],(.94,1.141),mode=('nearest','wrap'))
 base=.921*filt+.079*old[:,:,2]
 # Along a gully the same band of rock descends continuously. Small talus
 # breaks are represented in the dry rock and moss shaders, not giant spikes.
 base[0,:]=peak
 drop=np.arange(m)[:,None]*(.214*pitch)
 base=np.minimum.accumulate(base+drop,axis=0)-drop
 core[:,:,2]=base
 rock[:,-1]=rock[:,0]
 assert np.all(np.diff(rock[:,:,2],axis=0)<0.)
 return rock

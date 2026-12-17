"""Handrails, staggered paving and pier ornaments for the outer basins."""
from atelier import *
Z=V([0.,0.,1.])
# Independent layout streams keep the ships, buildings and cameras registered.
chisel=np.random.default_rng(63051)
def spire(x,y,z,h):
 pos=V([x,y,z])
 def q(a,r,l):return pos+h*V([r*cos(a),r*sin(a),l])
 a=np.linspace(0,tau,49 if h>5 else 25)
 profile=[(.146,0),(.146,.036),(.139,.047),(.137,.066),(.118,.088),
          (.109,.111),(.087,.127),(.081,.179),(.074,.219),(.068,.42),
          (.079,.452),(.078,.481),(.085,.51),(.083,.53),(.061,.548),
          (.039,.572),(.033,.603),(.046,.618),(.06,.626),(.078,.649),(.086,.687),
          (.078,.722),(.055,.753),(.03,.781),(.016,.809),(.014,.939),(.002,1.)]
 panel([[q(t,r,l) for t in a] for r,l in profile],[[[t/tau,l,r] for t in a] for r,l in profile],77)
 for r,l,d,col in [(.141,.049,.009,gold),(.121,.091,.009,bronze),(.091,.134,.005,gold),(.083,.167,.007,gold),(.081,.196,.003,bronze),(.079,.443,.006,bronze),(.082,.477,.006,gold),(.089,.506,.009,bronze),(.085,.535,.005,gold),(.047,.571,.007,bronze),(.067,.629,.008,gold),(.041,.779,.005,bronze)]:
  chain([q(t,r,l) for t in a[::2]],d*h,col)
 for i in range(6):
  chain([q(t,.074-.011*i,.808+.024*i) for t in a[::2]],.0052*h,gold if i%2 else bronze)
 if h<3.:return
 # Inlaid fluted panels and folded lotus sepals around the finial.
 for i in range(12):
  t=i*tau/12
  stick(q(t,.079,.198),q(t,.069,.429),h*.0037,bronze)
  chain([q(t,.116,.09),q(t,.102,.127),q(t,.081,.167)],h*.004,teal)
  for l,up,rad in [(.218,1.,.077),(.424,-1.,.073),(.63,1.,.067)]:
   for side in [-1.,1.]:
    chain([q(t,rad,l),q(t+side*.152,rad+.016,l+.034*up),q(t,rad+.009,l+.077*up)],.0027*h,gold)
   ball(q(t,rad+.016,l+.033*up),[.005*h]*3,teal,18,6)
  t0=np.linspace(-.98,.98,5)
  def leaf(u,v):return q(t+.225*u*sin(pi*v)**.61,.077+.022*v+.006*(1-u*u),.602+v*.128)
  panel([[leaf(u,v) for u in t0] for v in np.linspace(.001,.999,10)],teal)
  chain([leaf(0.,v) for v in np.linspace(0.,1.,7)],.0021*h,bronze)
 ball(q(0.,0.,.939),[.017*h]*3,gold,18,9)

def lantern(p,h):
 p=V(p)
 def q(t,r,z):return p+h*V([r*cos(t),r*sin(t),z])
 n=22 if h>.48 else 12
 a=np.linspace(0,tau,n+1)
 seed=chisel.random()
 profile=[(.182,-.422),(.245,-.369),(.311,-.237),(.339,-.12),(.344,.0),(.334,.14),(.306,.239),(.241,.362),(.177,.421)]
 panel([[q(t,r,z) for t in a] for r,z in profile],[[[t/tau,z,seed] for t in a] for r,z in profile],76)
 for s in (-1.,1.):
  stick(p+h*Z*s*.369,p+h*Z*s*.453,h*.202,bronze)
  if h>.48:
   for z,r in [(.364,.239),(.443,.21)]:
    chain([q(t,r,z*s) for t in a[::2]],h*.012,gold)
   for t in a[::4]:
    chain([q(t,r+.002,z) for r,z in profile[::2]],.0033*h,bronze)
 stick(p-Z*h*.444,p-Z*h*.658,h*.012,bronze)
 stick(p-Z*h*.654,p-Z*h*.871,h*.029,red,18,h*.062)
 if h>.48:
  ball(p-Z*h*.594,h*V([.042,.042,.052]),teal,18,8)
  for t in a[::4]:
   stick(q(t,.017,-.643),q(t,.077,-.855),.005*h,[.63,.071,.031])
def tread(j,y,z):
 # Five or six staggered, slightly unequal granite blocks per step.
 n=5+(j%2)
 span=np.linspace(-2.815,2.815,n+1)
 span[1:-1]+=chisel.uniform(-.103,.103,n-1)
 for x0,x1 in zip(span,span[1:]):
  top=z+chisel.uniform(-.004,.004)
  gap=.0043
  seq=V([x0+gap,x0+.023,.5*(x0+x1),x1-.023,x1-gap])
  dz=V([-.009,0.,.001,0.,-.009])
  lip=[(.0,-.145),(-.003,-.024),(.001,-.009),(.017,-.001),(.037,.0),(.346,.0)]
  level=chisel.uniform(.65,1.31)
  panel([np.stack([seq,np.full(5,y+t),top+b+dz],1) for t,b in lip],V([.151,.143,.137])*level,78)
 # Keep the mortar bed just below the gaps.
 panel([[[x,b,h] for x in [-2.814,2.814]] for b,h in [(y+.018,z-.15),(y+.018,z-.021),(y+.354,z-.021)]],[.016,.019,.021],18)
def brassTrim(p):
 for z,r,d,color in [(-.02,.146,.133,bronze),(.102,.136,.154,teal),(.211,.147,.04,gold),(.813,.128,.04,bronze),(.914,.135,.051,gold),(1.069,.134,.099,bronze),(1.168,.149,.025,gold)]:
  stick(p+Z*z,p+Z*(z+d),r,color)
 ball(p+Z*1.21,[.131,.131,.075],gold,18,10)

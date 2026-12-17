from atelier import *
Z=V([0.,0.,1.])
# Fluted shades, tassels and cut brass fretwork.
for s in [-1,1]:
 for y in [-8,-6.44,-4.7,-2.86,-1.44]:
  x=s*(1.89+.16*cos(y))
  def q(a,r,h):return V([x+cos(a)*r,y+sin(a)*r,h])
  for r,h in [(.194,.65),(.139,.683),(.139,.706),(.143,.969),(.091,.49),(.223,.989),(.076,1.15)]:
   chain([q(a,r,h) for a in np.linspace(0,tau,49)],.006,gold,8)
  for i in range(8):
   a=i*pi/4
   us=np.linspace(a,a+pi/4,9)
   profile=[(.26,1.002),(.25,1.022),(.18,1.046),(.085,1.14)]
   def e(b,r,z):return q(b,r,z+.057*(cos(b*8)*.5+.5)**2*(r/.26)**3)
   panel([[e(b,r,z) for b in us] for r,z in profile],teal,18)
   chain([e(b,.26,1.008) for b in us],.008,gold,8)
   chain([e(a,r,z) for r,z in profile],.011,bronze,8)
   for z in [.702,.958]:
    chain([q(a,.144,z),q(a+.39,.144,z+(.052 if z<.8 else -.052)),q(a+.785,.144,z)],.005,gold,8)
   if i%2:
    stick(q(a,.25,1.04),q(a,.25,.923),.0024,gold,8)
    ball(q(a,.25,.92),[.014,.014,.022],gold,8,6)
    stick(q(a,.25,.919),q(a,.25,.796),.006,red,18,.016)
# Sword ferns and arching paired fronds along the walk.
for j in range(194):
 x=U(1.24,2.55)*(-1 if j%2 else 1);y=U(-10.,5.4)
 if y>0:x*=1.12
 pos=V([x,y,-.047]);scale=U(.24,.69)
 for t in range(8):
  a=t*2.4+U(-.41,.41)
  d=V([cos(a),sin(a),0]);side=np.cross(d,Z)
  w=U(.53,1.23)*scale
  def stem(u):return pos+w*(d*u*.76+Z*(1.52*u-1.067*u**2))
  col=V([.037,.15,.074])*U(.47,1.48)
  if j%3:
   panel([[stem(u)+w*(side*b*.079*max(0,sin(pi*u))**.64+Z*(1-abs(b))*.021) for b in [-1,0,1]] for u in np.linspace(.001,1.,8)],col,46)
  else:
   us=np.linspace(.015,.995,13)
   chain([stem(u) for u in us],.0044*w,col,46)
   for u in us[2:]:
    for sg in [-1,1]:
     r=w*.174*sin(u*pi)**.53
     a0=stem(u)
     p=V([a0,a0+(.53*d+.41*side*sg+Z*.23)*r,a0+(.31*d+.51*side*sg+Z*.26)*r,a0+(.79*d+side*sg+Z*.26)*r])
     make(p,np.tile(Z,(4,1)),col*U(.79,1.22),46,[[0,1,2],[1,2,3]])
# Delicate hanging vines with pendants along the cave roof
for i in range(74):
 x=U(1.72,2.8)*(-1 if i%2 else 1);y=U(-8,-.64)
 length=U(.98,3.21);p=V([x,y,4.17])
 for j in range(30):
  a=j*.21+i*2
  q=p+length/30*V([.22*cos(a),.24*sin(a),-1])
  stick(p,q,.006,[.055,.07,.018],46);p=q
  u=V([cos(j*2.4),sin(j*2.4),-.65]);s=np.cross(u,Z)
  panel([[q,q+.004*s],[q+.065*u+.047*s,q+.065*u-.047*s],[q+.161*u-Z*.05,q+.162*u-Z*.05]],[.033,.135,.054],46)
  if j>19 and (j+i)%6==1:ball(q,[.012,.012,.023],[1,.6,.09],19,6)
save('garden')
from sylvan import tuft
# Mist-rimmed pillars and windswept pines
def pine(x,h):
 d=V([U(-.31,.31),U(-.1,.1),0])
 trunk=[x+(d*u+Z*u+V([.046*sin(6*u),0,0]))*h for u in np.linspace(0,1,7)]
 chain(trunk,.021*h,[.092,.036,.014],44)
 for j in range(8):
  u=j/8;a=j*2.39
  start=trunk[2+j//2];rad=(.35-.2*u)*h
  q=start+V([cos(a),sin(a),.394])*rad
  stick(start,q,.015*h,wood,44,.007*h)
  hue=V([.021,.102,.058] if j%3 else [.179,.134,.038])
  tuft(q,rad,hue,18,a)
  for sign in (-1.,1.):
   b=q+rad*V([cos(a+sign*.94),sin(a+sign*.94),.274])*.75
   stick(q,b,.005*h,wood,44,.002*h)
   tuft(b,.54*rad,hue*1.27,9,a+sign*.22)
for x,y,z,r in [(6.8,32,2.99,5.72),(-6.9,20,2.03,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4),(-11,17,4.8,2.8),(14,23,7,3.3),(2,59,4,5)]:
 for j in range(95):
  a=U(-pi-.51,.52)
  if -.6<cos(a)<.3 and j%6!=0:continue
  R=U(.927,1.226)
  if -.6<cos(a)<.3:R*=.72
  top=V([x+r*R*cos(a),y+r*R*sin(a),z-r*(1.8*(R-.916)+U(.0,.48))])
  w=U(.053,.205)*r;h=U(1.2,3.41)*r
  drift=V([U(-.16,.15),U(-.11,.15),0])*r
  t=np.linspace(0,1,19)[:,None]
  b=np.linspace(0,tau,13)[None,:]
  rock=w*(.75+.16*np.sin(b*4+a)+.083*np.sin(b*7+a)+.09*rng.normal(size=(19,13))+.051*np.cos(36*t+a))*np.minimum(1,t*24)
  v=top+np.stack([rock*np.cos(b),rock*np.sin(b),-h*(t**1.45+.006*rng.normal(size=(19,13)))],2)+t[:,:,None]*drift
  v[:,-1]=v[:,0];panel(v,V([.096,.104,.107])*U(.61,1.41),44)
  if j%2==0:pine(top-Z*.06*r,U(.16,.45)*r)
save('ridge')


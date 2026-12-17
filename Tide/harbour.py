from atelier import *
# Share the construction vocabulary, with different silhouettes for the river wards.
exec((D/'city.py').read_text(encoding='utf-8-sig').split('# Terraced city')[0].replace('if j%6==0:', 'if j%6==0 and (count!=36 or j!=18):'))
src=(D/'monuments.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def shrine'):src.index('shrine(7.08')])
exec(src[src.index('def arcade'):src.index('arcade((-6.')])
Z=V([0.,0.,1.])
def terrace(x,y,z,r,skew=1.,trim=True):
 t=np.linspace(0,tau,45)
 def q(a,k,h):return [x+cos(a)*r*k,y+sin(a)*r*k*skew,z+h]
 uv=[(1.46,-z-9.),(1.,-.53),(1.021,-.3),(1.,-.19),(1.,0.),(.001,0.)]
 panel([[q(a,k,h) for a in t] for k,h in uv],stone,44)
 if trim:
  for h,w,c in [(-.297,.066,wood),(-.187,.04,gold),(.041,.066,bronze),(.412,.028,gold)]:chain([q(a,1,h) for a in t],w,c)
  for a in t:
   stick(q(a,1,-.34),q(a,1,.474),.043,red)
   if sin(a)<-.18:lamp(q(a,1,.6),.202)
def spire(x,y,z,h):
 t=np.linspace(0,tau,25)
 def q(a,r,l):return V([x,y,z])+h*V([r*cos(a),r*sin(a),l])
 panel([[q(a,r,l) for a in t] for r,l in [(.138,0),(.085,.27),(.102,.41),(.077,.51),(.033,.59),(.069,.632),(.089,.714),(.054,.822),(.019,.886),(.007,1)]],gold)
 for j in range(6):
  u=.82+j*.034
  chain([q(a,.084-j*.012,u) for a in t],h*.008,bronze)
# Central lotus citadel nested within a moat.
for i,(r,z) in enumerate([(16,4.61),(12.4,7.13),(9.1,9.68),(6.1,12.06)]):
 terrace(-16,111,z,r)
 for k in range(14):
  a=k*tau/14+.071*i
  x=-16+(r-1.42)*cos(a);y=111+(r-1.42)*sin(a)
  if i<2:hall(x,y,z+.19,1.53,2,0,a+pi/2,.76)
  elif i==2:spire(x,y,z,4.7)
  elif k%2==0:hall(x,y,z+.12,1.45,3,0,a+pi/2)
shrine(-16,111,12.18,5.23,5,.19)
spire(-16,111,26.66,5.94)
# Slender golden finials and a petalled crown recalling the bronze gate.
for j in range(24):
 a=tau*j/24
 D0=V([cos(a),sin(a),0]);S=V([-sin(a),cos(a),0])
 def leaf(t,u):
  return V([-16,111,7.6])+D0*(5.65+5.88*t**2.46)+Z*(11.2*t-1.34*t**3)+S*u*sin(pi*t)**.77*1.24+D0*(1-u*u)*.52*sin(pi*t)
 ts=np.linspace(.001,.999,23)
 panel([[leaf(t,u) for u in np.linspace(-1,1,11)] for t in ts],red if j%2 else teal)
 for s in [-1,1]:
  chain([leaf(t,s*.78*sin(t*pi)) for t in ts],.046,gold)
  for v in np.linspace(.12,.86,8):
   chain([leaf(v+t*.107,s*t*.72) for t in np.linspace(.0,1.,7)],.029,gold)
 for t in np.linspace(.1,.96,16):ball(leaf(t,0),[.082]*3,silk,19,7)
 for u in [-1,0,1]:chain([leaf(t,u) for t in ts],.081 if u!=0 else .046,gold)
 ball(leaf(.998,0),[.162]*3,silk,19)
for s in [-1,1]:
 for j in range(7):
  x=-11+s*(8.6+1.3*cos(j*1.45))-.69*j;y=62+j*5.02
  z=3.57+.42*cos(j*2.5)
  terrace(x,y,z,3.2,1.23,True)
  hall(x+s*.49,y,z+.26,2.32,j%3+1,0,.16*s+pi/2,.82)
  for u in [-1,1]:
   hall(x-s*1.52,y+u*1.27,z+.18,.941,2,0,pi/2+.22*s)
  bridge((x-s*2.,y-1.23,z),(x-s*4.8,y-1.23,3.21),.23,.24,9)
  for u in range(3):
   p=V([x-s*3.33,y-1.5+u*.55,3.25])
   stick(p-Z*.68,p+Z*.45,.06,wood);lamp(p+Z*.54,.21)
 for j in range(8):
  x=-13+s*(17.7+.61*j);y=59+j*8.11;z=U(4.71,11.4)
  terrace(x,y,z,4.68,1.27,False)
  if j in [2,6]:shrine(x,y,z+.32,3.49,4,.24*s)
  else:hall(x,y,z+.096,3.36,int(U(2,6)),0,U(-.6,.6))
  for d in [-1,1]:hall(x-s*2.56,y+2.58*d,z+.22,1.32,2,0,.24*d)
 for j in range(10):
  x=-16+s*U(28,42);y=U(68,151);z=U(9,25)
  terrace(x,y,z,5.6,1.1,False);hall(x,y,z+.15,4.14,int(U(3,7)),0,U(-.92,.71))
# Paired watchtowers, customs bridge and gilded suspension chains.
for s in [-1,1]:
 x=-12.6+s*6.81
 terrace(x,75,5.5,2.96)
 shrine(x,75,5.53,2.44,4,.23)
 spire(x,75,12.,2.77)
for y,x,r,z in [(75,-12.6,6.81,5.51),(91.,-14.8,8.09,4.13)]:
 a=(x-r,y,z);b=(x+r,y,z)
 bridge(a,b,1.15,.416,36);arcade(a,b,1.15,.416,1)
 for side in [-1,1]:
  pts=[V([x+u*r,y+.39*side,z+1.82+2.25*u*u]) for u in np.linspace(-1,1,39)]
  chain(pts,.032,bronze)
  for p in pts[::2]:lamp(p-Z*.23,.322)
# River barges with masts, folded silk sails and paper lamps
for j in range(38):
 x=-11-.071*(j*1.03)+(-1 if j%2 else 1)*U(1.73,4.71);y=U(60,96)
 h=U(.279,.893);p=V([x,y,2.956]);a=U(-.74,.74)
 def q(u,v,z):return p+h*V([cos(a)*u+sin(a)*v,-sin(a)*u+cos(a)*v,z])
 f=np.linspace(-1,1,15)
 for s in [-1,1]:
  panel([[q(s*w*(1.-v**4),v,z+.19*v**4) for v in f] for w,z in [(.11,-.079),(.314,.225),(0,.225)]],wood)
  chain([q(s*.29*(1-v**4),v,.24+.19*v**4) for v in f],.019,gold)
  lamp(q(s*.25,0,.376),.179*h)
 if j%3:
  stick(q(0,0,.14),q(0,0,1.93),.019,black)
  for u in np.linspace(.45,1.65,6):
   def sail(v,z):return q(v*(2.-z*.61)*.25,.151*(1-v*v),z+.084*v)
   panel([[sail(v,z) for v in f] for z in [u,u+.236]],red if j%2 else [.79,.58,.272],18)
   chain([sail(v,u) for v in f],.011,wood)
for j in range(664):
 x=U(-39,15);y=U(58,132);z=U(4,22)
 if abs(x+12)<4.4 and y<94:continue
 lamp([x,y,z],U(.115,.374))
save('harbour')
xx=np.linspace(-68,45,161);yy=np.linspace(55.,173.,151)
panel([[[x,y,2.95] for x in xx] for y in yy],teal,52)
save('canal')

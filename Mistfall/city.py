from atelier import *
def hall(x,y,z,r,levels=1,detail=1,rot=0,aspect=.57):
 right=V([cos(rot),sin(rot),0]);deep=V([-sin(rot),cos(rot),0])
 def p(a,b,h):return V([x,y,z])+w*(right*a+deep*(aspect*b)+V([0,0,h]))
 w=r
 # Platform and stone plinth
 for a in [-.67,0,.67]:
  for t in [-.68,.68]:stick(p(a,t,-.78),p(a,t,.06),.094*w,stone,18,.077*w)
 for j in range(levels):
  w=r*(1-.52*j/levels)
  for side in range(4):
   def q(a,b,h):
    u,v=[(a,-b),(b,a),(-a,b),(-b,-a)][side]
    return p(u,v,h)
   def beam(a,b,z1,z2,d,rad,c,k=18):stick(q(a,d,z1),q(b,d,z2),rad*w,c,k)
   panel([[q(a,.64,b) for a in [-.65,.65]] for b in [-.04,.61]],wood)
   if j==0:
    panel([[q(a,.714,b) for a in [-.714,.714]] for b in [-.44,-.037]],stone)
    for h0 in [-.41,-.081]:beam(-.732,.732,h0,h0,.732,.038,stone)
    for a0 in [-.69,-.344,0,.344,.69]:beam(a0,a0,-.405,0,.724,.056,stone)
   panel([[q(a,b,-.036) for a in [-.78,.78]] for b in [0,.78]],black)
   panel([[q(a,b,.565) for a in [-.88,.88]] for b in [0,.88]],wood)
   for h,s,t,col in [(0,.79,.054,black),(.044,.8,.019,gold),(.16,.78,.014,red),(.501,.69,.041,red),(.59,.78,.047,teal)]:
    beam(-s,s,h,h,s,t,col)
   count=8 if detail and side%2==0 else 4
   for k in range(count):
    a=-.65+k*1.3/count;b=-.65+(k+1)*1.3/count
    salt=(sin(x*121+y*31+j*45+k*19+side*7)*937.134)%1
    panel([[q(a+.026,.652,h),q(b-.026,.652,h)] for h in [.1,.472]],np.array([[[0.,0.,salt],[1.,0.,salt]],[[0.,1.,salt],[1.,1.,salt]]]),43)
    beam(a,a,0,.52,.664,.022,red)
    if detail:
     beam(a,a,.031,.47,.686,.016,wood)
     for h in [.081,.471]:beam(a-.028,a+.028,h,h,.688,.014,gold)
     for h,g in [(.482,.074),(.532,.094),(.598,.098)]:
      beam(a*1.21-g,a*1.21+g,h,h,.81,.014,teal)
      stick(q(a*1.205,.663,h),q(a*1.205,.896,h),.021*w,red)
     beam((a+b)*.5,(a+b)*.5,.1,.48,.658,.009,black)
     beam(a,b,.359,.359,.664,.009,black)
     beam(a*1.2,a*1.2,.03,.187,.78,.016,red)
     stick(q(a,.65,.401),q(a*1.24,.827,.606),.024*w,gold)
     beam(1.18*a-.065,1.18*a+.065,.556,.556,.813,.027,red)
   def roof(u,v):
    d=.089+.866*(1-v)
    return q(u*(d+.053+v*(.43 if side%2==0 else -.038)),1.-v*(.913 if side%2==0 else .53),.58+.417*v**2+.171*(abs(u)**3.4)*(1-v)**1.7)
   # Continuous hipped roof with swept-up eaves
   def roof(u,v):
    return q(u*(1-v*(.53 if side%2==0 else .97)),1-v*(.97 if side%2==0 else .53),.59+.412*v*v+.176*(abs(u)**3.4)*(1-v)**1.7)
   N=20 if detail else 8
   us=np.linspace(-1,1,N+1)
   panel([[roof(a,b) for a in us] for b in np.linspace(0,1,6)],np.array([[[a,b,w] for a in us] for b in np.linspace(0,1,6)]),42)
   chain([roof(a,0) for a in us],.024*w,gold)
   chain([roof(a,0)-[0,0,.047*w] for a in us],.02*w,wood)
   for a in (us if detail else [-1,0]):
    if a>=1:continue
    chain([roof(a,b) for b in np.linspace(0,1,6)],w*(.023 if a==-1 else .009),gold if a==-1 else [.073,.18,.211])
   if detail:
    fin=roof(-1,0)
    chain([fin,fin+(fin-p(0,0,.3))*.068,fin+(fin-p(0,0,-.41))*.122],w*.018,gold)
    ball(fin+[0,0,.069*w],[.029*w]*3,gold,18,6)
    lamp(fin-[0,0,.151*w],.15*w)
  stick(p(-.51,0,1),p(.51,0,1),.039*w,gold)
  z+=.863*w
 if levels>1:
  stick(p(0,0,.035),p(0,0,.899),w*.063,gold,18,w*.005)
  for a in [.28,.41,.54,.67]:ball(p(0,0,a),V([.12,.12,.032])*w,gold,18,8)
def bridge(a,b,h,w,count,roof=False,*,arch=False,truss=False):
 a=V(a);b=V(b);d=unit(b-a);R=unit(np.cross(d,[0,0,1]))
 def p(t,s=0,z=0):return a+(b-a)*t+R*s*w+V([0,0,h*sin(t*pi)+z*w])
 for j in range(count):
  t=j/count;u=(j+1)/count
  panel([[p(v,s) for s in (-1,1)] for v in (t,u)],wood)
  for side in [-1,1]:
   panel([[p(v,side,h0) for v in (t,u)] for h0 in [-.32,0]],wood)
   stick(p(t,side,-.28),p(u,side,.5),.038*w,bronze)
   stick(p(t,side,.5),p(u,side,-.28),.038*w,bronze)
   if j%6==0 and not arch:
    stick(p(t,side,-.16),p(t,side,-4.32),w*.15,wood)
    stick(p(t,side,-3.32),p(min(t+2/count,1.),side,-.24),w*.105,red)
    stick(p(t,side,-3.32),p(max(t-2/count,0.),side,-.24),w*.105,red)
   for z in [-.24,.54]:stick(p(t,side,z),p(u,side,z),w*.074,gold if z>0 else wood)
   stick(p(t,side,-.41),p(t,side,.71),w*.084,red)
   if j%3==0:
    stick(p(t,side,.6),p(t,side,1.9),w*.041,bronze)
    lamp(p(t,side,1.72),w*.71)
   if roof:
    stick(p(t,side,.4),p(t,side,2.24),w*.067,red)
    panel([[p(v,side*1.41,2.09),p(v,0,2.93)] for v in [t,u]],teal,20)
    stick(p(t,side*1.41,2.09),p(u,side*1.41,2.09),.075*w,gold)
 if truss:
  # A paired lower chord carries the king posts into both abutments. The
  # central navigation arches are handled by the existing masonry arcade.
  ties=sorted(set(range(0,count,6))|{count})
  for j in ties:
   a0=j/count
   stick(p(a0,-1.,-4.17),p(a0,1.,-4.17),w*.117,wood)
   for side in (-1.,1.):
    stick(p(a0,side,-4.38),p(a0,side,-4.09),.211*w,bronze)
    stick(p(a0,side,-4.19),p(a0,side,-4.056),.217*w,gold)
    if j==count:stick(p(a0,side,-4.3),p(a0,side,-.19),.147*w,wood)
  for j,i in zip(ties,ties[1:]):
   t,u=j/count,i/count
   for side in (-1.,1.):
    step=np.linspace(t,u,7)
    for height,radius,tint in [(-4.237,.144,wood),(-3.93,.046,gold)]:
     chain([p(b,side,height) for b in step],radius*w,tint)
    stick(p(t,side,-4.137),p(u,side,-.369),w*.069,red)
    stick(p(u,side,-4.137),p(t,side,-.369),w*.069,red)
    if i-j>=4:
     half=(t+u)*.5
     stick(p(half,side,-4.16),p(half,side,-.23),w*.08,bronze)
     ball(p(half,side*1.08,-2.17),V([.174,.174,.178])*w,gold,18,7)
# Terraced city, secondary temples and cliff walks
for par in [(7,36,3,3.15,4,1,.04),(10.1,29,2.83,1.39,2,1,.31),(3.4,30,2.85,1.17,2,1,-.24),(-8.04,19.1,2.05,1.24,2,1,-.37),(-6.9,22.2,2.02,1.84,3,1,.36),(-11,17,4.69,1.94,4,1,.33),(10.63,16.4,.7,2.16,3,1,-.43),(14,23,7,2.31,4,1,-.43),(-16,35,8.82,2.68,4,1,.33),(-24,43,15.0,3.44,3,1,.3),(21,41,12.04,3.51,5,1,-.4),(-4,44,-1,2.3,2,1,.48),(2,59,4,4.1,6,1,.02),(22,58,15,5.62,4,0,-.43),(-30,52,11,4.3,6,0,.4)]:
 if par[0] not in (7,10.63,-11,2):hall(*par)
for x,y,z,r in [(6.8,32,3,5.72),(-6.9,20,2,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4),(2,59,4,5),(14,23,7,3.3)]:
 for j in range(11):
  ang=tau*j/11
  if sin(ang)<-.87:continue
  hall(x+cos(ang)*r*.78,y+sin(ang)*r*.78,z-.035*r,r*U(.116,.187),int(U(1,3.9)),0,ang+pi/2)
bridge((-10.97,17,4.71),(-7.45,19.8,2.15),.46,.212,17,True)
bridge((10.21,29,2.96),(14.27,23.14,7.18),.79,.23,28)
bridge((-9,21,2.17),(-16.1,34.7,8.88),1.4,.22,32)
bridge((8.85,17.9,1.),(10.1,29,3.08),1.2,.21,36,True)
bridge((15.4,23,7.2),(21,41,12.4),1.2,.37,34)
bridge((-15.3,36,9.),(-23.1,43,15.),1.4,.28,26)
for t in [.128,.507,.863]:
 hall(-6.9+t*13.7,20+t*12,2.11+t+1.42*sin(t*pi),.598 if t!=.507 else .79,1,1,.719)
for j in range(24):
 t=j/23;z=2+t+1.42*sin(t*pi)
 p=V([-6.9+13.7*t+.23,20+12*t-.26,z])
 stick(p,p+[0,0,1.12],.022,red)
 lamp(p+[0,0,.991],.239)
bridge((-17.1,48,6),(-2.27,48,6),1.1,.302,57)
save('palace')


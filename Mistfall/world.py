"""Five sets built in local co-ordinates. The water datum is 2.95 throughout."""
from atelier import *
import sys
exec((D/'city.py').read_text(encoding='utf-8-sig').split('# Terraced city')[0])
src=(D/'monuments.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def shrine'):src.index('shrine(7.08')])
exec(src[src.index('def arcade'):src.index('arcade((-6.')])
src=(D/'harbour.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def terrace'):src.index('# Central lotus')])
exec((D/'soundings.py').read_text(encoding='utf-8')[ (D/'soundings.py').read_text(encoding='utf-8').index('def crag'):].split('for layer')[0])
Z=V([0.,0.,1.])
from craft import spire,lantern,tread,brassTrim
def lamp(p,h):
 if h>=.532 or (abs(p[0])<12. and .373<h<.391 and p[1]>11.):lantern(p,h)
 else:
  from atelier import lamp as standard
  standard(p,h)
def circle(q,r,w,c):
 chain([q(a,r) for a in np.linspace(0,tau,121)],w,c)
foliage=np.random.default_rng(703)
def root(rock,a,level=9):
 # A point strictly on one triangle of the SAME mesh sent to the GPU.
 i=int(level);j=int(a*68/tau)%68
 s=.36*rock[i,j]+.27*rock[i,j+1]+.37*rock[i+1,j]
 return s
def sprays(q,rad,col,flower):
 # A woody spray with folded lanceolate leaves, separate veins and sunlit tips.
 if flower:
  from botany import cherry
  cherry(q,rad,col)
  return
 n=26
 f=foliage
 a=f.uniform(0,tau,n)
 d=unit(np.stack([1.3*np.cos(a),np.sin(a),f.uniform(-.63,1.,n)],1))
 e=unit(np.cross(d,Z));r=rad*f.uniform(.47,1.27,(n,1))
 b=q+.12*r*d
 mid=q+.69*r*d
 tip=q+r*d+Z*r*f.uniform(-.22,.15,(n,1))
 side=e*r*f.uniform(.135,.32,(n,1))
 v=np.stack([b,mid-side,mid+.103*r*Z,mid+side,tip],1)
 l=np.array([[0,1,2],[2,1,4],[0,2,3],[2,4,3]])
 normal=unit(np.cross(d,e))
 normals=unit(normal[:,None,:]+e[:,None,:]*np.array([0,.51,0,-.51,0])[None,:,None])
 colors=V(col)*f.uniform(.52,1.31,(n,1,1))*np.array([.41,.81,1.17,.92,1.21])[None,:,None]
 make(v,normals,colors,67 if flower else 68,(l+5*np.arange(n)[:,None,None]).reshape(-1,3))
def tree(p,h,col,flower=False):
 a=U(0,tau)
 d=V([cos(a),sin(a),0])
 trunk=p+h*(.19*d+.61*Z)
 stick(p-.13*unit(trunk-p),trunk,.069*h,wood,44,.028*h)
 for j in range(9):
  ang=a+2.41*j;t=j/9
  b=V([cos(ang),sin(ang),.15+t*.78])
  tip=trunk+h*(b*(.57-.22*t)+Z*(t-.72)*.36)
  start=p+(trunk-p)*(.51+.39*t)
  elbow=start*.36+tip*.64-Z*h*.076
  stick(start,elbow,.026*h,wood,44,.012*h)
  stick(elbow,tip,.014*h,wood,44,.004*h)
  for k in range(3 if flower else 1):
   q=tip+V([U(-.16,.16),U(-.19,.19),U(-.11,.13)])*h
   rad=h*U(.114,.235) if flower else h*U(.21,.34)
   stick(tip,q,.005*h,wood,44,.002*h)
   shade=V(col)*U(.51,1.42)
   sprays(q,rad,shade,flower)
   if not flower:ball(q,V([.89,.62,.46])*rad,shade*.74,47,6)
   if flower:
    for l in range(13):
     r=U(.012,.036)*h
     a1=U(0,tau);b1=U(-1.3,1.3)
     tip0=q+rad*V([1.36*cos(a1)*cos(b1),sin(a1)*cos(b1),.71*sin(b1)])
     tint=V(col)*U(.86,1.63)
     if l<5:
      twig=.41*q+.59*tip0
      stick(q,twig,.004*h,wood,44,.001*h)
      sprays(twig,rad*.57,tint,True)
def ranges(j):
 for layer,h in enumerate([45,31,18]):
  for k,x in enumerate(np.linspace(-144,126,22)):
   w=U(8.,18.)
   top=h*U(.52,1.58)*(.45+.55*min(1.,abs(x+24.)/46))
   crag(x,U(138,151)+layer*-21,top+(15 if j>3 else 0),w,layer)
 for side in [-1,1]:
  for i in range(13):
   crag(side*U(37,62),U(8.,106.),U(9,41)+(11 if j>3 else 0),U(7,13),1)
from sailing import junk,openwork
def observatory():
 ranges(1)
 for side in [-1,1]:
  for j in range(10):
   x=side*U(21,32);y=U(18,97);r=U(2.4,6.6);z=U(4.7,14.)
   rock=crag(x,y,z,r,0)
   if j%2:hall(x,y,z-.2,r*.46,j%3+1,0,U(-1,1))
   for i in range(6):
    a=U(0,tau);tree(root(rock,a,6+i%4),U(1.55,3.6),red if i%2 else [.06,.146,.044])
  for j in range(17):
   x=side*U(6,19);y=U(17,76)
   junk(V([x,y,2.965]),U(.83,2.95),U(.21,1.36),[.57,.028,.012] if j%3 else [.92,.527,.19])
  for y in [31,47,63]:
   p=V([side*6.45,y,3.63])
   terrace(*p,1.46,1.,False)
   stick(p,p+Z*5.9,.33,wood,18,.156)
   for h in [1.1,4.,5.,5.2,5.93]:stick(p+Z*h,p+Z*(h+.18),.37,gold)
   spire(*list(p+Z*6.11),2.28)
   for i in [-1,1]:
    stick(p+Z*5,p+[1.31*i,0,5.27],.111,red)
    lamp(p+[i*1.18,0,4.51],.95)
  x=side*16.
  terrace(x,73,5.,4.3)
  shrine(x,73,5.,3.15,3,.36)
  bridge((x,73,5.),(x*.56,73,6.1),.94,.41,24,truss=True)
 # Two stepped concentric rings, a dial and an openwork foundation
 for i,r in enumerate([11.4,9.68,8.31]):
  terrace(0.,73.,3.64+i, r,1,True)
 for s in [-1,1]:
  spire(s*8.6,73.,5.2,8.7)
  p=V([s*8.2,73.,5.2])
  for x in [-.61,.61]:stick(p+[x,0,0],p+[x,0,9.01],.26,wood,18,.163)
  for j in range(16):stick(p+[-.91,0,j*.56],p+[.91,0,j*.56],.067,gold)
 center=V([0,73.,15.6])
 def q(a,r):return center+r*V([cos(a),0,sin(a)])
 for r,d,c in [(9.86,.286,wood),(9.56,.148,gold),(9.12,.29,bronze),(8.77,.056,gold),(10.19,.047,gold)]:
  circle(q,r,d,c)
 for j in range(144):
  a=tau*j/144
  stick(q(a,8.81),q(a,10.19 if j%4 else 10.92),.051,bronze)
  if j%4==0:
   for s in [-1,1]:
    chain([q(a+s*.081,9.94),q(a+s*.054,10.66),q(a,11.51)],.077,gold)
   ball(q(a,9.69),[.191]*3,silk,19,7)
 save('lake')
 from orrery import build
 build()
if __name__=='__main__' and 'lake' in sys.argv:observatory()
def drifting(n,xspan,yspan,zspan,offset):
 for i in range(n):
  x=U(*xspan);y=U(*yspan);z=U(*zspan)-offset*.36
  if abs(x+offset*.09)<3.6 and z+offset*.36<10.:continue
  h=U(.196,.587)
  a=np.linspace(0,tau,11)
  def pt(q,r,w):return V([x+r*h*cos(q),y+r*h*sin(q),z+w*h])
  layers=[(.28,0,.79),(.403,.18,1.),(.42,.78,.51),(.29,1.,.36),(.01,1.,.15)]
  seed=U(0,tau)
  panel([[pt(q,r,t) for q in a] for r,t,b in layers],[[[seed,b,1.] for q in a] for r,t,b in layers],61)
def festival():
 ranges(2)
 for s in [-1,1]:
  for j in range(14):
   y=16+5.7*j;x=s*(8.3+1.18*sin(y*.18))
   z=3.58+U(0,.56)
   terrace(x,y,z,3.18,1.43,False)
   hall(x,y,z+.13,2.74,j%3+1,j%4==1,.23*s+pi/2,.8)
   for u in [-1,1]:
    p=V([x-s*2.93,y+u*1.17,z+.16])
    hall(*p,1.06,1,0,.16,1.)
    for k in range(4):
     q=p+[-s*1.08,(k-1.5)*.45,.38]
     lamp(q,.384)
   a=V([x-3.65*s,y,3.26])
   for k in range(15):
    p=a+[0,(k-7)*.411,0.]
    panel([[p+[w,dy,0] for w in [-.81,.81]] for dy in [0,.39]],wood)
    if k%3==0:
     stick(p+[-s*.68,0,-.63],p+[-s*.68,0,.62],.068,red)
     lamp(p+[-s*.68,0,.89],.39)
   if j%3==0:
    junk(a+[-s*1.67,-.87,-.28],1.21,pi/2,[.81,.414,.123],'market')
   if j%2:
    terrace(s*15.1,y,6.,4.41,1.47,False)
    hall(s*15.11,y,6.2,3.82,4,0,.33*s)
   if j%3==0:
    for i in range(3):tree(V([x-s*2.1,y+U(-2.3,2.3),z]),U(1.47,3.17),[.44,.116,.013])
 for j,y in enumerate([21,30,43,52,68,74]):
  for k in range(2):
   nodes=[V([x,y+.72*k,10.2+.79*k+.041*x*x+.57*cos(y*.37)]) for x in np.linspace(-9.,9.,43)]
   chain(nodes,.019,bronze)
   for i,p in enumerate(nodes):
    if i%2==k:
     h=.57 if i%3 else .77
     stick(p,p-Z*.21,.0067,bronze)
     lamp(p-Z*(.14+h*.443),h)
 for y,z,r in [(35.,7.4,7.1),(77.,8.,7.6)]:
  a=(-r,y,z);b=(r,y,z)
  bridge(a,b,.96,.44,34,False,arch=True);arcade(a,b,.96,.44,1)
  for s in [-1,1]:
   terrace(s*r,y,z,2.51)
   shrine(s*r,y,z,2.13,2,.21)
 for y in [80.,91.]:
  terrace(0.,y,4.,4.)
  shrine(0.,y,4.03,4.,4 if y<90 else 6,.0)
 drifting(850,(-34.,27.),(24.,104.),(7.,31.),36.)
 save('market')
def lotus(p,r,bloom):
 p=p.copy();p[2]=2.953
 u=np.linspace(0,tau-.25,91 if r>.82 else 49);q=np.linspace(0,1,18 if r>.82 else 9)
 def pad(a,t):
  return p+V([cos(a),sin(a),.044*sin(6*a)*t+.024*sin(11*a+.746)*t+.081*t+.019*t*sin(25*a)**4])*r*t*(1.+.034*sin(11.*a))
 panel([[pad(a,t) for a in u] for t in q],[[V([a,t,r]) for a in u] for t in q],80)
 if r>.5:
  for a in u[::2]:
   chain([pad(a,t)+Z*.002 for t in q],.0027*r,[.14,.28,.092],66)
  for i in range(7):
   a=foliage.uniform(.3,5.9);t=foliage.uniform(.44,.88)
   ball(pad(a,t)+Z*.006,r*foliage.uniform(.012,.034)*V([1.,1.,.77]),[.3,.6,.58],70,16 if r>.82 else 9)
 if not bloom:return
 h=U(.68,1.29)
 stem=p+Z*r*(.81 if abs(p[0]-.19)<.001 else h)
 arc=[p+(stem-p)*u+V([.044,-.027,0])*r*sin(pi*u) for u in np.linspace(-.04,1,11)]
 chain(arc,r*.016,[.096,.217,.051],66)
 from botany import flower
 flower(stem,r)
def pond():
 ranges(3)
 for side in [-1,1]:
  for i in range(11):
   y=17.+5*i
   x=side*(U(7.6,10.6) if i<6 else U(12.2,16.3))
   # Keep the hillside clear of the eastern crane.
   if side>0 and 26.<y<42.:x+=11.
   h=U(3.64,5.1)
   rock=crag(x,y,h,3.92,0)
   tree(V([x,y,h-.09]),U(3.11,5.26),[.94,.257,.321] if i%3 else [.96,.63,.52],True)
   for j in range(4):
    a=U(-1.04,1.11);p=root(rock,a if side<0 else pi-a,4+j%3)
    tree(p,U(.43,1.41),[.017,.137,.072])
    if j%2:lamp(p+Z*.59,.59)
  for j in range(7):
   terrace(side*18.,56.+j*5.,5.,3.8,1.19,False)
   hall(side*18,56.+j*5.,5.,U(2.17,3.11),j%4+1,0,U(-.4,.4))
 for k in range(318):
  x=U(-10,10);y=U(13,51)
  if abs(x)<1.44 and y<20.:continue
  if (x-.19)**2+(y-21.)**2<1.19:
   U(2.972,3.013);U(.19,.68)
   if k%3==0:U(.68,1.29)
   continue
  lotus(V([x,y,U(2.972,3.013)]),U(.19,.68),k%3==0)
 for x,y,r in [(.19,21.,.86),(1.41,22.,.64),(-1.51,19.,.63)]:lotus(V([x,y,3.016]),r,True)
 for j in range(85):
  x=U(-10.,10.);y=U(19.,54.)
  if y<28. and abs(x)<1.69:continue
  p=V([x,y,3.019])
  ball(p,[.146,.143,.079],wood,18,6);lamp(p+Z*.126,.178)
 terrace(0.,52.,3.83,5.34)
 shrine(0,52.,3.9,4.3,2,.04)
 for s in [-1,1]:
  bridge((s*4.8,52.,3.91),(s*13.,46.,4.52),.88,.46,27,False,arch=True)
  arcade((s*4.8,52.,3.91),(s*13.,46.,4.52),.88,.46,1)
  a=V([s*5.11,43.,3.01])
  for v in [-1.,1.]:
   stick(a+[0,v*.67,0],a+[0,v*.67,5.4],.217,red)
   for h in [.46,4.16,4.79]:stick(a+[0,v*.67,h],a+[0,v*.67,h+.26],.26,gold)
  lamp(a+[-s*.66,0,3.81],1.)
 for r,d,col in [(5.21,.27,wood),(5.48,.087,gold),(5.02,.073,gold)]:
  circle(lambda a,w:V([w*cos(a),43.,6.42+w*sin(a)]),r,d,col)
 for i in range(43):
  a=tau*i/43
  ball(V([5.23*cos(a),42.77,6.42+5.23*sin(a)]),[.071]*3,silk,19,6)
 for j in range(2200):
  p=V([U(-12,12),U(20,59),U(8.7,12.1)])
  a=U(0,tau);r=U(.013,.062);dx=V([cos(a),sin(a),.31])*r;dy=V([sin(a),-cos(a),.61])*r
  seed=U(0,1)
  panel([[p+t*dx+w*dy*.51*sqrt(max(0.,1.-t*t))+Z*.24*r*t*t for w in [-1.,1.]] for t in np.linspace(-.994,.994,7)],[seed,a,0],64)
 # A damselfly hovers above the blossom. Wings fold about their thoracic joints.
 for j in range(11):
  p=V([-.009*j,0.,-.00032*j*j])
  ball(p,[.007,.005-.00023*j,.005-.00023*j],[.029,.53,.51] if j%2 else [.024,.107,.15],71,8)
 ball([.008,0,0],[.017,.011,.011],[.03,.27,.286],71,12)
 for side in (-1,1):
  ball([.024,.006*side,.003],[.007,.006,.007],[.067,.81,.69],71,14)
  ball([.027,.009*side,.004],[.0046,.0026,.0048],[.007,.063,.091],71,9)
  ball([.029,.0104*side,.006],[.0012,.0012,.0012],[1.36,1.61,1.87],71,7)
  for leg in (-1.,0.,1.):
   t=V([.012+.006*leg,.002*side,-.005])
   chain([t,t+[leg*.007,.009*side,-.004],t+[leg*.009,.013*side,-.014],t+[leg*.003,.01*side,-.018]],.00077,[.011,.04,.049],71)
  for j in (-1,1):
   def wing(t,w):
    return V([.007+.024*j*t-.027*t*t+.011*w*sin(pi*t)**.67,side*t*.11,.017*t+.006*t*t+.003*w*w])
   panel([[wing(t,w) for w in [-1,0,1]] for t in np.linspace(0,1,18)],[.37,.72,.79],72)
   for t in np.linspace(.18,.91,13):
    chain([wing(t-.018,-.9),wing(t,.0),wing(t+.046,.91)],.000217,[.076,.293,.32],72)
   for w in (-1.,0.,1.):
    chain([wing(t,w) for t in np.linspace(0,1,12)],.00058,[.07,.227,.24],72)
 save('gardenlake')
if __name__=='__main__':
 if 'market' in sys.argv:festival()
 if 'pond' in sys.argv:pond()

def stair(y):return 3.07+.352*(y-10.)
def shrine_gate(y,r):
 z=stair(y)
 for s in [-1,1]:
  p=V([s*r,y,z])
  for dy in [-.41,.41]:
   q=p+[0,dy,-.92]
   stick(q,q+Z*8.05,.303,red,18,.238)
   for h,col in [(.36,stone),(1.28,bronze),(1.51,gold),(6.39,gold),(6.83,teal),(7.17,gold)]:
    stick(q+Z*h,q+Z*(h+.162),.347,col)
  stick(p+[-s*.83,0,5.8],p+[s*1.19,0,6.46],.132,gold)
  lamp(p+[-s*.71,0,5.24],.846)
  spire(p[0],p[1],p[2]+7.91,1.94)
 for t,col,w in [(5.69,red,.16),(5.97,gold,.094),(6.81,wood,.241),(7.14,gold,.136)]:
  chain([V([u*r,y,z+t+.74*(abs(u)/1.62)**4]) for u in np.linspace(-1.62,1.62,33)],w,col)
 for side in [-1,1]:
  def roof(u,b):return V([u*r,y+side*(1-b)*1.44,z+6.91+.98*b*b+.94*(abs(u)/1.62)**4])
  a=np.linspace(-1.62,1.62,53)
  panel([[roof(u,b) for u in a] for b in np.linspace(0,1,8)],[[[u,b,r] for u in a] for b in np.linspace(0,1,8)],42)
  chain([roof(u,.0) for u in a],.117,gold)
  for u in a[::8]:lamp(roof(u,0)-Z*.367,.436)
def mountain():
 ranges(4)
 for j in range(198):
  y=7+j*.333
  z=stair(y)
  tread(j,y,z)
  for s in [-1,1]:
   p=V([s*2.73,y,z])
   panel([[p+V([0,t,.352*t+h]) for t in [0,.335]] for h in [-1.96,0]],wood)
   if j%3==0:
    stick(p-Z*.34,p+Z*1.17,.113,red)
    brassTrim(p)
    stick(p+Z*.96,p+[0,1.,1.312],.076,gold)
    stick(p-Z*.11,p+[0,1.,.242],.167,bronze)
    if j%9==0:
     stick(p,p-Z*43.,.28,wood,18,.44)
     lamp(p+Z*1.497,.548)
     chain([p-Z*3.1,p+[0,2.,-.16]],.18,red)
 for j,y in enumerate([17.,31.,46.,61.]):shrine_gate(y,3.05+.18*j)
 for s in [-1,1]:
  for j in range(6):
   y=19.+10.*j
   x=s*(13.+2.7*cos(3.1*j)+U(-.41,.41))
   h=stair(y)+U(-3.17,1.9)
   r=U(3.7,6.2)
   # The east terrace must sit upstream of the falling water. Otherwise its
   # retaining wall shears off the curtain below the top stair landing.
   if s==1 and j==2:
    x,y,h,r=17.83,43.31,16.39,4.31
   rock=crag(x,y,h,r,1)
   terrace(x,y,h,r*.613,1.,False)
   hall(x,y,h+.21,r*.44,2+j%3,0,.12*j)
   if j%2:bridge((s*2.74,y,stair(y)),(x,y,h+.17),1.,.374,24,truss=True)
   for i in range(9):
    a=i*2.4
    tree(root(rock,a,7+i%4),U(.94,2.91),[.543,.073,.014] if i%4 else [.046,.132,.061])
  for j in range(6):
   y=U(41.,97.);x=U(21.,33.)*s;h=U(14.,42.)
   crag(x,y,h,5.36,1)
   hall(x,y,h-.16,3.21,4,0,.27*j)
 for r,z in [(12.,23.19),(9.,25.2),(6.7,27.21)]:
  terrace(0.,78.,z,r)
 shrine(0.,78.,27.24,5.94,4,.17)
 for s in [-1,1]:
  for v in [-1,1]:spire(6.09*s,78+4.29*v,25.61,9.87)
  bridge((s*8.,78.,25.),(s*26.,83.,28.),2.51,.47,47,True,truss=True)
  hall(s*26.,83.,28.3,4.43,4,0,.15)
  terrace(s*26.,83.,28.,6.)
 def q(a,r):return V([r*cos(a),83.,36.+r*sin(a)])
 for r,d,c in [(13.19,.27,bronze),(12.71,.13,gold),(12.39,.09,gold),(14.,.081,gold)]:
  circle(q,r,d,c)
 for i in range(128):
  a=tau*i/128
  for s in [-1,1]:
   stick(q(a+.022*s,13.12),q(a,14.9 if i%4 else 16.12),.069,gold)
  if i%2==0:ball(q(a,12.81),[.21]*3,silk,19,6)
 save('pilgrimage')
 # Repurpose the actual waterfall meshes, including their rock ledges and ballistic spray.
 # Use a known whole cascade, isolated by its ripple panels and ordered source geometry.
 script=(D/'cascades.py').read_text('utf-8')
 script=script[:script.index('falls=[')]+'falls=[(-12,38,13.54,5.25),(14,45,16.03,6.8),(-16,61,21.03,7.22),(16,66,22.61,6.33),(-6.95,78,24.11,10.07),(10.06,78,23.92,9.97)]'+script[script.index('\ndef field'):]
 exec(script.replace("save('cascades')","save('silverspray')"),dict(globals()))
def highland():
 ranges(5)
 for s in [-1,1]:
  for j in range(10):
   y=U(21.,99.);x=U(18.,35.)*s;h=U(13.,29.)
   r=U(3.8,8.14)
   rock=crag(x,y,h,r,1)
   if j%2:
    terrace(x,y,h-.24,r*.45,1.,False)
    hall(x,y,h-.1,r*.43,3,0,.1*j)
   for k in range(6):
    a=k*2.4
    tree(root(rock,a,8+k%4),U(1.41,3.05),[.029,.164,.103])
  crag(15.*s,89.,15.,8.4,1)
  terrace(15.*s,89.,15.,6.71)
  shrine(15.*s,89.,15.,4.73,3,.31)
  bridge((15.*s,89.,15.),(0.,96.,17.),1.76,.42,37,True,truss=True)
 crag(0.,96.,17.,7.,1)
 hall(0.,96.,17.,5.42,5,0,.07)
 save('cloudsea')
if __name__=='__main__':
 if 'mountain' in sys.argv:mountain()
 if 'sky' in sys.argv:highland()

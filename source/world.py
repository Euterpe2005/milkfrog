coll('02   /   The Sunken Sky')
# Batch distant silhouettes into manageable landscape layers.
cache={}
class Group:
 def __init__(self):
  self.v=[];self.f=[];self.c=[]
 def add(self,v,f,c):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in a) for a in f)
  if isinstance(c,str):c=color(c)
  self.c.extend(c if isinstance(c,list) else [c]*len(v))
 def rock(self,p,r,h,detail=1,j=.18,rot=None):
  if detail not in cache:
   bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=detail,radius=1);bm.verts.index_update()
   cache[detail]=([tuple(v.co) for v in bm.verts],[tuple(i.index for i in f.verts) for f in bm.faces]);bm.free()
  v,f=cache[detail];vv=[]
  for a in v:
   t=u(1-j,1+j);q=V((a[0]*r[0]*t,a[1]*r[1]*t,a[2]*r[2]*t))
   if rot:q=rot@q
   vv.append(V(p)+q)
  self.add(vv,f,h)
 def stick(self,a,d,r,r2,h,k=7):
  t=V(d)-V(a);rot=t.to_track_quat('Z','Y')
  v=[V(pt)+rot@V((cos(i*tau/k)*w,sin(i*tau/k)*w,0)) for pt,w in [(a,r),(d,r2)] for i in range(k)]
  self.add(v,[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]+[tuple(range(k,2*k))],h)
 def make(self,n,m=None,par=None,smth=False):
  o=mesh(n,self.v,self.f,m or stone,par,smth);tint(o,self.c);return o
stone=mat('Basalt • mineral',None,.17)
haze=mat('Valley • atmosphere',None,.64)
jade=mat('Moss',None,.23)
shine=mat('Fire • dust',None,4)
def emit(n,strength=1):
 m=mat(n,None);nt=m.node_tree;em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=strength
 nt.links.new(next(a for a in nt.nodes if a.type=='VERTEX_COLOR').outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
 m.cycles.emission_sampling='NONE'
 return m
def backdrop(o):
 o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return o
sky=emit('Aurora',1.48)
v=[];f=[];cols=[];N=180
for j in range(111):
 t=-.72+j*.016
 for i in range(N):
  a=tau*i/N
  v.append((190*sin(a)*cos(t),190*cos(a)*cos(t),190*sin(t)))
  grad=[(-.72,'403566'),(-.19,'ba81a7'),(-.049,'ffbc99'),(.025,'ffdfab'),(.113,'fa9c94'),(.20,'946ca2'),(.325,'41457e'),(.56,'162b54'),(1.1,'081839')]
  for (lo,h),(hi,h2) in zip(grad,grad[1:]):
   if lo<=t<=hi:
    co=mix(color(h),color(h2),sm((t-lo)/(hi-lo)));break
  glow=exp(-((sin(a)+.19)**2*14+(t-.074)**2*45))*max(0,cos(a))
  cols.append(tuple(x+glow*y for x,y in zip(co,(2,1.1,.32))))
  if j:
   p=(j-1)*N+i;q=(j-1)*N+(i+1)%N;f.append((p,q,q+N,p+N))
dome=backdrop(mesh('Painted evening',v,f,sky));tint(dome,cols)
stars=Group()
for i in range(950):
 x=u(-126,126);z=u(19,99);r=.012+random.random()**5*.13
 stars.rock((x,118,z),(r,r,r),pick(['f5e2c9','aedffe','ffd399']))
backdrop(stars.make('Firmament',shine))
# A ringed gas giant, complete geometry with a banded surface and rim light
planet=obj('The sleeping giant',(-21,89,22))
o=backdrop(ball('Iridescent stratosphere',(0,0,0),(13,13,13),sky,planet,160))
cols=[]
for v in o.data.vertices:
 x,y,z=v.co;t=z-x*.22
 q=.39+.22*sin(t*12)+.08*cos(t*58)+.035*sin(138*t)
 co=mix(color('644582'),color('f9b294'),q)
 co=mix(co,color('ffce9b'),cl(.67*x-.58*z+.17))
 cols.append(mix(co,color('fff1d6'),(1-abs(y))**5))
tint(o,cols)
g=Group()
rot=Euler((.41,-.33,0)).to_matrix()
for r,w,h in [(14.6,.13,'efad97'),(15,.74,'ffc2a6'),(16,1.4,'f9b086'),(17.6,.24,'ffd9b5'),(18,.5,'f8c9ab'),(19,.08,'ffe6bc'),(21,.04,'fff3d3')]:
 v=[rot@V((rr*cos(i*tau/192),rr*sin(i*tau/192),0)) for i in range(193) for rr in (r,r+w)]
 g.add(v,[(i,i+1,i+3,i+2) for i in range(0,384,2)],h)
backdrop(g.make('Rings of amber',sky,planet))
sun=mat('Heart of the sun','ffdfaf',9)
backdrop(ball('Setting sun',(-13,134,12),(4.5,4.5,4.5),sun,seg=64))
for layer,(dist,co,base) in enumerate([(94,'c18ca1','f9bd9f'),(69,'927b9f','e8acaa'),(50,'615b85','e5b0ad')]):
 g=Group()
 for j in range(46):
  x=u(-.95,.95)*dist;y=dist+u(-4,4);z=(u(-.03,.087)+.23*abs(x/dist)**1.4)*dist
  w=u(.032,.108)*dist
  for l in range(5):
   p=(x+u(-w,w),y+u(-2,2),z-u(0,.12)*dist)
   g.rock((p[0],p[1],p[2]-18),(w*u(.35,.86),w*.66,18),mix(color(co),color(base),u(.01,.45)),2,.1)
 for i,pt in enumerate(g.v):g.c[i]=mix(g.c[i],color(base),.83*sm((.11-pt[2]/dist)/.26))
 backdrop(g.make('Distant peaks '+str(layer+1),sky))
fog=mat('Mist • bounce',None,.66)
g=Group()
for i in range(1230):
 x=u(-54,54);y=u(5,72);z=-6.5+sin(y*.29+x*.21)*1.4+u(-1.4,1.6)
 r=u(.62,3.36)
 g.rock((x,y,z),(1.5*r,r,r*.72),'ffffff',2,.09)
for i,(x,y,z) in enumerate(g.v):
 g.c[i]=mix(color('625f9d'),color('ffcebd'),sm((z+7)/7)*.8+.04)
backdrop(g.make('Sea of clouds',fog,smth=True))
# Trees with forked branches, clusters of blossom and hanging racemes
def tree(g,x,y,z,h):
 wood='432638'
 def branch(p,ang,l,r,k):
  d=V((cos(ang)*l,sin(ang)*l,l*u(.37,.8)))
  if k==3:d=V((.12*l,.09*l,l))
  a=V(p)+d*.55+V((-.09*l,.05*l,.08*l));b0=V(p)+d
  g.stick(p,a,r,r*.78,wood);g.stick(a,b0,r*.8,r*.58,wood)
  if k:
   for i in range(4 if k==3 else 3):branch(b0,ang+(1.57*i if k==3 else (i-1)*.85)+u(-.4,.4),l*.65,r*.54,k-1)
  else:
   for j in range(4):
    q=b0+V((u(-l,l),u(-l,l),u(-.31,.31)*l))
    g.rock(q,(l*1.09,l*.86,l*u(.34,.69)),pick(['f45370','ff96a0','e74578','ffb2ab','ca3765']),2,.23)
   if random.random()<.67:g.stick(q,q-V((.01,.01,u(.4,2.1)*l)),.18*l,.009,'ef7094',4)
 branch((x,y,z),u(0,tau),h*.48,.065*h,3)
waters=Group();strands=Group()
def fall(x,y,z,w):
 for i in range(21):
  k=(i/20-.5);dx=w*k
  c=pick(['69cbd5','afffff','b5e1ee','65dabf','e9fffc','a3e3f3'])
  y0=y+u(-.046,.046)*w
  vv=[];cc=[]
  for l in range(21):
   t=l/20
   p=(x+dx*(1+t*.48)+.19*t*sin(t*7+x),y0-w*(1-exp(-12*t))*.65,z+.024-17*t*t)
   for s in [-1,1]:
    vv.append((p[0]+s*w*(.037+.044*t),p[1],p[2]))
    cc.append(mix(color(c),color('c8b7dd'),sm(t)))
  waters.add(vv,[(a,a+1,a+3,a+2) for a in range(0,40,2)],cc)
 for i in range(60):
  dx=u(-.64,.64)*w;zz=u(0,13)
  strands.stick((x+dx,y-.77*w,z-zz),(x+dx+.01,y-.77*w,z-zz-u(.07,.65)),.009*w,.004*w,'c8ffff',4)
def island(x,y,z,r,h,count,water=True):
 g=Group()
 for i in range(65):
  a=u(0,tau);rad=r*u(.34,.89);height=h*(1-.65*rad/r)*u(.64,1.22)
  w=r*u(.12,.29)
  p=(x+rad*cos(a),y+rad*sin(a),z-u(.1,.32)*r)
  g.rock((p[0],p[1],p[2]-.615*height),(w,w*.83,height*.68),pick(['363455','39416a','514368','403550','27435a']),2,.22)
  g.rock(p,(w*1.12,w,.15*r),pick(['277471','479a79','1c635d','82aa60']),2)
  if i%2:g.stick(p,(p[0]+.065,p[1],p[2]-u(.22,.8)*h),.018*r,.004*r,'39806b',4)
 g.rock((x,y,z-h*.48),(r*.78,r*.76,h*.56),'363450',2,.14)
 g.rock((x,y,z-r*.14),(r,r,.16*r),'569259',2,.06)
 for i in range(count):
  a=u(0,tau);rr=r*u(.43,.79)
  tree(g,x+rr*cos(a),y+rr*sin(a),z-.12*r,r*u(.33,.65))
 g.make('Hanging garden',haze)
 if water:fall(x-.16*r,y-r,z-.08*r,r*.31)
island(6.8,32,3,5.9,13,9)
island(-6.9,20,2,3.4,9,5)
island(10,16,1.1,3.5,9,4)
island(-14,36,8.8,2.4,6,2)
island(16,39,11,2,5,2)
island(-2.4,32,-3.6,1.8,4,2,False)
for i in range(14):
 x=pick([-1,1])*u(12,31)
 island(x,u(28,53),u(1.8,12.7),u(.58,1.31),u(1.4,3.39),0,False)
waters.make('Celestial falls',emit('Glacial light',1.74))
o=strands.make('Silver threads',shine)
for f in [1,432]:key(o,'location',f,(0,0,-(f-1)*.012))
# Seven-storey mountain shrine
g=Group();lamps=Group()
def shrine(x,y,z,r,num):
 for j in range(num):
  w=r*(1-.56*j/num);height=w*.74
  g.stick((x,y,z),(x,y,z+height),w*.55,w*.52,'642b3b',8)
  for k in range(16):
   a=tau*k/16;dx=w*.54*cos(a);dy=w*.54*sin(a)
   lamps.stick((x+dx,y+dy,z+.14*w),(x+dx,y+dy,z+.53*w),.053*w,.053*w,'ffb450',4)
  for k in range(8):
   a=tau*k/8;dx=w*.64*cos(a);dy=w*.64*sin(a)
   g.stick((x+dx,y+dy,z),(x+dx,y+dy,z+height),.049*w,.039*w,'b33731')
  z+=height
  for i in range(8):
   vv=[]
   for t in [0,.12,.65,1]:
    for m in range(7):
     a=tau*(i+m/6)/8;d=abs(m-3)/3
     rr=w*(1-.7*t)*(1+.09*d*d)
     vv.append((x+rr*cos(a),y+rr*sin(a),z+w*(.13*d**3*(1-t)+.34*t*t)))
   for l in range(3):
    for m in range(6):
     k=l*7+m;g.add([vv[q] for q in (k,k+1,k+8,k+7)],[(0,1,2,3)],'e59c42' if l==0 else '18334a')
   lamps.rock(vv[0],(.032*w,)*3,'ffb53c')
  z+=.23*w
 g.stick((x,y,z),(x,y,z+1.14*r),.11*r,.003,'dfaa45')
 for k in range(5):g.rock((x,y,z+(.18+.14*k)*r),(.135*r,.135*r,.048*r),'f7b249')
shrine(6.8,32,2.8,2.32,5);shrine(3.6,32,2.7,1.03,3);shrine(10,31,2.6,1.24,3)
shrine(-7,20,1.85,1,3)
g.make('Palace of the tides',haze);lamps.make('A thousand windows',shine)
g=Group()
for i in range(81):
 t=i/80;x=-6.9+13.7*t;y=20+12*t;z=2+t+1.42*sin(t*pi)
 if i:
  g.stick(old,(x,y,z),.155,.156,'7a3944',8)
  for s in [-1,1]:
   a=V((.23*s,-.26*s,.38))
   g.stick(V(old)+a,V((x,y,z))+a,.037,.037,'cb6140')
   if i%3==0:g.stick(V((x,y,z))+a,V((x,y,z))+a-V((0,0,.48)),.039,.047,'963332')
 old=(x,y,z)
g.make('The endless crossing',haze)

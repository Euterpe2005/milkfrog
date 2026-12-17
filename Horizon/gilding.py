from atelier import *
# Relief spandrels, inset enamel and gilded vines
def disk(a,r,y=-.18):return V([r*cos(a),y,1.934+r*sin(a)])
for rad in [.221,.268,.519,.676,.71]:
 chain([disk(a,rad,-.171) for a in np.linspace(0,tau,153)],.0069,bronze if rad==.519 else gold,8)
for i in range(64):
 a=i*tau/64
 ball(disk(a,.694,-.177),[.012,.013,.019],jade if i%2 else bronze,8,8)
 if i%2==0:
  pts=[disk(a+.057*sin(tau*u),.217+.109*sin(pi*u),-.19) for u in np.linspace(0,1,20)]
  chain(pts,.0055,gold,8)
  pts=[disk(a+.049*sin(tau*u),.703+.135*sin(pi*u),-.104) for u in np.linspace(0,1,18)]
  chain(pts,.009,bronze,8)
  ball(disk(a,.189,-.188),[.008]*3,gold,21,6)
for s in [-1,1]:
 for x,z,h in [(.975,1.85,.43),(.964,2.49,.38),(.99,1.014,.344),(.553,.553,.329),(.49,3.092,.438)]:
  for side in [-1,1]:
   path=[]
   for u in np.linspace(0,1,57):
    a=u*tau*1.64;r=(1-u)*h*.69
    path.append([s*(x+r*cos(a)), -.102,z+side*r*sin(a)])
   chain(path,.012,bronze,8)
   for j in [5,10,15,21,27]:
    a=V(path[j]);b=V(path[j+1]);d=unit(b-a);r=V([d[2],0,-d[0]])
    for side2 in [-1,1]:
     pts=[[a+t*.104*d+side2*.101*r*t+v*.027*sin(t*pi)*r+[0.,-.017*sin(t*pi),0.] for v in (-1,0,1)] for t in np.linspace(0,1,7)]
     panel(pts,gold if j%2 else jade,8)
 for h in [.105,.17,2.817,2.876]:
  stick((s*.124,-.089,h),(s*1.399,-.089,h),.009,gold,8)
for i in range(20):
 a=tau*i/20
 ball([.67+.137*cos(a),-.194,1.55+.137*sin(a)],[.01,.012,.01],bronze if i%2 else gold,8,8)
save('inlay')
# Sculpted stone gate and cutwork lantern niches
for s in [-1,1]:
 for j in range(6):
  z=.205+j*.418
  for size,m in [(.166,bronze),(.121,gold)]:
   chain([(s*1.81+size*cos(a),-.438,z+size*sin(a)) for a in np.linspace(0,tau,5)],.014,m,8)
  ball([s*1.81,-.449,z],[.047,.024,.064],jade,8,9)
 for x in [1.532,2.066]:
  for j in range(2):
   chain([(x*s+.022*sin(15*z+j*pi),-.447+.023*cos(15*z+j*pi),z) for z in np.linspace(.009,2.49,108)],.019,gold if j==0 else bronze,8)
 for j in range(4):
  h=.154+.103*j
  stick([s*1.78,-.792,h],[s*1.78,-.792,h+.102],.25-.026*j,stone if j%2 else bronze,18)
 for y in [-8,-6.44,-4.7,-2.86,-1.44]:
  x=s*(1.89+.16*cos(y))
  for j in range(3):
   w=.221-.042*j
   stick([x,y,.091*j],[x,y,.091*(j+1)],w,stone)
  stick([x,y,.26],[x,y,.67],.069,teal,18,.103)
  stick([x,y,.628],[x,y,.689],.185,bronze)
  lamp([x,y,.837],.336)
  stick([x,y,.984],[x,y,1.153],.222,teal,18,.042)
  ball([x,y,1.171],[.041]*3,gold)
  for a in np.linspace(0,tau,7):
   v=V([x+.127*cos(a),y+.127*sin(a),.69])
   stick(v,v+[0,0,.31],.014,bronze)
 for z in [2.58,2.71,2.84]:
  pts=[V([s*(1.96+.141*cos(13*u)),-.613-.16*sin(pi*u),z+1.1*u]) for u in np.linspace(0,1,45)]
  chain(pts,.013,bronze,8)
for r in [1.515,1.58,1.954,2.014]:
 chain([[r*cos(a),-.463,2.49+r*sin(a)] for a in np.linspace(0,pi,105)],.022,gold,8)
for j in range(1,44):
 a=j*pi/44
 chain([[r*cos(a+t),-.46,2.49+r*sin(a+t)] for r,t in [(1.6,0),(1.745,.035),(1.94,0),(1.745,-.035),(1.6,0)]],.013,bronze,8)
 ball([1.753*cos(a),-.48,2.49+1.753*sin(a)],[.032]*3,jade,8,8)
save('carving')
# The silk moth is oriented in the XZ plane
for i,s in enumerate([-1,1]):
 for j in [0,1]:
  def petal(a,t):
   u=(.032+.1*a)*t
   x=(.049+.11*a-.056*a*a)*t;z=(.125-.087*a-.021*a*a)*t
   if j:x=(.024+.092*a-.044*a*a)*t;z=(-.137+.121*a+.021*a*a)*t
   return [s*x,-.012*t+.014*sin(t*pi)+.007*sin(5*a),z]
  panel([[petal(a,t) for a in np.linspace(0,1,26)] for t in np.linspace(.001,1,10)],silk,36)
  for a in np.linspace(0,1,8):chain([petal(a,t) for t in np.linspace(.014,1,7)],.0013,bronze,18)
  chain([petal(a,1) for a in np.linspace(0,1,31)],.0021,gold,33)
  for a in [.26,.48,.71]:
   ball(V(petal(a,.81))-[0,.002,0],[.006,.002,.008],gold,33,8)
 if i==0:
  ball([0,-.009,0],[.011,.011,.056],bronze,8)
  for a in [-1,1]:chain([[0,-.013,.041],[a*.012,-.019,.076],[a*.032,-.017,.089]],.00127,gold,33)
 save('wing'+str(i))
# Sky lanterns recede deep into the pass.
for i in range(265):
 x=U(-20,23);y=U(15,48);z=U(-6,13)
 if abs(x)<5 and z>3 and i%5:continue
 lamp([x,y,z],U(.083,.30))
save('festival')

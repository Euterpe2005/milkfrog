from atelier import *
def hall(x,y,z,r,levels=1,detail=1,rot=0,aspect=.57):
 right=V([cos(rot),sin(rot),0]);deep=V([-sin(rot),cos(rot),0])
 def p(a,b,h):return V([x,y,z])+w*(right*a+deep*(aspect*b)+V([0,0,h]))
 w=r
 # Platform and stone plinth
 for a in [-.67,0,.67]:
  for t in [-.68,.68]:stick(p(a,t,-.096),p(a,t,.06),.094*w,stone,18,.077*w)
 for j in range(levels):
  w=r*(1-.52*j/levels)
  for side in range(4):
   def q(a,b,h):
    u,v=[(a,-b),(b,a),(-a,b),(-b,-a)][side]
    return p(u,v,h)
   def beam(a,b,z1,z2,d,rad,c,k=18):stick(q(a,d,z1),q(b,d,z2),rad*w,c,k)
   panel([[q(a,.64,b) for a in [-.65,.65]] for b in [-.04,.61]],wood)
   for h,s,t,col in [(0,.79,.054,black),(.044,.8,.019,gold),(.16,.78,.014,red),(.501,.69,.041,red),(.59,.78,.047,teal)]:
    beam(-s,s,h,h,s,t,col)
   count=8 if detail and side%2==0 else 4
   for k in range(count):
    a=-.65+k*1.3/count;b=-.65+(k+1)*1.3/count
    panel([[q(a+.026,.652,h),q(b-.026,.652,h)] for h in [.1,.472]],silk,19)
    beam(a,a,0,.52,.664,.022,red)
    if detail:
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
   N=14 if detail else 6
   us=np.linspace(-1,1,N+1)
   panel([[roof(a,b) for a in us] for b in np.linspace(0,1,6)],teal if j%2==0 else [.032,.076,.109],20)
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

hall(0.,0.,0.,1.,4,1,.0)
for z,w,col in [(-.093,.851,bronze),(-.162,.892,black),(-.229,.946,bronze)]:
 corners=V([[-w,-w*.684,z],[w,-w*.684,z],[w,w*.684,z],[-w,w*.684,z]])
 panel([corners[[0,1]],corners[[3,2]]],col)
 for j in range(4):
  a=corners[j];b=corners[(j+1)%4]
  panel([[a,b],[a+[0,0,.081],b+[0,0,.081]]],col)
  stick(a,b,.011,gold)
save('tower')

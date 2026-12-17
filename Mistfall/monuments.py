from atelier import *
# Meridional gate: radial trusses between two bronze castings, suspended chimes.
Z=V([0,0,1.])
def gate():
 center=V([-9.66,48.,10.64])
 def q(a,r,d=0):return center+V([cos(a)*r,d,sin(a)*r])
 for r,d,w,c in [(8.67,0,.34,black),(8.13,0,.26,bronze),(8.27,-.19,.12,gold),(8.87,-.1,.113,gold),(7.94,-.09,.118,gold),(7.63,.0,.06,gold),(8.63,-.314,.043,gold),(9.07,0,.061,bronze)]:
  chain([q(a,r,d) for a in np.linspace(0,tau,251)],w,c)
 for j in range(120):
  a=tau*j/120;d=tau/240
  chain([q(a-d,8.86,-.31),q(a,8.28,-.32),q(a+d,8.86,-.31)],.048,gold)
  stick(q(a,7.6),q(a,8.24),.084 if j%5 else .173,bronze)
  ball(q(a,8.55,-.36),[.073,.062,.109],silk,19,6)
  if j%5:continue
  for s in [-1,1]:
   chain([q(a+s*.116,8.81),q(a+s*.03,9.34),q(a,10.08 if j%15 else 10.87)],.108,gold)
   chain([q(a+s*.103,8.14),q(a+s*.019,7.77),q(a,7.16)],.077,bronze)
  ball(q(a,8.61,-.332),[.315,.238,.315],red)
  ball(q(a,8.61,-.525),[.189,.072,.189],gold)
  if sin(a)>.22:
   for u in [-.041,0,.041]:
    t=q(a+u,7.66);l=(1.67+.65*sin(12*a+1))*(1.-abs(u)*11)
    stick(t,t-Z*l,.023,gold);lamp(t-Z*l,.35)
 for side in [-1,1]:
  pos=center+V([side*7.67,0,-4.46])
  for u in [-.86,.86]:
   for v in [-.83,.83]:
    stick(pos+[u,v,-18],pos+[u,v,3.38],.61,wood,18,.31)
    for h in np.arange(-4,3,.84):stick(pos+[u,v,h],pos+[u,v,h+.17],.46,gold)
  for h in [-5,-3,-.38,.08,1.72,2.81]:
   for v in [-.83,.83]:stick(pos+[-1.68,v,h],pos+[1.68,v,h],.19,red)
  stick(pos+[-1.6,-.82,-4],pos+[1.65,-.82,.07],.136,gold)
gate()
def shrine(x,y,z,w,levels,rot):
 # Compound conoid roofs over a radial loggia with a doubled circular balustrade
 N=16
 def q(a,r,h):return V([x,y,z])+w*V([r*cos(a+rot),r*sin(a+rot),h])
 for j in range(levels):
  for nr,r,h,c in [(0,.839,-.045,stone),(1,.862,.003,gold),(2,.801,.047,red),(3,.817,.166,bronze),(4,.709,.492,red),(5,.818,.552,gold),(6,.84,.606,teal)]:
   chain([q(a,r,h) for a in np.linspace(0,tau,97)],w*(.041 if nr in [0,4,6] else .015),c)
  for i in range(N):
   a=i*tau/N;b=(i+1)*tau/N
   for d in np.linspace(a,b,5)[:-1]:stick(q(d,.812,0),q(d,.812,.168),.011*w,red)
   for r in [.647,.734]:
    stick(q(a,r,.021),q(a,r,.579),.036*w,red)
    for h in [.061,.46,.511]:stick(q(a,r,h),q(a,r,h+.027),.049*w,gold)
   stick(q(a,.71,.37),q(a,.938,.61),.022*w,teal)
   for e in [-1,1]:stick(q(a,.74,.417),q(a+.135*e,.79,.56),.017*w,red)
   for t in range(2):
    u=a+(b-a)*.5*t;v=u+(b-a)*.5;m=U(.24,1)
    panel([[q(u,.643,h),q(v,.643,h)] for h in [.049,.526]],[[[0,0,m],[1,0,m]],[[0,1,m],[1,1,m]]],43)
   panel([[q(a,r,h),q(b,r,h)] for r,h in [(.05,-.074),(.74,-.09),(.864,0),(.68,.018)]],wood)
   panel([[q(a,r,.56),q(b,r,.56)] for r in [.1,.89]],red)
   def edge(f,t):return q(a+f*tau/N,1.-t*(.596 if j<levels-1 else .977),.573+(.56 if j==levels-1 else .26)*t*t+.133*(abs(2*f-1)**2.6)*(1-t)**1.67)
   ff=np.linspace(0,1,13);tt=np.linspace(0,1,10)
   panel([[edge(f,t) for f in ff] for t in tt],[[[f*.38,t,w] for f in ff] for t in tt],42)
   chain([edge(f,0) for f in ff],.021*w,gold)
   for f in ff[:-1:2]:chain([edge(f,t) for t in tt],(.021 if f==0 else .007)*w,gold if f==0 else teal)
   tip=edge(0,0)
   stick(tip,tip+(tip-V([x,y,z]))*.119,.026*w,gold,18,.004*w)
   lamp(tip-Z*w*.158,.133*w)
  z+=w*.753;w*=.835
 for k in range(8):
  d=.4+k*.078;stick(q(0,0,d),q(0,0,d+.077),w*(.145-.014*k),gold,18,.025*w)
 stick(q(0,0,.306),q(0,0,1.36),.041*w,gold,18,.002*w)
shrine(7.08,34.25,3.08,3.73,4,.17)
shrine(10.64,16.69,.8,2.55,3,.18)
shrine(-2.27,48.,5.9,1.95,2,.0)
shrine(-17.1,48.,5.9,2.3,3,.41)
shrine(-11.13,16.75,4.88,2.05,4,.07)
shrine(2.8,59,4.,4.6,6,.31)
# A real vaulted arcade beneath the bridge
def arcade(a,b,h,w,spans):
 a=V(a);b=V(b);R=unit(np.cross(b-a,Z))
 def pt(t,u,j):return (1-t)*a+t*b+R*u*w+Z*(sin(pi*t)*h+j*w)
 for j in range(spans):
  f=np.linspace(0,1,41)
  for s in [-1,1]:
   def arch(u,d=0):return pt((j+u)/spans,s,-1.06-5.6*(1-sqrt(max(0,1-(u*2-1)**2)))+d)
   panel([[arch(u) for u in f],[pt((j+u)/spans,s,0) for u in f]],wood)
   chain([arch(u) for u in f],w*.27,red);chain([arch(u,.29) for u in f],w*.084,gold)
   for u in f[::3]:stick(arch(u),pt((j+u)/spans,s,0),.11*w,gold)
   stick(pt(j/spans,s,-31),pt(j/spans,s,-.51),.57*w,wood,18,.42*w)
   for d in [-3,-6,-9,-14]:stick(pt(j/spans,s,d),pt(j/spans,s,d+.48),.65*w,bronze)
  panel([[pt((j+u)/spans,s,-1.06-5.6*(1-sqrt(max(0,1-(u*2-1)**2)))) for u in f] for s in [-1,1]],black)
arcade((-6.9,20,2.0),(6.8,32,3.),1.42,.223,3)
arcade((-17.1,48,6),(-2.27,48,6),1.1,.302,3)
save('meridian')

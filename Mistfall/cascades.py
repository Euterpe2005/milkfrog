from atelier import *
from scipy.ndimage import gaussian_filter as smooth
# An uneven lip feeds separate streams and secondary sprays.
falls=[(6.8,32,2.99,5.72),(-6.9,20,2.03,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4)]
def field(m,n,sy,sx):
 a=smooth(rng.normal(size=(m,n)),(sy,sx))
 return a/(a.std()+.00001)
for i,(x,y,z,r) in enumerate(falls):
 for j,(dx,w) in enumerate([(-.183,.282),(-.435,.083),(.074,.112),(.219,.041),(-.527,.028),(-.349,.031),(-.013,.039),(.154,.021),(-.607,.013),(.281,.014)]):
  n,m=(174,168) if j==0 else (32,130)
  u=np.linspace(-1,1,n)[None,:]
  t=np.linspace(0,1,m)[:,None]**1.28
  cx=x+r*dx
  seed=U(.04,11.4)
  flow=field(m,n,42,3)
  tumble=field(m,n,11,1.65)
  prev=field(m,n,3,1.5)
  lip=.026*flow+.006*tumble+.007*np.cos(u*8.+seed)
  # Cross section curls from the feeder pool to free fall.
  expand=t*t*(.62+.26*flow)
  X=cx+r*w*.5*(u+u*expand)+r*(.069*t*t+.028*tumble*t+.009*flow)
  Y=y-r*(.733+.39*(1-np.exp(-t*24.))+(.47+.172*sin(seed))*t-.041*u*u+.023*flow+.006*tumble+.002*prev+.033*sin(seed)+.018*np.cos(21*u*w+seed))
  Z=z+.029*r-(z+16)*t**2+r*(lip*.35+.0022*prev)
  v=np.stack([X,Y,Z],2)
  c=np.stack([u+t*0,t+u*0,seed+.18*flow+.067*tumble],2)
  # Encode flight seconds per stream instead of applying a uniform clock.
  c[:,:,2]=np.floor(seed)+.32+.13*flow+.051*tumble
  c[:,:,1]+=2.*round(10.*np.sqrt(2.*(z+16.)/9.81))
  panel(v,c,12)
  if j<6:
   for j2 in range(34 if not j else 8):
    a=U(-1.18,1.18);th=U(.0014,.0092)
    q=np.linspace(-1,1,5)[None,:];f=t+np.zeros((1,5))
    xj=cx+r*(w*.51*a+q*th*(.47+1.65*f)+.043*f*f+U(-.17,.17)*f+U(.002,.013)*np.sin(f*19+a*5))
    yj=y-r*(.789+.385*(1-np.exp(-f*36)) +U(.34,.89)*f-.03*a*a+.008*q*q+.006*np.cos(f*36+a))
    zj=z+.026*r-(z+16)*f*f
    panel(np.stack([xj,yj,zj],2),np.stack([q+f*0,f+2.*round(10.*np.sqrt(2.*(z+16.)/9.81)),f*0+U(0,10)],2),40)
 # Splash points are advected separately in the vertex stage
 amount=13800 if i<3 else 4800
 B=np.arange(amount)
 p=np.stack([rng.normal(x-.159*r,.129*r,amount),rng.normal(y-1.168*r,.033*r,amount),np.full(amount,z+.028*r)],1)
 sizes=U(.00067,.00241,(amount,1))*r
 o=sizes[:,None]*np.array([[-.73,0,.64],[.61,0,.41],[0,.33,-1.73]])
 coords=np.stack([U(.0,1.,amount),U(-1.,1.,amount),U(-1.,1.,amount)],1)
 make(p[:,None]+o,np.tile([0,-1,0],(3*amount,1)),np.repeat(coords,3,axis=0),41,B.reshape(-1,1)*3+np.arange(3))
# Exposed basalt beds and small garden terraces where the streams diverge.
for x,y,z,r in falls:
 for k,(center,count,h) in enumerate([(-.77,19,.018),(-.392,7,-.028),(.183,5,-.054),(.561,29,.019)]):
  for j in range(count):
   w=U(.025,.115) if k in (0,3) else U(.014,.035)
   dx=center+U(-.206,.241) if k in (0,3) else center+U(-.024,.024)
   dy=-sqrt(max(.02,1.-dx*dx))*U(.91,1.103)
   dy-=.137 if k in (1,2) else .015
   level=z+r*(h+U(-.207,.015))
   x0=x+dx*r; y0=y+dy*r
   v=np.linspace(0,1,13)[:,None];a=np.linspace(0,tau,11)[None,:]
   jag=field(13,11,1.76,.57)
   rad=w*(.85+.143*jag+.45*v)*np.minimum(1,v*13.)
   xx=x0+r*(rad*np.sin(a)+.031*v)
   yy=y0+r*(rad*np.cos(a)*1.46+.369*v)
   zz=level-r*(v**1.54*U(.43,1.11)+.012*jag)
   vec=np.stack([xx,yy,zz],2);vec[:,-1]=vec[:,0]
   color=np.where((v+.048*jag<.134)[:,:,None],np.array([.079,.137,.049]),np.array([.067,.064,.065]))
   panel(vec,color*(1+.177*jag[:,:,None]),44)
   if k in (0,3) and j%3==0:
    for g in range(5):
     t=U(.13,.57)*w*r
     ball([x0+U(-w,w)*r,y0+U(-.61,.61)*w*r,level-.022*r+t*.35],[1.49*t,t*1.18,t],[.047,.1,.027] if g%2 else [.118,.071,.011],44,8)
# Cut a ledge immediately under each feeder, with a dark eroded undercut.
for x,y,z,r in falls:
 u=np.linspace(-.65,.37,96)[None,:];t=np.linspace(0.,1.,31)[:,None]
 ledge=field(31,96,3.2,2.2)
 profile=np.interp(t,[0,.24,.31,.38,.54,1],[.48,1.014,1.057,1.012,.94,.71])
 down=np.interp(t,[0,.24,.31,.38,.54,1],[0,.002,.021,.11,.42,1.69])
 X=x+r*(u+.005*ledge);Y=y-r*(profile-.111*u*u+.014*ledge)
 Z=z-r*(down+.007*ledge+.009)
 panel(np.stack([X,Y,Z],2),V([.051,.059,.061])*(.96+.27*ledge[:,:,None]),44)
 for j in range(33):
  dx=U(-.666,.37)
  a=U(.024,.068)
  ball([x+r*dx,y-r*(1.033-.108*dx*dx),z-r*U(.053,.11)],V([1.,1.27,1.33])*a*r,[.045,.061,.063],44,8)
# The exposed flanks form a shallow V immediately upstream of each lip.
# Set-dressing and flow have independent random streams.
from sylvan import frond
bed=np.random.default_rng(703559)
for ordinal,(x,y,z,r) in enumerate(falls):
 v=np.linspace(0.,1.,61)[:,None];a=np.linspace(-.684,.339,126)[None,:]
 curve=.045*np.sin(a*6.5+ordinal)+.014*np.sin(a*39.+1.056*ordinal)
 Y=y-r*(.27+.815*v+curve-.061*a*a)
 X=x+r*(a-.077*(1.-v)**2+.005*np.cos(a*36.+v*3.))
 Z=z+r*(.025+.027*(1.-v)**2+.002*np.sin(v*36.+a*28.)+.0023*np.sin(a*53.+v*32.))
 panel(np.stack([X,Y,Z],2),np.stack([a+v*0,v+0*a,curve+v*0],2),75)
 for side in [-1,1]:
  # Fractured shoreline, undercut beneath the lip. A few ledges cross the
  # feeder channel and divide the front into water with different depths.
  for j in range(54):
   if j<22:
    x0=bed.uniform(-.2,.24) if side==1 else bed.uniform(-.605,-.21)
    y0=bed.uniform(.736,1.149)
    w=bed.uniform(.014,.051)
    high=bed.uniform(.006,.068)
   else:
    x0=(-.665 if side<0 else .341)+bed.uniform(-.054,.049)
    y0=bed.uniform(.21,1.17)
    w=bed.uniform(.041,.137)
    high=bed.uniform(.021,.101)
   theta=bed.uniform(0,tau)
   u=np.linspace(0,tau,19)[None,:];b=np.linspace(0,1,18)[:,None]
   noise=bed.normal(0,.032,(18,19))
   scale=w*(.82+.17*np.sin(3*u)+.087*np.sin(9.*u+2.*b)+.19*b+noise)*np.minimum(1.,b*8.)
   xx=x+r*(x0+scale*np.cos(u)+b*.021)
   yy=y-r*(y0+scale*np.sin(u)*1.31-b*.104-.081*b*b)
   zz=z+r*(high-(.211+2.41*w)*b**1.33-1.83*b**3.12+.039*b*np.sin(u+theta)+w*noise*1.31)
   points=np.stack([xx,yy,zz],2);points[:,-1]=points[:,0]
   stoneTint=V([.043,.062,.069])*(.89+bed.random()*.78)
   pigment=np.where((b+.066*np.sin(u*2)+noise<.127)[:,:,None],stoneTint*V([.68,1.26,.74]),stoneTint)
   panel(points,pigment,44)
   if j>=22 and j%2==1:
    frond(points[1,4],r*bed.uniform(.041,.121),[.089,.171,.047],9)
 # Thinner streams clear the ledge and throw a fringe of individual ropes.
 for k in range(52):
  u0=bed.uniform(-.619,.246)
  u=np.linspace(-1,1,5)[None,:]
  t=np.linspace(.0,.956,87)[:,None]**1.27
  speed=bed.uniform(.343,.96);seed=bed.uniform(.0,tau)
  diameter=bed.uniform(.00069,.00546)*r
  xx=x+r*(u0+.008*np.sin(13.8*t+seed)+bed.uniform(-.133,.156)*t*t)
  xx=xx+diameter*u*(1.08-.76*t+.36*np.sin(22.*t+seed))
  yy=y-r*(1.029+.152*(1.-np.exp(-t*31.))+speed*t-.051*u0*u0+.004*u*u+.011*np.sin(16.*t+seed))
  zz=z+r*.031-(z+16.)*t*t+u*0
  c=np.stack([u+t*0,t+u*0+2.*round(10.*np.sqrt(2.*(z+16.)/9.81)),u*0+t*0+12.+seed],-1)
  panel(np.stack([xx,yy,zz],2),c,40)
save('cascades')

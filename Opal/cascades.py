from atelier import *
from scipy.ndimage import gaussian_filter as smooth
# An uneven lip feeds separate streams and secondary sprays.
falls=[(6.8,32,2.99,5.72),(-6.9,20,2.03,3.28),(10.6,16,.86,3.53),(-16,35,8.8,4.1),(21,41,12.1,5.1),(-24,43,15,5.4)]
def field(m,n,sy,sx):
 a=smooth(rng.normal(size=(m,n)),(sy,sx))
 return a/(a.std()+.00001)
for i,(x,y,z,r) in enumerate(falls):
 for j,(dx,w) in enumerate([(-.159,.364),(-.43,.067),(.105,.095),(.229,.023),(-.52,.03)]):
  n,m=(128,92) if j==0 else (26,82)
  u=np.linspace(-1,1,n)[None,:]
  t=np.linspace(0,1,m)[:,None]
  cx=x+r*dx
  seed=U(.04,11.4)
  flow=field(m,n,42,3)
  tumble=field(m,n,11,1.65)
  prev=field(m,n,3,1.5)
  lip=.012*flow+.004*tumble
  # Cross section curls from the feeder pool to free fall.
  expand=t*t*(.32+.27*flow)
  X=cx+r*w*.5*(u+u*expand)+r*(.069*t*t+.028*tumble*t+.009*flow)
  Y=y-r*(.626+.53*(1-np.exp(-t*39.))+.3*t-.051*u*u+.032*flow+.021*tumble+.009*prev)
  Z=z+.029*r-(z+16)*t**2+r*(lip*.367+.0071*prev)
  v=np.stack([X,Y,Z],2)
  c=np.stack([u+t*0,t+u*0,seed+.18*flow+.067*tumble],2)
  panel(v,c,12)
  if j<3:
   for j2 in range(19 if not j else 6):
    a=U(-1.18,1.18);th=U(.003,.014)
    q=np.linspace(-1,1,5)[None,:];f=t+np.zeros((1,5))
    xj=cx+r*(w*.51*a+q*th*(.47+1.65*f)+.043*f*f+U(-.17,.17)*f+U(.002,.013)*np.sin(f*19+a*5))
    yj=y-r*(.82+.37*(1-np.exp(-f*49)) +U(.19,.64)*f-.03*a*a+.008*q*q+.006*np.cos(f*36+a))
    zj=z+.026*r-(z+16)*f*f
    panel(np.stack([xj,yj,zj],2),np.stack([q+f*0,f,f*0+U(0,10)],2),40)
 # Splash points are advected separately in the vertex stage
 amount=3000 if i<3 else 1200
 B=np.arange(amount)
 p=np.stack([rng.normal(x-.159*r,.129*r,amount),rng.normal(y-1.168*r,.033*r,amount),np.full(amount,z+.028*r)],1)
 sizes=U(.001,.0042,(amount,1))*r
 o=sizes[:,None]*np.array([[-.61,0,.64],[.61,0,.41],[0,.33,-1.73]])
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
save('cascades')

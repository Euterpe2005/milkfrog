from atelier import *
# Receding karst ridges with broken terraces in the extreme wide shot.
for side in [1,-1]:
 for row in range(3):
  for j in range(22):
   y=U(61,94)+45*row
   x=side*y*(.48+j*.102)
   h=(.29+.12*sin(j*.64+row*2)+U(-.15,.12)+row*.076)*y
   r=U(.049,.144)*y
   u=np.linspace(0,1,29)[:,None];v=np.linspace(0,tau,41)[None,:]
   f=np.minimum(1,np.sqrt(u)*2.8)*(.64+u*.63+.097*np.cos(v*8+j)+.041*np.sin(v*21+u*8)+.019*rng.normal(size=(29,41)))
   drift=U(-.61,.61)*r
   rock=np.stack([x+drift*u+f*r*np.cos(v),y+f*r*np.sin(v),h-(h+25)*(u**1.33+.017*f*np.cos(v*7)+.008*f*rng.normal(size=(29,41)))],2)
   rock[:,-1]=rock[:,0]
   panel(rock,[.081,.104,.122],10)
save('horizon')
# Three depth planes of migrating cranes. Each primary follows the wing beat with a delay.
for group,(x,y,z,N,size) in enumerate([(-8,36,8.56,17,.415),(3,24,5.7,9,.315),(-3,39,13.2,22,.361)]):
 for j in range(N):
  phase=U(0,6.28);w=U(.72,1.24)*size
  side=(-1)**j
  center=V([x+.513*j+U(-.19,.19),y+side*j*.28+U(-.82,.82),z+U(-.66,.65)+sin(.58*j)])
  def wing(p,amount):
   v=V(p)
   panel(center+v*w,np.stack([amount,np.full_like(amount,phase),np.full_like(amount,float(group))],2),49)
  ball(center,[.36*w,.082*w,.089*w],[0,phase,group],49,8)
  stick(center,center+[-w*.61,.0,.07*w],.037*w,[0,phase,group],49,.018*w)
  for s0 in (-1,1):
   g=np.linspace(.0,1.,15)[:,None];d=np.linspace(-1,1,5)[None,:]
   wing(np.stack([.17*d*(1-g**4)+.29*g**3-.067*np.sin(g*pi),s0*g+0*d,.126*np.sin(g*pi)-.034*d**2],2),g+d*0)
   for m in range(6):
    q=.61+m*.054
    wing([[[.01,s0*q,.075],[.027,s0*(q+.096),.065]],[[.36-.019*m,s0*(q+.097),.01],[.392-.02*m,s0*(q+.121),.013]]],V([[q,q+.096],[q+.097,q+.121]]))
save('flock')
for i in range(1150):
 p=[U(-3.3,3.3),U(-9,5.35),U(.0,4.32)]
 if abs(p[0])<1.39 and i%7!=0:continue
 d=U(.0011,.0076)
 ball(p,[d]*3,[U(.1,6.),U(.09,1.),U(.0,1.)],50,5)
save('dust')

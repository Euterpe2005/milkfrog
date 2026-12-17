"""Migrating rorqual with continuous throat grooves, tapered fins and a raised brow."""
from atelier import *
from scipy.interpolate import PchipInterpolator

profile=V([[0,.002,.002,.061],[.007,.338,.193,.07],[.024,.721,.394,.068],[.058,1.011,.616,.094],
           [.109,1.23,.826,.116],[.166,1.367,1.093,.111],[.243,1.483,1.271,.036],
           [.317,1.472,1.36,0],[.413,1.261,1.29,-.021],[.552,.926,1.025,.006],
           [.677,.602,.725,.017],[.781,.342,.46,.013],[.891,.173,.297,-.029],
           [.942,.185,.161,-.028],[.978,.141,.104,-.024],[1,.002,.002,.006]])
spline=PchipInterpolator(profile[:,0],profile[:,1:],axis=0)
def sat(v):return np.clip(v,0.,1.)
def ease(v):
 v=sat(v);return v*v*(3-2*v)
def skin(t,theta,out=0):
 t,theta=np.broadcast_arrays(t,theta)
 r=spline(t);s=np.sin(theta);c=np.cos(theta)
 # Radial pleats turn under the jaw and dissipate along the lateral line.
 phi=np.arccos(np.clip(-s,-1.,1.))
 ribs=phi*62.0+np.sin(t*27.+phi*5.)*.16
 amp=ease((t-.019)/.089)*ease((.586-t)/.16)*ease((1.485-phi)/.49)
 out+=-.0136*(.5+.5*np.cos(ribs))**2.14*amp
 eye=np.exp(-((t-.214)*53.)**2-((s+.059)*6.4)**2)
 out-=.061*eye
 crown=np.exp(-((t-.135)/.093)**2)
 bump=crown*(.049*np.exp(-95.*c*c)+.028*np.cos(c*17.))*ease(s*3.)
 return np.stack([6.91-14*t,c*(r[...,0]+out),r[...,2]+s*(r[...,1]+out+bump)],-1)
v=np.linspace(0.,1.,257)[:,None]
a=np.linspace(-pi/2,3*pi/2,321)[None,:]
p=skin(v,a)
belly=ease((-np.sin(a)-.31-.123*np.cos(v*24.)+.068*np.sin(31.*a+v*54.))/.23)
tint=V([.014,.091,.139])+belly[:,:,None]*V([.419,.497,.451])
panel(p,tint,30)
for side in [-1.,1.]:
 def surf(t,ang,d=0):
  q=skin(np.asarray(t),np.asarray(ang),d);q[...,1]*=side;return q
 # Lip, a recessed orbital groove and a tapered eyelid.
 t=np.linspace(.0001,.203,84)
 line=-.068-.093*np.sin(t*12.5)
 chain(surf(t,line,.005),.023,[.004,.011,.019],31)
 chain(surf(t,line+.027,.011),.012,[.047,.125,.153],31)
 chain(surf(t,line-.035,.007),.010,[.038,.078,.102],31)
 center=surf(.214,-.059,.018)
 ball(center,[.175,.073,.124],[.011,.022,.033],31,30)
 ball(center+[.004,.046*side,0],[.091,.042,.087],[.18,.085,.025],31,26)
 ball(center+[.012,.079*side,.002],[.057,.018,.061],[.003,.006,.008],31,22)
 for sign in (-1,1):
  t=np.linspace(-1.,1.,44)
  chain([center+V([.171*u,.035*side,sign*(.121-.035*sign)*sqrt(max(.0,1.-u*u))+.021*u]) for u in t],.021,[.029,.064,.075],31)
 ball(center+[.038,.097*side,.038],[.015,.007,.012],[1.3,1.58,1.72],33,9)
 # Tubercles follow three discontinuous rows rather than a uniform scatter.
 for j in range(3):
  for n in range(8):
   t=.031+n*.021+U(-.007,.007)
   ang=.21+j*.56+U(-.091,.091)
   radius=U(.027,.068)*(.68+.36*sin(t*15.))
   ball(surf(t,ang,-.013),V([1.45,1.,.85])*radius,[.026,.103,.136],30,11)
   ball(surf(t,ang,radius*.49),[.017,.014,.012],[.055,.124,.137],31,6)
 # Clusters of calcified shells at the rostrum and the tips of the flukes.
 for i in range(6):
  t=U(.017,.14);ang=U(.087,1.22)
  for n in range(8):
   r=U(.009,.031)
   ball(surf(t+U(-.004,.004),ang+U(-.063,.063),.002),[r,r*.64,r*.81],[.164,.159,.119],31,6)
 for isTail in (False,True):
  s=np.linspace(0.,1.,101)[:,None];t=np.linspace(0.,tau,37)[None,:]
  g=np.sin(s*pi);u=np.cos(t);w=np.sin(t)
  if not isTail:
   # Flattened, scalloped leading edge, long flexible wingtip.
   width=(.45*(1.-s)**.48+.294*g+.057*np.cos(55.*s)*g**.45)*(1.-s**10)
   x=3.25-4.16*s+width*u
   y=side*(1.051+3.84*s-.701*s**3+.114*u*s*(1.-s))
   z=-.32-2.14*s+1.79*s**3+.164*w*(1.-s**2)+.165*u*(1.-s**2)
  else:
   width=(.371+.841*g**.84)*(1.-s**5)
   x=-6.34-.134*s-1.51*s*s+width*u+.044*np.sin(81.*s)*np.maximum(0.,-u)*g
   y=side*(.008+2.86*s+.048*u*(1.-s))
   z=-.016+.561*s*s-.094*s+.16*w*(1.-s*s)+.109*g*u
  v=np.stack([x,y,z],-1)
  col=V([.019,.083,.124])+sat(-w*3.1)[:,:,None]*V([.31,.397,.398])+g[:,:,None]*V([.01,.024,.032])
  panel(v,col,32)
  for j in range(46):
   q=v[rng.integers(9,97),rng.integers(0,36)]
   r=U(.006,.021)
   ball(q,[r,r,r],U(.34,1.12)*V([.228,.684,.671]),33,5)
 # Fine countershading with a sparse bioluminescent constellation.
 for j in range(228):
  t=U(.036,.866);ang=U(.023,1.53);r=U(.003,.021)
  ball(surf(t,ang,.002),[1.54*r,r,r*.71],U(.21,1.02)*V([.82,.442,.142] if j%4 else [.281,.92,.99]),33,5)
 for j in range(3):
  t=np.linspace(.338+j*.052,.792+j*.036,74)
  pts=surf(t,.14+.153*j+.162*np.sin(12*t+j*.46),.001)
  for n,(p,q) in enumerate(zip(pts,pts[1:])):
   w=.0069*(.093+sin(pi*(n+1)/74.)**.58)
   stick(p,q,w,[.137,.419,.56] if j%2 else [.58,.251,.071],33)
# Dorsal fin and paired blowholes.
t=np.linspace(0.,1.,32)[:,None];a=np.linspace(0,tau,28)[None,:]
panel(np.stack([-2.14-.98*t+.82*np.cos(a)*(1.-t)**2,.149*np.sin(a)*(1.-t),.59+.744*t+np.cos(a)*.038*(1.-t)],-1),[.02,.081,.133],30)
for side in [-1,1]:
 q=skin(.237,pi/2+side*.058,.0)
 ball(q,[.109,.044,.023],[.006,.021,.031],31,14)
save('whale')

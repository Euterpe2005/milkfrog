"""An atlas of backlit wing scales with branching veins and feathered antennae."""
from atelier import *
from scipy.interpolate import CubicSpline
for side,name in ((-1,'wing0'),(1,'wing1')):
 for upper,points in enumerate([[(.021,-.026),(.046,-.075),(.067,-.092),(.074,-.102),(.085,-.081),(.099,-.079),(.104,-.062),(.113,-.048),(.108,-.022),(.084,.018),(.062,.038)],
                              [(.032,.006),(.074,.000),(.102,.006),(.121,.021),(.127,.056),(.122,.081),(.105,.106),(.087,.113),(.066,.106),(.041,.082),(.019,.043)]]):
  arc=CubicSpline(np.linspace(0.,1.,len(points)),np.array(points),axis=0)
  def tissue(u,r,z=0.):
   x,h=arc(u)
   edge=1.+.024*sin(u*50.27)*sin(pi*u)**.27+.007*sin(127.*u)
   x*=edge;h*=edge
   return V([side*(.002+x*r),(.003-.008*upper)+.018*sin(r*pi)*(u+.093)+.0017*r*sin(u*50.27)+z,(.012*upper-.008)+r*h])
  u=np.linspace(.0,1.,117);r=np.linspace(.012,1.,35)
  panel([[tissue(a,b) for a in u] for b in r],[[[a,b,side] for a in u] for b in r],82+upper)
  chain([tissue(a,1.) for a in u],.00087,[.416,.155,.018],84)
  for j,a in enumerate(np.linspace(.018,.975,11)):
   def mid(t):return .5*(1.-t**.57)+a*t**.57
   chain([tissue(mid(t),t,-.00027) for t in np.linspace(.04,.999,19)],.00061,[.381,.096,.019],84)
   if 0<j<10:
    for sg in (-1,1):
     chain([tissue(mid(t)+sg*.048*(t-.61)/.39,t,-.00037) for t in np.linspace(.61,.993,10)],.00032,[.384,.182,.026],84)
    ball(tissue(a,.903,-.00042),[.0021,.00139,.0024],[1.1,.672,.14],85,8)
   if j==3 and not upper:
    chain([tissue(a,1.)+V([.018*side*sin(pi*.88*t),.01*t,-.054*t]) for t in np.linspace(0.,1.,21)],.00139,[.639,.337,.034],84)
 save(name)
# An independent thorax lets both wings turn at the same joint.
for j in range(11):
 z=.012-.00655*j
 w=.009-.00043*j
 ball([0.,0.,z],[w,w,.0076],[.221,.068,.012] if j%2 else [.507,.218,.037],84,11)
ball([0.,0.,.019],[.012,.011,.018],[.58,.296,.043],84,13)
ball([0.,-.003,.038],[.0087,.008,.0092],[.386,.141,.014],84,13)
for side in (-1,1):
 ball([.0061*side,-.007,.039],[.0038,.0032,.004],[.003,.024,.025],84,12)
 def antenna(t):return V([side*(.006+.024*t+.002*sin(6.*t)),-.004-.004*t,.041+.038*t-.014*t**3])
 chain([antenna(t) for t in np.linspace(0.,1.,27)],.000727,[.593,.312,.037],84)
 for t in np.linspace(.23,.97,19):
  stick(antenna(t),antenna(t)+V([.006*side,.0,.009])*sin(pi*t),.00033,[.612,.317,.035],84,.0001)
 ball(antenna(1.),[.0015]*3,[.958,.476,.098],85,8)
 for j in range(3):
  b=V([.006*side,0.,.027-.011*j])
  chain([b,b+[.011*side,.011,.003],b+[.021*side,.017,-.009],b+[.021*side,.012,-.017]],.00084,[.23,.11,.024],84)
save('aurelia')

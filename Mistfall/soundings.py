"""Distant shoreline and atmosphere break the far waterline in the high oblique view."""
from atelier import *
src=(D/'city.py').read_text(encoding='utf-8-sig')
exec(src[:src.index('# Terraced city')])
Z=V([0.,0.,1.])
rng=np.random.default_rng(500);U=rng.uniform
def crag(x,y,h,r,layer):
    s=np.linspace(0.,1.,47)[:,None]
    a=np.linspace(0.,tau,69)[None,:]
    drift=r*U(-.31,.31)
    groove=.086*np.sin(11*a+.8*s)+.046*np.sin(18*a+2.66*s)
    flank=(.41+.16*np.cos(4*a)+groove+.62*s+.36*s**3)*np.minimum(1,2.04*np.sqrt(s))
    flank+=rng.normal(0,.012,flank.shape)
    xyz=np.stack([x+drift*s+r*np.cos(a)*flank,y+r*np.sin(a)*flank*.78,h-(h+3)*(s**1.16+.024*np.sin(a*7.+s*18)*flank+.023*flank*rng.normal(size=flank.shape))],2)
    xyz[:,-1]=xyz[:,0]
    from sylvan import shelf,fracture
    fracture(xyz,layer)
    shelf(xyz,x,y,h,r,distant=(y>102 or abs(x)>37))
    panel(xyz,V([.045,.079,.084])*U(.57,1.44),54)
    return xyz
for layer,(y,scale,n,maximum) in enumerate([(215,21,23,45),(186,13,24,30),(160,8.4,24,19)]):
    for j,x in enumerate(np.linspace(-151,109,n)):
        x+=U(-6.,6.)
        shoulder=.24+.78*min(1.,abs(x+36)/(43.+layer*14))
        crag(x,y+U(-8,7),maximum*U(.47,1.22)*shoulder,U(.73,1.55)*scale,layer)
for j in range(19):
    a=.13+j*pi/20
    x=-16+cos(a)*U(25.,41.)
    y=133+sin(a)*U(5.,19.)
    r=U(2.83,6.1);z=U(4.6,9.4)
    crag(x,y,z,r,3)
    hall(x,y,z-.24,r*.58,int(U(2.,5.9)),0,U(-.77,.77))
    if j%3==0:
        hall(x+r*.48,y-r*.23,z-1.,r*.29,2,0,U(-.38,.18))
# Thread the upper river with a long stone viaduct behind the palace.
for j in range(12):
    a=V([-52+6*j,136.+2.6*sin(j*.56),6.2])
    b=V([-46+6*j,136.+2.6*sin((j+1)*.56),6.2])
    bridge(a,b,.23,.25,8)
    for side in [-.25,.25]:
        def arch(t):
            return a*(1-t)+b*t+V([0,side,-.37-3.46*(1-sqrt(max(0.,1.-(t*2-1)**2)))])
        vals=np.linspace(0,1,16)
        chain([arch(t) for t in vals],.166,stone)
        panel([[arch(t) for t in vals],[a*(1-t)+b*t+[0,side,.0] for t in vals]],stone,44)
    for s in [-1,1]:
        stick(a+[0,s*.21,.02],a+[0,s*.21,-4.],.38,stone,44,.67)
for side in [-1,1]:
    for j in range(12):
        crag(-16+side*U(58,76),74+j*6.3,U(18,51),U(7.4,13.),1)
save('soundings')

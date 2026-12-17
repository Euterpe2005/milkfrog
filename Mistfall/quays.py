"""Waterfront detail in the same world coordinates as the existing wards."""
from atelier import *
Z=V([0.,0.,1.])
base=np.load(C/'harbour.npz')['v']
# Existing terrace rings supply the actual centres and heights, including the outer districts.
rings=base[base[:,9]==44,:3].reshape(-1,6,45,3)[:,4,:44]
sites=rings.mean(1)
def tree(p,h,autumn):
    direction=V([U(-.28,.28),U(-.17,.17),1])
    trunk=p+direction*h*.68
    stick(p,trunk,h*.053,wood,18,h*.021)
    tint=V([.32,.044,.009] if autumn else [.021,.139,.085])
    for i in range(7):
        a=i*2.4
        branch=trunk+h*V([cos(a)*.33,sin(a)*.33,.056*i-.12])*(1-i*.095)
        stick(trunk-.24*h*Z,branch,h*.018,wood,18,h*.006)
        ball(branch,V([.34,.32,.21])*h*U(.65,1.11),tint*U(.46,1.56),47,6)
def walk(a,b,w,h):
    r=unit(np.cross(b-a,Z))
    def pt(t,s,d):return a+(b-a)*t+r*w*s+Z*(h*sin(pi*t)+d)
    u=np.linspace(0,1,19)
    panel([[pt(t,s,0) for s in [-1,1]] for t in u],wood)
    for s in [-1,1]:
        panel([[pt(t,s,l) for l in [0,-.25-.7*abs(cos(2*pi*t))**4]] for t in u],red)
        for l,col in [(-.14,bronze),(.29,gold)]:
            chain([pt(t,s,l) for t in u],.045,col)
        for j,t in enumerate(u):
            stick(pt(t,s,-.19),pt(t,s,.39),.047,wood)
            if j%3==0:lamp(pt(t,s,.56),.268)
            if j%9==0:
                top=pt(t,s,-.17)
                stick(top,top*[1,1,0]+Z*2.5,.19,stone,18,.29)
for x,y,z in sites[4:]:
    if abs(x+13)<13:continue
    r=4.68 if abs(x+16)<26 else 5.6
    p=V([x,y,z])
    for j in range(17):
        a=2.4*j
        v=V([cos(a),sin(a)*1.11,0])
        tree(p+v*r*U(.79,.947)-Z*.09,U(.73,2.45),j%5<2)
    for b in [-.24,-.71]:
        chain([p+r*V([cos(a),sin(a)*1.16,0])+Z*b for a in np.linspace(0,tau,45)],.095,bronze)
# Arcades linking the crown to the residential wards, and the outer cliff villages.
for side in [-1,1]:
    outer=sites[((sites[:,0]+16)*side>26)]
    middle=sites[((sites[:,0]+16)*side>13)&((sites[:,0]+16)*side<26)]
    for a in outer:
        b=middle[np.argmin(np.linalg.norm((middle-a)[:,:2],axis=1))]
        if np.linalg.norm(b-a)<10 or a[1]>133:continue
        v=unit((b-a)*[1,1,0])
        walk(a+v*5,b-v*4,.387,1.22)
    for y in [101,114]:
        a=middle[np.argmin(abs(middle[:,1]-y))]
        v=unit((a-[-16,111,0])*[1,1,0])
        if np.linalg.norm(a[:2]-[-16,111])>20:
            walk(V([-16,111,4.61])+v*15.7,a-v*4.25,.421,.87)
    # Curved landing stage on each side of the inner moat.
    def point(a,r,z):return V([-16+side*cos(a)*r,111+sin(a)*r,z])
    angles=np.linspace(-1.22,1.43,77)
    panel([[point(a,r,3.26) for r in [16.08,17.24]] for a in angles],wood)
    for j,a in enumerate(angles):
        for r in [16.15,17.21]:
            stick(point(a,r,2.7),point(a,r,3.56),.076,red)
            if j%4==0:lamp(point(a,r,3.79),.342)
    for r in [16.15,17.21]:
        chain([point(a,r,3.52) for a in angles],.041,gold)
    for a in [-1.07,-.72,-.28,.26,.61,1.04]:
        walk(point(a,15.9,4.61),point(a,16.61,3.25),.361,.04)
    # Outlying moored boats and lanterns on the far side of the lotus.
    for j in range(19):
        a=U(.39,1.43)
        r=U(18.8,27.)
        p=point(a,r,2.99);f=V([-side*sin(a),cos(a),0]);s=np.cross(f,Z)
        scale=U(.36,1.32)
        def q(t,u,h):return p+scale*(f*t+u*s*(1-t**4)+Z*(h+.26*t**4))
        for sign in [-1,1]:
            panel([[q(t,u*sign,h) for t in np.linspace(-1,1,13)] for u,h in [(0,-.121),(.31,.23),(0,.21)]],wood)
        stick(p,p+Z*1.48*scale,.024,bronze)
        lamp(p+Z*1.41*scale,.24*scale)
        panel([[q(t,.16*sin(t*4),h) for t in np.linspace(-.13,.67,8)] for h in [.38,1.18]],red if j%2 else [.66,.37,.093])
save('quays')
xx=np.linspace(-142,111,140);yy=np.linspace(55.,248.,118)
panel([[[x,y,2.95] for x in xx] for y in yy],teal,52)
save('canal')

"""Spring pruning, cherry inflorescences and the hero lotus."""
from atelier import *
rng0=np.random.default_rng(2091)
Z=V([0.,0.,1.])
def cherry(q,radius,colour):
 f=rng0
 near=(q[0]<-.5 and -13.<q[0] and 26.<q[1]<47.) or (q[0]>0 and q[1]<24)
 m=19 if near else 10
 unitpos=unit(f.normal(size=(m,3)))
 b=q+unitpos*radius*f.uniform(.074,1.,(m,1))
 center=unit(unitpos+f.normal(size=(m,3))*.681+Z*.105)
 side=unit(np.cross(center,Z))
 ud=np.cross(side,center)
 scale=np.clip(radius*f.uniform(.103,.297,(m,1)),.024,.139 if near else .161)
 # A dark stem to every spray, not a free-floating cluster of stars.
 for j in range(m):
  stick(q,b[j],min(radius*.004,.0026),[.098,.021,.013],44,min(.0012,radius*.0031))
 ang=f.uniform(0,6.28,(m,1))+tau*np.arange(5)[None,:]/5.+f.uniform(-.088,.088,(m,5))
 d=np.cos(ang)[:,:,None]*side[:,None,:]+np.sin(ang)[:,:,None]*ud[:,None,:]
 r=np.cross(center[:,None,:],d)
 length=scale[:,None,:]*f.uniform(.819,1.23,(m,5,1))
 if near:
  ring=V([[.048,.0],[.49,-.318],[.823,-.421],[.979,-.308],[1.021,-.115],[.92,.002],[1.014,.143],[.93,.313],[.71,.419],[.44,.328],[.56,.01]])
 else:
  ring=V([[.046,0.],[.61,-.419],[.971,-.297],[1.,.109],[.72,.42],[.516,.053]])
 n=len(ring)
 t=ring[:,0][None,None,:,None];w=ring[:,1][None,None,:,None]
 h=(.29*t**1.84+.451*w*w+.167*t+f.normal(.0,.089,(m,5,1,1))*t)
 v=b[:,None,None,:]+length[:,:,None,:]*(d[:,:,None,:]*t+r[:,:,None,:]*w+center[:,None,None,:]*h)
 normals=unit(center[:,None,None,:]-(.169+.45*t)*d[:,:,None,:]-.857*w*r[:,:,None,:])
 tint=V(colour)[None,None,None,:]*f.uniform(.53,1.42,(m,1,1,1))
 edge=V([1.11,.82,.967])[None,None,None,:]
 tint=tint*(.33+.71*t**.54)*edge
 tint=tint+V([.16,.18,.193])[None,None,None,:]*t*t
 tint=np.broadcast_to(tint,v.shape)
 j=np.arange(n-1);ix=np.stack([np.full(n-1,n-1),j,(j+1)%(n-1)],1)
 make(v,normals,tint,67,(ix+np.arange(m*5)[:,None,None]*n).reshape(-1,3))
 # Gold anthers on the branches that pass closest to camera.
 if near:
  tips=b[:,None,:]+scale[:,None,:]*(d*.153+.21*center[:,None,:])
  p=np.stack([b[:,None,:]+d*scale[:,None,:]*.023,tips-r*scale[:,None,:]*.037,tips+r*scale[:,None,:]*.037],2)
  make(p,np.broadcast_to(center[:,None,None,:],p.shape),[1.,.48,.086],67,np.arange(m*15).reshape(-1,3))
 if f.random()<.38:
  for j in range(3):
   axis=unit(f.normal(size=3)+Z*.13)
   s=unit(np.cross(axis,Z))
   u=np.linspace(.001,.999,7)[:,None,None];w=V([-1.,0.,1.])[None,:,None]
   leaf=q+radius*(u*axis*.94+s*w*np.sin(u*pi)*.208+Z*(.176*np.sin(u*pi)+.039*w*w))
   panel(leaf,[.046,.141,.036],68)
def flower(stem,r):
 hero=r>.82
 # The first ring curls slightly under, the inner petals stand up. Adjacent
 # petals share a shallow spiral with increasing height for a clean overlap.
 quality=(39,31) if hero else (11,9)
 t=np.linspace(.001,.999,quality[0])[:,None];w=np.linspace(-1,1,quality[1])[None,:]
 offset=rng0.random()*tau
 ball(stem+Z*r*.039,V([.116,.116,.071])*r,[.102,.204,.057],66,16 if hero else 9)
 # A single cup joins the receptacle, filaments and petal roots.
 us=np.linspace(0.,tau,41)
 cup=[(.028,-.01),(.092,.026),(.152,.063),(.179,.118),(.151,.164),(.09,.201)]
 coords=V([[stem+r*V([w*cos(a),w*sin(a),z+.008*sin(a*11)]) for a in us] for w,z in cup])
 panel(coords,[[[(z+.012)*1.94,.11,.0] for a in us] for w,z in cup],79)

 for j,(count,base,length,elevation) in enumerate([(8,.117,.482,.156),(7,.092,.398,.234),(6,.073,.313,.301),(5,.053,.221,.352)]):
  b=j/3.
  for k in range(count):
   a=(k+.44*j)*tau/count+offset+rng0.uniform(-.059,.059)
   s=np.sin(t*pi)
   width=s**.67
   radius=base*np.minimum(1.,t*6.)+(length+rng0.uniform(-.036,.044))*(t**1.107+.033*s)
   # Construct a cupped ribbon in polar coordinates. All terms that depend on
   # transverse position vanish at the tip, including the wind curl.
   angle=a+(w*width*1.126+.093*t+.053*s*cos(a))*pi/count*1.44
   height=elevation*t+.043*s+.019*j+.029*(1.-t)
   if j==0:height-=.043*t**4
   height=height+.034*width*w*w+.03*width*w+.014*s*np.sin(2.*w+4.*a)
   height+=rng0.uniform(-.018,.018)*t+.005*s**2*np.sin(w*15.+t*2.+a)+.0025*width*np.cos(7.*w+1.41*a)
   radius=radius+.026*width*(1.-w*w)+.016*s*np.sin(2.*w+3.*a)
   v=stem+r*np.stack([radius*np.cos(angle),radius*np.sin(angle),height],-1)
   hue=np.full_like(angle,b+rng0.uniform(-.061,.061))
   panel(v,np.stack([t+w*0,w+t*0,hue],2),79)
 # Herbaceous centre with a stippled seed capsule and separate filaments.
 if r>.53:
  for i in range(76 if hero else 31):
   a=2.4*i
   f=V([cos(a),sin(a),0])
   tip=stem+r*(f*rng0.uniform(.072,.134)+Z*rng0.uniform(.261,.346))
   stick(stem+Z*r*.137+r*f*.052,tip,r*.0021,[.917,.543,.053],69)
   ball(tip,r*V([.008,.008,.021]),[1.,.58,.04],69,6)
  for j in range(11):
   ang=j*2.4
   ball(stem+r*V([cos(ang)*.019*sqrt(j),sin(ang)*.019*sqrt(j),.306-j*.0017]),r*V([.011,.011,.008]),[.258,.157,.019],69,7)
 ball(stem+Z*r*.229,V([.101,.101,.078])*r,[.837,.493,.051],69,16 if hero else 8)

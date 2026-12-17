"""Strata and tree line planting for the distant limestone ranges.
Each root is a barycentric combination of an existing terrain face. Canopies
and trunks share a growth axis, including just under the summit overhangs.
"""
from atelier import *
import atelier
import sys
from scipy.spatial import cKDTree
Z=V([0.,0.,1.])

def smooth_rock(v):
 # Integrate the stratum normals across neighbouring facets. Positions,
 # silhouette and every triangle to which a tree is attached are unchanged.
 from scipy.ndimage import gaussian_filter
 mask=v[:,9]==54
 if not mask.any():return v
 rock=v[mask,:3].reshape(-1,47,69,3)
 surf=rock[:,:,:-1]
 smooth=gaussian_filter(surf,sigma=(0,1.24,1.35,0),mode=('nearest','nearest','wrap','nearest'))
 along=np.gradient(smooth,axis=1)
 across=np.roll(smooth,-1,axis=2)-np.roll(smooth,1,axis=2)
 normal=unit(np.cross(along,across))
 normal[:,0,:]=unit(normal[:,1,:]+1.37*Z)
 original=-v[mask,3:6].reshape(-1,47,69,3)[:,:,:-1]
 normal=unit(normal+.172*original)
 v[mask,3:6]=np.concatenate([normal,normal[:,:,:1]],axis=2).reshape(-1,3)
 return v

def landscape(key):
 reset()
 rng=np.random.default_rng(38127+len(key));u=rng.uniform
 with np.load(C/(key+'.npz')) as data:
  v=data['v'];faces=data['idx']
 is_cliff=(v[faces[:,0],9]==54)
 indices=np.flatnonzero(is_cliff)
 assert len(indices)>0
 P=v[faces[indices],:3].astype(float)
 centre=P.mean(1)
 area=np.cross(P[:,2]-P[:,0],P[:,1]-P[:,0])
 magnitude=np.linalg.norm(area,axis=1)
 N=unit(area)
 x,y,z=centre.T
 height=10.7 if key=='cloudsea' else 5.4 if key=='pilgrimage' else 3.38
 # Limestone fissures collect soil where there is an upward-facing bench.
 shelf=np.clip((N[:,2]-.438)/.534,0.,1.)
 R=np.flatnonzero(v[:,9]==54)
 r=np.searchsorted(R,faces[indices,0])
 terraced=(r%3243)//69
 shelf*=np.exp(-.185*terraced)+.008
 climate=np.clip(.58+.36*np.sin(.72*x+.54*y+.08*z)+.25*np.cos(.33*y-.18*z)+.23*np.cos(.84*x+.094*y),.053,1.1)
 weight=climate*shelf*magnitude**.628
 weight[(z<height)|(y>144)|(abs(x)>64)]=0.
 weight*=np.clip((148-y)/39.,.146,1.15)*np.clip((65-abs(x))/29.,.194,1.15)
 if key=='soundings':
  weight=climate*shelf*magnitude**.67*np.clip((201-y)/44.,0.,1.)*np.clip((92-abs(x))/34.,0.,1.)*(z>height)
 if key=='lake':
  weight*=(1.+2.1*((y>=94)&(y<=120)&(abs(x)<27)))
 if key in ('cloudsea','pilgrimage','gardenlake','lake'):
  occupied=v[np.isin(v[:,9],[8,18,19,42,43,45,76]),:3]
  ids=np.flatnonzero((weight>0.)&(y<105.))
  if len(occupied):
   d=cKDTree(occupied[::3]).query(centre[ids]+[0.,0.,.535],distance_upper_bound=1.21)[0]
   weight[ids[d<1.21]]=0.
 if key=='pilgrimage':
  for cx,cy,width in [(-12,38,5.25),(14,45,6.8),(-16,61,7.22),(16,66,6.33),(-6.95,78,10.07),(10.06,78,9.97)]:
   weight[(abs(x-cx)<width*.67)&(abs(y-cy)<7.)]=0.
 count={'lake':1863,'market':797,'gardenlake':981,'pilgrimage':1967,'soundings':1152,'cloudsea':1993}[key]
 select=rng.choice(len(P),size=count,replace=False,p=weight/weight.sum())
 bary=rng.dirichlet([1.66,1.66,1.66],count)
 anchors=np.einsum('ki,kij->kj',bary,P[select])
 assert np.all(bary>0) and abs(bary.sum(1)-1).max()<1.e-11
 assert np.max(abs(np.einsum('ij,ij->i',anchors-P[select,0],N[select])))<.0001
 conductor=u(0.,1.,(count,1))
 pine=conductor>.776
 h=np.where(pine,u(.65,1.673,(count,1)),u(.226,.774,(count,1)))
 h*=np.clip((anchors[:,2:3]-height)*.37+.74,.74,1.14)
 # Drift away from the rock while the buried foot stays under the surface.
 turn=u(-pi,pi,(count,1))
 tilt=np.c_[np.cos(turn),np.sin(turn),np.zeros(count)]
 trend=unit(Z+.23*N[select]+u(.06,.265,(count,1))*tilt)
 start=anchors-.126*trend*h
 end=anchors+.912*trend*h
 brown=[.082,.048,.024]
 for a,b,w in zip(start,end,h.ravel()):stick(a,b,.036*w,brown,102,.009*w)
 # Forest colours grade from jade to olive, with a few burnt-orange sumacs.
 drift=.5+.26*np.sin(.421*anchors[:,0]-.318*anchors[:,1])+.27*np.cos(.981*anchors[:,2])
 f=np.clip(drift[:,None]+u(-.236,.24,(count,1)),0.,1.)
 tint=np.array([.018,.066,.064])*(1.-f)+np.array([.106,.177,.029])*f
 tint*=u(.57,1.38,(count,1))
 rust=(rng.random(count)<(.038 if key!='gardenlake' else .064))&~pine.ravel()
 tint[rust]=np.array([.317,.063,.012])*u(.4,1.,(rust.sum(),1))
 # Assemble windswept understory from rooted branches. The forked sprays
 # expose gaps and their underside has a distinct, cooler reflectance.
 repeats=np.where(pine[:,0],9,4)
 tree=np.repeat(np.arange(count),repeats)
 rank=np.arange(len(tree))-np.repeat(np.cumsum(repeats)-repeats,repeats)
 level=(rank[:,None]+.1)/(repeats[tree,None]-.72)
 phi=2.39996*rank[:,None]+turn[tree]+u(-.59,.58,level.shape)
 axis=np.c_[np.cos(phi),np.sin(phi),np.zeros(len(tree))]
 shape=pine[tree]
 width=h[tree]*np.where(shape,.312-.213*level,.314-.136*level)*u(.68,1.34,level.shape)
 base=anchors[tree]+trend[tree]*h[tree]*(.219+.618*level)
 tip=base+width*(axis+.28*tilt[tree]+Z*u(.148,.781,level.shape))
 for a,b,w in zip(base,tip,h[tree,0]):
  stick(a,b,.0147*w,brown,102,.004*w)
 flares=5
 b=np.repeat(np.arange(len(tree)),flares)
 side=np.arange(len(b))[:,None]%flares
 theta=phi[b]+(side-2.)*.91+u(-.397,.397,side.shape)
 grow=tip[b]-base[b]
 origin=base[b]+grow*u(.47,1.,side.shape)
 d=unit(np.c_[np.cos(theta),np.sin(theta),u(-.38,.68,side.shape)])
 cross=unit(np.cross(Z,d))
 length=u(.66,1.22,side.shape)*width[b]
 base0=origin-.178*length*d
 end0=origin+length*(d+Z*.194)
 middle=.49*base0+.51*end0
 tilt0=length*u(.021,.29,side.shape)
 fan=length*(.274+.231*u(.0,1.,side.shape))*cross
 xyz=np.stack([base0,middle+fan-.36*tilt0*Z,middle+.61*tilt0*Z,end0+.28*fan,end0-.34*fan,middle-fan-.09*tilt0*Z],1)
 normals=unit(d[:,None,:]*.56+Z+cross[:,None,:]*V([-.04,.82,.0,.46,-.12,-.74])[None,:,None])
 colour=tint[tree[b]]*u(.58,1.34,side.shape)*(.62+.49*level[b])
 colour=colour[:,None,:]*V([.319,.73,.86,1.18,.96,.69])[None,:,None]
 F=V([[0,2,1],[2,3,1],[2,4,3],[5,4,2],[0,5,2]])+np.arange(len(b))[:,None,None]*6
 make(xyz,normals,colour,101,F.reshape(-1,3))
 key0='green-'+key
 save(key0)
 with np.load(C/(key0+'.npz')) as data:pts=data['v'];idx=data['idx']
 assert np.isfinite(pts).all()
 np.savez_compressed(C/(key0+'.npz'),v=pts,idx=idx,faces=indices[select].astype('i4'),bary=bary.astype('f4'))
 print(key,len(anchors),'rooted plants',int(pine.sum()),'conifers',flush=True)
if __name__=='__main__':
 for name in (sys.argv[1:] or ['lake','market','gardenlake','pilgrimage','cloudsea','soundings']):landscape(name)

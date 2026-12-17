"""Rebuild view-independent indirect light from the set's actual triangles."""
from pathlib import Path
import numpy as np, sys, math, time, gc
D=Path(__file__).resolve().parent
C=D/'cache';U=D.parent/'UHD'
sys.path.insert(0,str(U/'tools'))
import moderngl as gl
groups={
 'cave':('cave','gate','carving','bower'),
 'door':('door','inlay','ring'),
 'garden':('gardenlake',),
 'lake':('lake',),
 'market':('market',),
 'clouds':('cloudsea',),
 'cliff':('pilgrimage','silverspray'),
 'pass':('palace','meridian','ridge','wild','cascades','acer'),
 'lotus':('quays','harbour','soundings'),
}
def source(key):
 folder=U/'cache' if key in ('door','cave','gate') else D.parent/'Horizon/cache' if key in ('carving','inlay') else C
 with np.load(folder/(key+'.npz')) as f:v=f['v'];idx=f['idx']
 if key=='gardenlake':
  from garden import refine
  from koi import remove_plain_lights
  refine(v)
  idx=remove_plain_lights(v,idx)
 if key=='door':
  idx=idx[~np.any((idx>=12904)&(idx<13672),axis=1)];v[11814:12904,2]+=.213
 if key=='inlay':v[8776:9856,2]+=.213
 if key=='cave':idx=idx[~np.isin(v[idx[:,0],9],[11,15,17])]
 if key=='wild':
  kind=v[idx[:,0],9];idx=idx[(kind!=12)&((kind!=11)|(v[idx[:,0],1]>=7.))]
 kind=v[idx[:,0],9]
 skip=np.isin(kind,[12,40,41,49,50,61,64,71,72,75,92])
 idx=idx[~skip]
 return v,np.asarray(idx,dtype='i4')
def load(key):
 v,idx=source(key)
 kind=v[idx[:,0],9]
 power=(np.isin(kind,[9,19,76,85]).astype('f4')*.86+(kind==43)*np.clip(v[idx[:,0],8],.021,.81)+(kind==93)*.13)
 tri=np.zeros((len(idx),3,4),'f4')
 for i in range(3):tri[:,i,:3]=v[idx[:,i],:3]
 tri[:,1:,:3]-=tri[:,:1,:3]
 tri[:,0,3]=power
 used=np.unique(idx.ravel())
 # Sample position and surface normal use two aligned vec4s.
 pts=np.zeros((len(used),2,4),'f4')
 pts[:,0,:3]=v[used,:3];pts[:,1,:3]=v[used,3:6]
 return tri,pts,used,len(v),idx

# Grid bounds are in each set's local system, not relative to a moving camera.
volumes={
 'door':((-2.02,-1.43,-.32),(400,208,464),.0105),
 'cave':((-4.2,-10.7,-.51),(304,596,196),.028),
 'pass':((-30.,-9.,-5.),(422,560,219),.131),
 'lotus':((-48.,49.,-.8),(420,526,206),.178),
 'garden':((-28.,1.,-.48),(372,557,218),.133),
 'market':((-38.,1.,-.61),(414,584,198),.164),
 'lake':((-45.,-8.,-.83),(430,565,196),.201),
 'cliff':((-36.,-1.,1.1),(397,549,243),.174),
 'clouds':((-46.,12.,1.),(461,506,226),.203),
}
def voxelise(dst,dim,cell,origin,triangles):
 stride=np.array([1,dim[0],dim[0]*dim[1]],'i4')
 roots=triangles[:,0,:3]
 for first in range(0,len(roots),70000):
  tri=triangles[first:first+70000]
  base=(tri[:,0,:3]-origin)/cell
  a,b=tri[:,1,:3]/cell,tri[:,2,:3]/cell
  area=np.linalg.norm(np.cross(a,b),axis=1)*.5
  n=np.maximum(np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1))
  scale=np.maximum(1.,np.maximum(np.sqrt(area*1.2),n*.35))
  lod=np.clip(np.ceil(np.log2(scale)),0,5).astype('i4')
  inside=((base>=-n[:,None])&(base<dim+n[:,None])).all(1)&(area>.00001)
  for power in range(6):
   ix=np.nonzero(inside&(lod==power))[0]
   if not len(ix):continue
   knots=2**power
   v,w=np.tril_indices(knots)
   u=((v-w+.33)/knots).astype('f4')
   z=((w+.33)/knots).astype('f4')
   chunk=max(1,250000//len(u))
   for start in range(0,len(ix),chunk):
    rows=ix[start:start+chunk]
    p=base[rows,None]+a[rows,None]*u[None,:,None]+b[rows,None]*z[None,:,None]
    xy=np.floor(p).astype('i4')
    keep=np.flatnonzero(np.all((xy>=0)&(xy<dim),axis=2))
    ids=xy.reshape(-1,3)[keep]@stride
    src=rows[keep//len(u)]
    weight=np.minimum(1.21,area[src]/len(u))
    np.add.at(dst[:,0],ids,weight)
    emit=tri[src,0,3]
    if emit.max(initial=0.)>0.:np.add.at(dst[:,1],ids,emit*weight)
def bake(ctx,prog,group,rays,probe=False):
 start=time.perf_counter()
 tick=lambda:round(time.perf_counter()-start,2)
 print('Field',group,'directions',rays,flush=True)
 base,size,cell=volumes[group]
 origin=np.array(base,'f4')
 dim=np.array(size,'i4')
 vox=np.zeros((int(np.prod(dim)),2),'f4')
 assembly=groups[group]
 for key in assembly:
  tri,pts,used,nv,idx=load(key)
  del pts,used,idx
  voxelise(vox,dim,cell,origin,tri)
  print('Voxels',key,len(tri),tick(),flush=True)
  del tri
  gc.collect()
 np.multiply(vox,213.,out=vox);np.clip(vox,0.,255.,out=vox)
 texture=ctx.texture3d(size,2,data=vox.astype('u1'))
 del vox
 texture.build_mipmaps(max_level=6)
 texture.repeat_x=texture.repeat_y=texture.repeat_z=False
 texture.use(0);prog['field']=0
 prog['origin']=base
 prog['density']=tuple(1./(dim*cell))
 prog['cell']=cell
 prog['sampleCount']=rays
 for key in assembly:
  tri,pts,ids,nv,idx=load(key)
  del tri
  if probe:pts=pts[::max(1,len(pts)//32768)].copy()
  vbo=ctx.buffer(pts);vbo.bind_to_storage_buffer(2)
  out=ctx.buffer(reserve=4*len(pts));out.bind_to_storage_buffer(3)
  prog['count']=len(pts)
  t0=tick()
  for j in range(0,len(pts),16384):
   prog['offset']=j
   prog.run(group_x=256)
   if not j or j%(16384*8)==0:
    ctx.finish()
    if j%524288==0:print('Rays',key,j,len(pts),tick(),flush=True)
  ctx.finish()
  rgb=np.frombuffer(out.read(),'u1').reshape(-1,4).copy()
  vbo.release();out.release()
  print(key,len(pts),tick(),'seconds per million vertices',round((tick()-t0)*1.e6/len(pts),2),'mean occlusion, overhead, bounce, inner',np.round(rgb.mean(0),2),'peak',rgb.max(0),flush=True)
  if probe:continue
  result=np.zeros((nv,4),'u1');result[ids]=rgb
  # Diffuse skylight and the broad lamp contribution across the mesh's
  # one-ring neighbourhood. Preserve the fine-grained edge occlusion.
  idx=idx.astype('i4',copy=False)
  for channel,factor in [(0,.26),(1,.45),(2,.68)]:
   q=result[:,channel].astype('f4')
   total=np.zeros(nv,'f4');weight=np.zeros(nv,'f4')
   for a in range(0,len(idx),350000):
    u=idx[a:a+350000]
    face=q[u].mean(1)
    np.add.at(total,u,face[:,None]);np.add.at(weight,u,1.)
   result[:,channel]=np.rint(q*(1.-factor)+total/np.maximum(weight,1.)*factor).astype('u1')
  np.savez_compressed(C/('light-'+key+'.npz'),light=result)
  print('Saved light',key,tick(),flush=True)
 texture.release()
 print('Finished',group,tick(),flush=True)
if __name__=='__main__':
 ctx=gl.create_standalone_context(require=430)
 prog=ctx.compute_shader((D/'cones.comp').read_text())
 for group in sys.argv[2:]:
  if group not in groups:continue
  bake(ctx,prog,group,int(sys.argv[1]),'probe' in sys.argv)
  gc.collect()

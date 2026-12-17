"""Blender counterparts for motion generated in the GPU vertex programs."""
import math
import numpy as np
import bpy as b
from mathutils import Matrix
from ocean import valley,migration,posed
def motion_keys(o,sampler,lo,hi,step=3):
 o.rotation_mode='QUATERNION'
 prior=None
 for f in sorted(set(range(lo,hi+1,step))|{hi}):
  M=Matrix(sampler(f).tolist())
  pos,q,scale=M.decompose()
  if prior and prior.dot(q)<0:q.negate()
  prior=q
  o.location=pos;o.rotation_quaternion=q;o.scale=scale
  for name in ('location','rotation_quaternion','scale'):o.keyframe_insert(data_path=name,frame=f)
def expression(k):
 clock='((frame-1)/48 if frame<2401 else (frame-7441)/48)' if k==0 else '((frame-7441)/48)'
 return f'10+10*(({clock}*{3.57+.177*k}+{2.13*k}+.34*sin({clock}*.69+{1.9*k}))%16)'
def key_flukes(o,xyz):
 m=o.data
 o.shape_key_add(name='Basis')
 m.shape_keys.use_relative=False
 for j in range(17):
  k=o.shape_key_add(name='Fluke %02d'%j,from_mix=False)
  v=posed(xyz,(j%16)*math.pi/8.)
  k.data.foreach_set('co',v.astype('f4',copy=False).ravel())
  k.interpolation='KEY_CARDINAL'
 m.shape_keys.driver_add('eval_time').driver.expression=expression(0)
def populate(land,lead,span):
 motion_keys(lead,lambda f:migration((f-1)/48.,0),7441,8444)
 for k in (1,2):
  pod=lead.copy()
  pod.data=lead.data.copy()
  assert pod.data.shape_keys!=lead.data.shape_keys
  pod.data.shape_keys.driver_remove('eval_time')
  pod.data.shape_keys.driver_add('eval_time').driver.expression=expression(k)
  pod.name='Migration • companion '+str(k)
  land.objects.link(pod);pod.animation_data_clear();span(pod,7441,8444)
  motion_keys(pod,lambda f:migration((f-1)/48.,k),7441,8444)
 for name,lo,hi,offset in [('At daybreak',601,1299,0),('Homeward',8445,9072,6044)]:
  pod=lead.copy();pod.name='Migration • '+name
  land.objects.link(pod)
  pod.animation_data_clear();span(pod,lo,hi)
  motion_keys(pod,lambda f:valley(f-offset),lo,hi)
def dragonfly(v,idx,land,span,make_shader):
 # Split the wings at the thorax. The small meshes follow the same analytic
 # hover in the editable file and in the high-speed shutter samples.
 mask=(v[:,9]==71)|(v[:,9]==72)
 for code,label in ((71,'Thorax'),(72,'Wings')):
  ids=idx[v[idx[:,0],9]==code]
  use,faces=np.unique(ids.ravel(),return_inverse=True)
  sub=v[use];xyz=sub[:,:3].copy()
  mesh=b.data.meshes.new('Damselfly • '+label)
  mesh.from_pydata(xyz.tolist(),[],faces.reshape(-1,3).tolist());mesh.update()
  ob=b.data.objects.new(mesh.name,mesh);land.objects.link(ob);span(ob,4897,6096)
  att=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
  att.data.foreach_set('color',np.c_[sub[:,6:9],np.ones(len(use),'f4')].ravel())
  mat=make_shader('Opaline membrane' if code==72 else 'Kingfisher blue',.13,.31,.19,'velvet')
  mesh.materials.append(mat)
  if code==72:
   bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   bs.inputs['Transmission Weight'].default_value=.54
   bs.inputs['IOR'].default_value=1.38
   ob.shape_key_add(name='Rest')
   for sign in (-1,1):
    key=ob.shape_key_add(name='Upstroke' if sign>0 else 'Downstroke',from_mix=False)
    points=xyz.copy()
    a=.83*sign
    points[:,2]+=np.sin(a)*abs(xyz[:,1]);points[:,1]*=np.cos(a)
    key.data.foreach_set('co',points.ravel())
    key.driver_add('value').driver.expression=f'max(0.,{sign}*(.19+.64*sin(((frame-1)/48-50)*87))/.83)'
  for frame in list(range(4897,6097,3))+[6096]:
   t=(frame-1)/48.-50.
   u=np.clip((t-55.5)/4.4,0.,1.)
   ob.location=(-.14+.29*u-.86*(1.-u)**7+1.66*u**8,20.78+.073*math.cos(11*u),4.13+.036*math.sin(13*u)+.22*(1.-u)**6+.51*u**5)
   ob.keyframe_insert(data_path='location',frame=frame)
 keep=~mask
 remap=np.cumsum(keep,dtype='i4')-1
 return v[keep],remap[idx[keep[idx[:,0]]]]

def flights(scene,cache,make_shader):
 # Each bird keeps a separate wing cycle. Their route is authored in
 # world space, including the two levels where the flock reappears.
 col=b.data.collections.new('Mistfall | Passage of the cranes')
 scene.collection.children.link(col)
 with np.load(cache/'cranes.npz') as f:
  vv=f['v'];faces=f['idx'];rest=f['flight']
 mat=make_shader('Cranes | Porcelain and charcoal',.044,.021,.52,'velvet')
 palette=np.array([[.51,.54,.56],[.51,.54,.56],[.27,.26,.24],[.016,.024,.031],[.63,.031,.014],[.32,.187,.049]])
 def route(f,g,phase):
  t=(f-1)/48.
  clock=t
  shift=np.zeros(3)
  if f<2401 or f>=8445:
   if f>=8445:clock=t-6044./48.
   local=clock
   if 828<=f<=2400:
    local=(827.+(f-828)*152./1572.)/48.
    if f>=1468:shift=[12.-(f-1844)*.05,53.,9.]
   elif f>=8445:local-=1420./48.
  else:
   local=19.;clock=t-50.
   if f<3745:shift=[7.-.94*clock,26.,5.3]
   elif f<7441:shift=[12.-1.25*(t-127.),32.,22.]
   else:shift=[12.-1.25*(t-155.),32.-1.96*(g==1),15.]
  h=local-19.
  return np.array([-(1.06+.21*g)*h,.18*h,.41*math.sin(.61*local+g*3.)+.086*math.sin(1.11*local+phase)+.084*h+.036*math.sin(clock*6.11+phase)])+shift
 frames=[]
 for a,end in [(456,1467),(1468,2400),(2401,3744),(6097,7440),(7441,8444),(8445,9072)]:
  frames+=list(range(a,end,12))+[end]
 for i,phase in enumerate(np.unique(vv[:,7])):
  mask=vv[:,7]==phase;src=vv[mask];p=rest[mask]
  remap=np.cumsum(mask,dtype='i4')-1
  idx=remap[faces[mask[faces[:,0]]]]
  assert idx.min()>=0
  xyz=src[:,:3].copy();g=int(src[0,8]+.0001)
  center=np.array([xyz[:,0].mean(),xyz[0,1]-p[0,1],xyz[0,2]-p[0,2]])
  xyz-=center
  mesh=b.data.meshes.new('Crested crane %02d'%(i+1))
  mesh.from_pydata(xyz.tolist(),[],idx.tolist());mesh.update()
  ob=b.data.objects.new(mesh.name,mesh);col.objects.link(ob)
  tint=palette[np.round((src[:,8]%1)*10).astype(int)]
  att=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
  att.data.foreach_set('color',np.c_[tint,np.ones(len(tint))].astype('f4').ravel())
  mesh.materials.append(mat)
  ob.shape_key_add(name='Glide')
  lift=np.clip((src[:,6]-.002)/.194,0.,1.)
  weight=np.sign(p[:,1])*lift**2*(3.-2.*lift)
  sec='((frame-1)/48-(125.91666667 if frame>=8445 else (50 if frame>2400 else 0)))'
  for direction,word in [(-1,'Downstroke'),(1,'Upstroke')]:
   key=ob.shape_key_add(name=word,from_mix=False)
   bent=xyz.copy()
   angle=direction*weight*(.824-.126*src[:,6])
   bent[:,1]+=p[:,1]*(np.cos(angle)-1.)-p[:,2]*np.sin(angle)
   bent[:,2]+=p[:,1]*np.sin(angle)+p[:,2]*(np.cos(angle)-1.)
   key.data.foreach_set('co',bent.ravel())
   key.driver_add('value').driver.expression=f'max(0,{direction}*(.13+.84*sin({sec}*{6.59+.143*phase:.6f}+{phase:.6f}-.83)*(.72+.28*sin({sec}*.781+{phase*.73:.6f}))))'
  for f in frames:
   ob.location=center+route(f,g,float(phase))
   ob.keyframe_insert(data_path='location',frame=f)
  for f,off in [(1,True),(456,False),(3745,True),(6097,False),(9073,True)]:
   ob.hide_viewport=ob.hide_render=off
   for field in ['hide_viewport','hide_render']:ob.keyframe_insert(data_path=field,frame=f)
 print('48 feathered cranes with independent wing cycles',flush=True)

def armillary(land,cache,span,shader):
 # Separate moving objects. Local X and the normal of the meridian plane
 # are the two physical pivot axes, as in the vertex program.
 from mathutils import Quaternion
 with np.load(cache/'armillary.npz') as data:
  verts=data['v'];idx=data['idx']
 def body(code,label):
  keep=verts[:,9]==code
  m=b.data.meshes.new(label)
  o=b.data.objects.new(label,m);land.objects.link(o)
  remap=np.cumsum(keep,dtype='i4')-1
  xyz=verts[keep,:3]
  i=remap[idx[keep[idx[:,0]]]]
  assert i.min()>=0
  m.vertices.add(len(xyz));m.vertices.foreach_set('co',xyz.copy().ravel())
  m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel())
  m.polygons.add(len(i))
  m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'));m.update(calc_edges=True)
  m.polygons.foreach_set('use_smooth',np.ones(len(i),bool))
  att=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
  att.data.foreach_set('color',np.c_[verts[keep,6:9],np.ones(len(xyz),'f4')].ravel())
  o.location=(.0,73.,15.6)
  span(o,2401,3744)
  return o
 sun=body(65,'Orrery | Central star')
 sun.data.materials.append(shader('Convective star',5.6,.04,.7,'skin'))
 enamel=shader('Gilt and lapis',.136,.681,.221,'metal')
 for j in range(5):
  o=body(96+j,'Orrery | Meridian %d'%(j+1));o.data.materials.append(enamel)
  o.rotation_mode='QUATERNION'
  previous=None
  for f in sorted(set(range(2401,3745,4))|{3744}):
   clock=(f-2401)/48.
   t=clock-15.
   az=.21+.68*j
   tilt=.119*math.sin(.18*t+1.474*j)+.082*(j-1.5) if j<4 else 1.13+.102*math.sin(.23*t)
   roll=t*(.056+.031*j)*(-1 if j%2 else 1)
   yaw=.117*clock+t*[.007,-.061,.037,-.044,-.169][j]
   q=Quaternion((0.,0.,1.),yaw)@Quaternion((math.cos(az),math.sin(az),0.),tilt)@Quaternion((math.sin(az),-math.cos(az),0.),roll)
   if previous is not None and previous.dot(q)<0:q.negate()
   previous=q
   o.rotation_quaternion=q
   o.keyframe_insert(data_path='rotation_quaternion',frame=f)

def school(land,cache,span,shader):
 from koi import shoal,posed_fish
 with np.load(cache/'koi.npz') as data:
  v=data['v'];idx=data['idx']
 xyz=v[:,:3]
 for k,name in enumerate(['Vermilion','Yamabuki','Silver']):
  mesh=b.data.meshes.new('Koi | '+name)
  mesh.from_pydata(xyz.tolist(),[],idx.tolist());mesh.update()
  ob=b.data.objects.new(mesh.name,mesh);land.objects.link(ob)
  span(ob,4897,6096)
  mesh.polygons.foreach_set('use_smooth',np.ones(len(idx),bool))
  pigment=np.tile([.93,.69,.439],(len(v),1))
  m=v[:,9]==103
  pearl=[1.,.91,.78]
  pattern=np.sin(21.*xyz[:,0]+3.*k)+.82*np.cos(30.*xyz[:,1])+np.sin(34.*xyz[:,2]+42.*xyz[:,0])
  pigment[m]=np.where(pattern[m,None]>.19,[[.87,.068,.014],[1.,.642,.071],[.023,.039,.074]][k],pearl if k!=1 else [.87,.208,.016])
  pigment[v[:,9]==105]=v[v[:,9]==105,6:9]
  att=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
  att.data.foreach_set('color',np.c_[pigment,np.ones(len(pigment))].astype('f4').ravel())
  mat=shader('Koi nacre',.32,.079,.215,'skin')
  mesh.materials.append(mat)
  ob.shape_key_add(name='Basis');mesh.shape_keys.use_relative=False
  for j in range(17):
   a=j*math.pi/8.
   key=ob.shape_key_add(name='Tail %02d'%j,from_mix=False)
   bent=posed_fish(xyz,a)
   fin=(v[:,9]==104)&(v[:,8]==1)
   bent[fin,2]+=.038*v[fin,6]**2*np.sin(a+xyz[fin,1]*9.)
   key.data.foreach_set('co',bent.astype('f4').ravel())
   key.interpolation='KEY_CARDINAL'
  mesh.shape_keys.driver_add('eval_time').driver.expression=f'10+10*((((frame-1)/48-120.16)*{7.41+.61*k}+{2.41*k})*{8./math.pi}%16)'
  motion_keys(ob,lambda f:shoal((f-1)/48.,k),4897,6096,4)

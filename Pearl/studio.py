import bpy as b,numpy as np,sys
from math import *
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES';S.cycles.samples=int(args[0]);S.cycles.use_denoising=True
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2
S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.011
S.render.image_settings.file_format='PNG';S.render.resolution_percentage=100
S.render.film_transparent=False
cp=b.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for dev in cp.devices:
 dev.use=dev.type=='OPTIX';print(dev.name,dev.use,flush=True)
if any(dev.use for dev in cp.devices):S.cycles.device='GPU'
S.view_settings.view_transform='Khronos PBR Neutral'
S.world=b.data.worlds.new('Dome');S.world.use_nodes=True
bg=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.785,.818,.94,1);bg.inputs[1].default_value=.149
nt=S.world.node_tree
lpath=nt.nodes.new('ShaderNodeLightPath')
mathNode=nt.nodes.new('ShaderNodeMath');mathNode.operation='MULTIPLY_ADD'
mathNode.inputs[1].default_value=5.;mathNode.inputs[2].default_value=.149
nt.links.new(lpath.outputs['Is Camera Ray'],mathNode.inputs[0]);nt.links.new(mathNode.outputs[0],bg.inputs[1])
def link(name,data):
 ob=b.data.objects.new(name,data);S.collection.objects.link(ob);return ob
def mat(name,r,sp,col=None):
 mat=b.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Roughness'].default_value=r;bs.inputs['Specular IOR Level'].default_value=sp
 if col:bs.inputs[0].default_value=(*col,1)
 else:
  a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Tint';nt.links.new(a.outputs[0],bs.inputs[0])
 if name=='Velvet':
  bs.inputs['Subsurface Weight'].default_value=.108
  bs.inputs['Subsurface Scale'].default_value=.024
  bs.inputs['Subsurface Radius'].default_value=(1.,.52,.27)
 if name=='Ground':
  bs.inputs['Emission Color'].default_value=(.97,.956,.934,1)
  bs.inputs['Emission Strength'].default_value=.038
 return mat
M=[mat('Velvet',.58,.204),mat('Olive glass',.34,.172),mat('Lip',.67,.06)]
b.ops.mesh.primitive_plane_add(size=2000,location=(0,0,.006))
plane=b.context.object;plane.data.materials.append(mat('Ground',.93,.02,(.625,.623,.61)))
nt=plane.data.materials[0].node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
rays=nt.nodes.new('ShaderNodeLightPath')
fac=nt.nodes.new('ShaderNodeMath');fac.operation='MULTIPLY_ADD';fac.inputs[1].default_value=1.37;fac.inputs[2].default_value=.038
nt.links.new(rays.outputs['Is Camera Ray'],fac.inputs[0]);nt.links.new(fac.outputs[0],bs.inputs['Emission Strength'])
a=np.load(D/'sculpt.npz');c=a['col'];idx=a['idx']
def character(f,ang,x=0):
 v=np.load(D/('frame%d.npy'%f))[:,:3].copy()
 # Pose-space correction, confined to the extending forearm. Keep the thumb and tips locked.
 if 433<=f<=487:
  s=np.load(D/'frame1.npy')[:,:3]
  def smooth(a):
   a=np.clip(a,0.,1.)
   return a*a*(3.-2.*a)
  arm=smooth((s[:,0]-.489)/.075)*smooth((1.32-s[:,2])/.114)*smooth((s[:,2]-.847)/.05)
  offset=float(np.load(D/('origin%d.npy'%f))[1])
  trans=np.load(D.parent/'Horizon/cache/camera.npy')[min(f,481)-1,19:35].reshape(4,4)
  center=trans@np.array([.677,-.442,1.542,1])
  depth=v[:,1]+offset-center[1]
  dorsal=smooth((v[:,2]-1.496)/.092)
  def g(y,w):return np.exp(-((depth-y)/w)**2)
  contact=smooth((f-433)/17.)*smooth((487-f)/8.)
  v[:,2]+=contact*arm*(dorsal*(.0144*g(-.026,.051)-.0079*g(.097,.069))-.003*g(.033,.09))
  v[:,0]+=contact*arm*(.005*g(.076,.069)-.003*g(-.024,.054))
 m=b.data.meshes.new('Pose');o=link('Milkfrog',m)
 m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
 m.loops.add(idx.size);m.loops.foreach_set('vertex_index',idx.ravel());m.polygons.add(len(idx))
 m.polygons.foreach_set('loop_start',np.arange(0,idx.size,3,dtype='i4'));m.update(calc_edges=True)
 m.polygons.foreach_set('use_smooth',np.ones(len(idx),bool))
 at=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 color=c.copy();color[:,3]=1.
 mask=(c[:,3]==1)
 color[mask,:3]*=[.999,.91,.85]
 at.data.foreach_set('color',color.ravel())
 for mt in M:m.materials.append(mt)
 m.polygons.foreach_set('material_index',np.clip(c[idx[:,0],3]-1,0,2).astype('i4'))
 o.rotation_euler.z=radians(ang);o.location.x=-x
 return o
camera=link('Lens',b.data.cameras.new('Lens'));S.camera=camera
def light(p,power,size,color,tgt=(0,0,1.16)):
 l=b.data.lights.new('Softbox','AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color
 ob=link('Softbox',l);ob.location=p;ob.rotation_euler=(V(tgt)-V(p)).to_track_quat('-Z','Y').to_euler()
 return ob
lamps=[light((2.9,3.92,5.75),364,3.77,(1.,.958,.872)),light((-3.86,2.8,3.54),119,3.56,(.886,.935,1.)),light((.45,-2.57,4.6),295,3.73,(1.,.954,.82))]
def render(name,w,h,width,focus,poses,dy=.0):
 obs=[character(*p) for p in poses]
 camera.data.type='ORTHO';camera.data.ortho_scale=width
 camera.location=V(focus)+V((0,9.,dy));camera.rotation_euler=(V(focus)-camera.location).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=str(D/(name+'.png'))
 b.ops.render.render(write_still=True)
 for ob in obs:
  data=ob.data;b.data.objects.remove(ob,do_unlink=True);b.data.meshes.remove(data)

def cinematic(name,w,h,f,cam,aim,lens,depth,door=False):
 for o in lamps:o.hide_render=True
 plane.hide_render=True

 world=S.world.node_tree
 for l in list(world.links):
  if l.to_node==bg and l.to_socket.name=='Strength':world.links.remove(l)
 bg.inputs[0].default_value=(.014,.038,.068,1);bg.inputs[1].default_value=.33
 S.view_settings.view_transform='AgX'
 S.view_settings.look='AgX - Medium High Contrast'
 S.view_settings.exposure=.43
 camera.data.type='PERSP';camera.data.lens=lens
 camera.location=cam;camera.rotation_euler=(V(aim)-V(cam)).to_track_quat('-Z','Y').to_euler()
 camera.data.dof.use_dof=True;camera.data.dof.focus_distance=depth
 camera.data.dof.aperture_fstop=1.95;camera.data.dof.aperture_blades=9
 hero=character(f,0)
 if door:
  for file in [D.parent/'UHD/cache/door.npz',D.parent/'Horizon/cache/inlay.npz']:
   ar=np.load(file);v=ar['v'];i=ar['idx']
   m=b.data.meshes.new('Knocker');o=link('Carved oak',m)
   m.from_pydata(v[:,:3].tolist(),[],i.tolist());m.update()
   o.location=(0.,-float(np.load(D/("origin%d.npy"%f))[1]),0.)
   at=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
   at.data.foreach_set('color',np.c_[v[:,6:9],np.ones(len(v),'f4')].ravel())
   for n,mt in enumerate([mat('Oak',.56,.236),mat('Brass',.29,.44)]):
    m.materials.append(mt);ntm=mt.node_tree
    bs=next(n for n in ntm.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Metallic'].default_value=.8 if n else .01
    bump=ntm.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.0024
    tex=ntm.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=67 if n else 5.4
    tex.inputs['Detail'].default_value=6;coord=ntm.nodes.new('ShaderNodeTexCoord')
    mul=ntm.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1.,1.,1.) if n else (29.,2.,1.)
    ntm.links.new(coord.outputs['Object'],mul.inputs[0]);ntm.links.new(mul.outputs[0],tex.inputs[0])
    ntm.links.new(tex.outputs[0],bump.inputs['Height']);ntm.links.new(bump.outputs[0],bs.inputs['Normal'])
   m.polygons.foreach_set('material_index',np.isin(v[i[:,0],9],[8,18,21,19]).astype('i4'))
   m.polygons.foreach_set('use_smooth',np.isin(v[i[:,0],9],[8,18,21,19]))
  light((.82,.325,2.996),24,1.19,(1.,.697,.374),aim)
  light((2.88,-.116,1.78),34,1.22,(.474,.67,1.),aim)
  light((.335,.778,1.87),2.18,.417,(1.,.462,.124),aim)
 else:
  light((2.77,2.96,3.74),182,2.05,(1.,.816,.526),aim)
  light((-1.35,1.73,2.2),42,2.16,(.35,.64,1.),aim)
  light((-.5,-1.88,3.28),316,1.39,(.58,.827,1.),aim)
  light((1.29,-1.79,1.47),155,1.12,(1.,.53,.17),aim)
  b.ops.mesh.primitive_plane_add(size=100,location=(0,0,.006))
  b.context.object.data.materials.append(mat('Slate',.31,.36,(.017,.025,.028)))
  rng=np.random.default_rng(791)
  for i in range(82):
   col=(1.,.35,.062) if i%4 else (.23,.68,.97)
   if i<2 or i%4==0 or i%4==1:
    mLight=mat('Distant flame',.73,.12,col)
    bs=next(n for n in mLight.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(*col,1)
    bs.inputs['Emission Strength'].default_value=float(rng.uniform(1.,16.))
   b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=float(rng.uniform(.006,.038)),location=(float(rng.uniform(-6,5)),float(rng.uniform(-6,-1.85)),float(rng.uniform(.34,3.95))))
   b.context.object.data.materials.append(mLight)
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=str(D/(name+'.png'))
 b.ops.render.render(write_still=True)

for name in args[1:]:
 if name=='Hands':render(name,1152,1248,.681,(.574,0,1.043),[(1,0,0)],.12)
 if name=='Model':render(name,2400,1170,5.53,(0,0,1.211),[(1,-90,-1.795),(1,0,0),(1,180,1.795)],.47)
 if name=='Walk':render(name,2560,828,8.52,(0,0,1.21),[(f,-81,(k-2)*1.693) for k,f in enumerate([63,69,74,80,86])],.64)
 if name.startswith('Copper'):
  w=1200 if name=='CopperTest' else 1920
  cinematic(name,w,int(w*.625),458,(2.14,-.59,1.99),(.622,.53,1.509),53,2.035,True)
 if name.startswith('Light'):
  w=864 if name=='LightTest' else 1440
  cinematic(name,w,int(w*1.25),1,(2.184,4.779,1.31),(.0,.082,1.228),64,4.953)

 if name=='mini':render(name,1590,780,5.47,(0,0,1.22),[(1,-90,-1.78),(1,0,0),(1,180,1.78)],.26)
 if name=='test':render(name,780,860,.649,(.608,0,1.014),[(1,0,0)],.09)
 if name=='check':
  for j in [0,1]:
   render('motion%d'%j,1800,572,8.77,(0,0,1.22),[(f,-90,(k-2)*1.73) for k,f in enumerate(([71,74,77,80,83] if not j else [86,89,92,95,98]))],.4)
 if name=='reach' or name=='Profile':
  w=1000 if name=='reach' else 1720
  render(name,w,int(w*.79),1.789,(-.181,0,1.631),[(458,98,0)],.58)
 if name=='Detail':
  cinematic(name,1620,1012,458,(1.843,-.545,1.798),(.614,.589,1.52),58,1.787,True)
 if name=='series':
  render(name,2100,875,5.07,(-.188,0,1.454),[(415,94,-1.625),(440,94,0.),(458,94,1.61)],.61)


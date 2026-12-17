import bpy as b,sys,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache'
S=b.context.scene;S.frame_set(1)
def make_shader(name,glow,metal,rough,fx):
 mat=b.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree; add=nt.nodes.new;link=nt.links.new
 vs=add('ShaderNodeVertexColor');vs.layer_name='Tint';vs.location=(-850,310)
 bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 uv=add('ShaderNodeAttribute');uv.attribute_name='Flow';uv.location=(-1250,-120)
 if fx in ['fall','glaze','window']:
  mapping=add('ShaderNodeMapping');mapping.location=(-1000,-120)
  mapping.inputs['Scale'].default_value={'fall':(17.,1.9,.38),'glaze':(8.,4.,.01),'window':(1.,2.,.01)}[fx]
  link(uv.outputs['Vector'],mapping.inputs['Vector'])
  if fx=='fall':
   dr=mapping.inputs['Location'].driver_add('default_value',1).driver;dr.expression='-frame*0.01265'
 noise=add('ShaderNodeTexNoise');noise.location=(-740,-160)
 noise.inputs['Scale'].default_value=6 if fx=='fall' else 31
 noise.inputs['Detail'].default_value=4.
 if fx=='fall':link(mapping.outputs[0],noise.inputs[0])
 else:
  coord=add('ShaderNodeTexCoord');coord.location=(-1000,-620)
  link(coord.outputs['Object'],noise.inputs[0])
 f=noise.outputs[0]
 if fx in ['glaze','window']:
  def wave(axis):
   w=add('ShaderNodeTexWave');w.location=(-750,-600 if axis=='X' else -1030);w.bands_direction=axis
   w.inputs['Scale'].default_value=1.39 if fx=='window' else 1.37
   link(mapping.outputs[0],w.inputs[0]);return w.outputs[0]
  w1,w2=wave('X'),wave('Y')
  mul=add('ShaderNodeMath');mul.operation='MINIMUM';mul.location=(-464,-619)
  link(w1,mul.inputs[0]);link(w2,mul.inputs[1]);f=mul.outputs[0]
 ramp=add('ShaderNodeValToRGB');ramp.location=(-405,-141)
 a,j=ramp.color_ramp.elements
 a.position=.008 if fx=='window' else .24
 j.position=.073 if fx=='window' else .72
 g={'fall':.142,'window':.008,'glaze':.52}.get(fx,.46)
 a.color=(g,g,g,1.);j.color=(1,1,1,1)
 link(f,ramp.inputs[0]);mix=add('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-243,240)
 mix.inputs[0].default_value=1.;link(vs.outputs[0],mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs[0])
 if glow:
  link(mix.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=glow
 bump=add('ShaderNodeBump');bump.location=(-171,-382)
 bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.021 if fx!='fall' else .089
 link(f,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 return mat
import math
from mathutils import Matrix,Vector
sys.path.insert(0,str(D))
from touch import tilted
O=b.data.objects
land=b.data.collections.new('TIDE • 01 | Twin cities')
S.collection.children.link(land)
hinge=O['Push • hinge']
for old in list(hinge.children):
 if old.type=='MESH':old.hide_render=True;old.hide_viewport=True
for name in ['Understory','Mountain forest']:
 old=O.get(name)
 if old:old.hide_render=True;old.hide_viewport=True
# Preserve the acting on either side of the aerial shot.
for action in b.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     keys=fc.keyframe_points
     if not keys or keys[-1].co.x<828:continue
     for k in reversed(list(keys)):
      if k.co.x>=828:
       t=k.co.x
       k.co.x=t+864*min(1.,(t-827)/153.)
     fc.update()
S.frame_end=2688
for marker in S.timeline_markers:
 if marker.frame>980:marker.frame+=864
for filename,previous,name in [('palace','Palaces, eaves and suspended causeways','Vermilion courts'),('cascades','Cloudfall','Cloudfall • six cataracts'),
 ('meridian',None,'Sun gate • cast bronze and chimes'),('ridge',None,'Pines and fluted cliffs'),('garden',None,'Lamp garden • ferns and vines'),('horizon',None,'Outer ranges'),
 ('harbour',None,'Lotus citadel • riverside wards'),('canal',None,'Jade channel'),('flock',None,'Migrating cranes'),('dust',None,'Pollen'),
 ('door',None,'Gilded oak'),('inlay',None,'Enamel tracery'),('ring',None,'Moving bronze knocker'),('wild','Karst and granite','Carved valley')]:
 if previous:
  old=b.data.objects[previous]
  b.data.objects.remove(old,do_unlink=True)
 folder={'door':D.parent/'UHD/cache','inlay':D.parent/'Horizon/cache'}.get(filename,C)
 data=np.load(folder/(filename+'.npz'));v=data['v'];i=data['idx']
 if filename=='wild':i=i[v[i[:,0],9]==10]
 if filename=='door':
  i=i[~np.any((i>=12904)&(i<13672),axis=1)];v[11814:12904,2]+=.213
 if filename=='inlay':v[8776:9856,2]+=.213
 keep,i=np.unique(i.ravel(),return_inverse=True)
 v=v[keep];i=i.astype('i4').reshape(-1,3)
 m=b.data.meshes.new(name);o=b.data.objects.new(name,m);land.objects.link(o)
 xyz=v[:,:3].copy()
 if filename in ('door','inlay','ring'):
  o.parent=hinge
  if filename=='ring':
   pivot=np.array([.67,-.226,1.773])
   xyz-=pivot;o.location=pivot+[1.5,0,0]
   for f in range(451,591,2):
    o.rotation_euler.x=math.atan2(tilted(f)[2,1],tilted(f)[1,1])
    o.keyframe_insert(data_path='rotation_euler',frame=f)
  else:xyz[:,0]+=1.5
 m.vertices.add(len(v));m.vertices.foreach_set('co',xyz.ravel())
 m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel());m.polygons.add(len(i))
 m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'));m.update(calc_edges=True)
 m.polygons.foreach_set('use_smooth',np.ones(len(i),dtype=bool))

 k=v[:,9].astype('i4')
 tint=v[:,6:9].copy()
 vec=m.attributes.new('Flow',type='FLOAT_VECTOR',domain='POINT');vec.data.foreach_set('vector',tint.ravel())
 tint[np.isin(k,[12,40,41])]=[.507,.829,.96]
 tint[k==49]=[.11,.13,.16];tint[k==50]=[.41,.162,.02]
 tint[k==42]=[.023,.127,.144]
 tint[k==43]=np.array([1.,.463,.138])*(.113+1.28*tint[k==43,2:3])
 a=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.c_[tint,np.ones(len(v),'f4')].ravel())
 ids=m.attributes.new('Surface',type='INT',domain='POINT');ids.data.foreach_set('value',k)
 sel=np.zeros(len(k),'i4')
 if filename not in ('cascades','ridge','horizon','wild'):
  recipes=[('Lacquer',0,.07,.39,'grain'),('Gold leaf',0,.84,.28,'metal'),('Jade roof tile',0,.18,.237,'glaze'),('Lattice screens',1.17,0,.63,'window'),('Paper lanterns',2.56,0,.71,'cloth')]
  sel[(k==18)&(tint[:,0]>.69)]=1;sel[np.isin(k,[42,20])]=2;sel[k==43]=3;sel[np.isin(k,[19,9,21,50])]=4;sel[np.isin(k,[45,8])]=1
  if filename=='canal':
   recipes=[('Canal reflections',0,.52,.158,'water')];sel[:]=0
 else:
  recipes=[('Water • current',.23,.042,.225,'fall'),('Spray',.61,.021,.32,'foam'),('Basalt and moss',0,.08,.574,'rock')]
  sel[k==41]=1;sel[np.isin(k,[10,44,47])]=2
 for r in recipes:m.materials.append(make_shader(*r))
 m.polygons.foreach_set('material_index',sel[i[:,0]].copy())
 print(name,len(v),len(i),flush=True)

# Pack the knitted grip as one continuously deforming mesh for the insert.
a=np.load(C/'grip.npz');col=a['col'];i=a['idx']
data=np.memmap(C/'grip.bin',mode='r',dtype='f4',shape=(92,len(col),6))
keep,i=np.unique(i[np.all(col[i,3]==1,axis=1)].ravel(),return_inverse=True)
i=i.astype('i4').reshape(-1,3)
m=b.data.meshes.new('Contact pose • webbed hand')
g=b.data.objects.new('Hero • grasp and release',m);land.objects.link(g)
m.vertices.add(len(keep));m.vertices.foreach_set('co',data[0,keep,:3].copy().ravel())
m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel());m.polygons.add(len(i))
m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'));m.update(calc_edges=True)
m.polygons.foreach_set('use_smooth',np.ones(len(i),bool))
a=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
a.data.foreach_set('color',np.c_[col[keep,:3],np.ones(len(keep),'f4')].ravel())
mat=make_shader('Golden velvet',0,.0,.63,'matte')
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
vs=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
mat.node_tree.links.new(vs.outputs[0],bs.inputs[0])
for l in list(bs.inputs['Normal'].links):mat.node_tree.links.remove(l)
m.materials.append(mat)
g.shape_key_add(name='Basis')
m.shape_keys.use_relative=False
for j in range(1,92):
 k=g.shape_key_add(name='Grip %04d'%(j+406),from_mix=False)
 k.data.foreach_set('co',data[j,keep,:3].copy().ravel());k.interpolation='KEY_LINEAR'
for j in range(92):
 m.shape_keys.eval_time=10*j
 m.shape_keys.keyframe_insert(data_path='eval_time',frame=406+j)
for t in (405,406,497,498):
 for ob in [g,O['Mallow • continuous skin']]:
  ob.hide_viewport=ob.hide_render=((ob==g)!=(406<=t<=497))
  for prop in ['hide_viewport','hide_render']:ob.keyframe_insert(data_path=prop,frame=t)
print('Grip keys packed',flush=True)
# The projection matrix includes the bank angle at the two bridge passes.
shots=np.load(C/'shots.npy')
for start,end,name in [(313,405,'Pollen | The guide'),(406,497,'02   Touch'),(828,1844,'Aerial • Falls to lotus harbour'),(2209,2472,'Pilgrim | Scale')]:
 if start==828:
  cam=O.new(name,b.data.cameras.new(name));land.objects.link(cam)
  S.timeline_markers.new(name,frame=start).camera=cam
 else:cam=O[name];cam.animation_data_clear();cam.data.animation_data_clear()
 cam.data.clip_start=.045;cam.data.clip_end=520;cam.data.dof.use_dof=False
 cam.rotation_mode='QUATERNION';cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL'
 prev=None
 for t in sorted(set(range(start,end+1,2))|{end}):
  row=shots[t-1];M=row[:16].reshape(4,4)
  cam.location=row[16:19];cam.data.lens=float(18*np.linalg.norm(M[0,:3]))
  q=Matrix([list(M[j,:3]/np.linalg.norm(M[j,:3])) for j in [0,1,2]]).transposed().to_quaternion()
  if prev is not None and q.dot(prev)<0:q.negate()
  prev=q;cam.rotation_quaternion=q
  for ob,field in [(cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens')]:ob.keyframe_insert(data_path=field,frame=t)
from flight import pose
for name,component in [('Aurelia   /   L','wing0'),('Aurelia   /   R','wing1')]:
 o=O[name];o.animation_data_clear()
 for f in range(1,2690,2):
  t=(f-1-864*min(1,max(0,(f-827)/1017)))/48
  p,r,s=pose(t,component)
  o.location=p;o.rotation_euler=r;o.scale=(s,)*3
  for prop in ['location','rotation_euler','scale']:o.keyframe_insert(data_path=prop,frame=f)
ed=S.sequence_editor
for strip in list(ed.strips):
 if strip.type=='SOUND':ed.strips.remove(strip)
strip=ed.strips.new_sound('River • Musashi and ambient mix',str(D/'River.wav'),1,1)
strip.sound.pack()
S['Final']='Tide-4K.mp4 | 56 seconds | Tide/render.py supplies film lighting, particles and water'
S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=100
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'Tide.blend'),compress=True)
print(S.frame_end,S.render.fps,len(S.timeline_markers),strip.sound.packed_file is not None,flush=True)

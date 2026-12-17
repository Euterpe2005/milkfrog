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
 bump.inputs['Strength'].default_value=.061 if fx in ('skin','eye') else .37;bump.inputs['Distance'].default_value=.021 if fx!='fall' else .089
 link(f,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 return mat
import math
from mathutils import Matrix,Vector
sys.path.insert(0,str(D))
from touch import tilted
O=b.data.objects
land=b.data.collections.new('Mistfall • 01 | Twin cities')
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
       k.co.x=t+7464*min(1.,(t-827)/153.)
     fc.update()
S.frame_end=9288
for marker in S.timeline_markers:
 if marker.frame>980:marker.frame+=7464
from native import key_flukes,populate,dragonfly,flights
from ocean import migration
b.data.objects.remove(O['The Tide Keeper'],do_unlink=True)
# Replace the early double stop with the same hinge profile as the film.
cut=np.load(C/'camera.npy')
hinge.animation_data_clear()
for f in range(457,764):
 mat0=cut[f-1,19:35].reshape(4,4)
 hinge.rotation_euler.z=math.atan2(mat0[1,0],mat0[0,0])
 hinge.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
worlds={}
def span(ob,lo,hi):
 for t,off in [(1,True),(lo,False),(hi+1,True)]:
  ob.hide_viewport=ob.hide_render=off
  for k in ('hide_viewport','hide_render'):ob.keyframe_insert(data_path=k,frame=t)
for filename,previous,name in [
 ('wing0','Aurelia   /   L','Aurelia   /   L'),('wing1','Aurelia   /   R','Aurelia   /   R'),('aurelia',None,'Aurelia • thorax'),
 ('acer','Autumn maples','Autumn maples'),
 ('petalraft',None,'Lotus | Flower lights'),
 ('green-lake',None,'Meridian | Hillside thickets'),('green-market',None,'Market | Hillside thickets'),
 ('green-gardenlake',None,'Lotus lake | Hillside thickets'),('green-soundings',None,'Citadel | Hillside thickets'),
 ('green-pilgrimage',None,'Sanctuary | Hillside thickets'),('green-cloudsea',None,'Cloud sea | Hillside thickets'),
 ('quays',None,'Waterside gardens and landing stages'),('soundings',None,'Distant shore • viaduct'),
 ('lake',None,'Sun lake • vermilion sails'),
 ('market',None,'Lantern quarter'),('gardenlake',None,'Moon garden and lotus pond'),
 ('pilgrimage',None,'Ascent to the sanctuary'),('silverspray',None,'Temple cataracts'),
 ('cloudsea',None,'Highlands above the clouds'),('whale',None,'Migration • matriarch'),('palace','Palaces, eaves and suspended causeways','Vermilion courts'),('cascades','Cloudfall','Cloudfall • six cataracts'),
 ('meridian',None,'Sun gate • cast bronze and chimes'),('ridge',None,'Pines and fluted cliffs'),('bower',None,'Lamp garden • ferns and vines'),('horizon',None,'Outer ranges'),
 ('harbour',None,'Lotus citadel • riverside wards'),('canal',None,'Jade channel'),('dust',None,'Pollen'),
 ('door',None,'Gilded oak'),('inlay',None,'Enamel tracery'),('ring',None,'Moving bronze knocker'),('wild','Karst and granite','Carved valley')]:
 if previous and previous in b.data.objects:
  old=b.data.objects[previous]
  b.data.objects.remove(old,do_unlink=True)
 folder={'door':D.parent/'UHD/cache','inlay':D.parent/'Horizon/cache'}.get(filename,C)
 data=np.load(folder/(filename+'.npz'));v=data['v'];i=data['idx']
 if filename=='gardenlake':
  from garden import refine
  refine(v)
  from koi import remove_plain_lights
  i=remove_plain_lights(v,i)
  v,i=dragonfly(v,i,land,span,make_shader)
 if filename=='wild':i=i[v[i[:,0],9]==10]
 if filename=='door':
  i=i[~np.any((i>=12904)&(i<13672),axis=1)];v[11814:12904,2]+=.213
 if filename=='inlay':v[8776:9856,2]+=.213
 if filename in ('whale','door','wild'):
  used=np.zeros(len(v),bool);used[i.ravel()]=True
  keep=np.flatnonzero(used)
  reindex=np.cumsum(used,dtype='i4')-1
  v=v[keep];i=reindex[i]
 i=np.ascontiguousarray(i,dtype='i4').reshape(-1,3)
 m=b.data.meshes.new(name);o=b.data.objects.new(name,m);land.objects.link(o)
 worlds[filename]=o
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
 if not filename.startswith('green-') and filename not in ('ridge','horizon','wild','quays','cranes','dust','whale','canal','ring','door','inlay','bower'):
  vec=m.attributes.new('Flow',type='FLOAT_VECTOR',domain='POINT');vec.data.foreach_set('vector',tint.ravel())
 tint[np.isin(k,[12,40,41])]=[.507,.829,.96]
 tint[np.isin(k,[82,83])]=[1.,.56,.143]
 tint[k==60]=np.where(tint[k==60,2:3]<1.,[.56,.041,.02],[.86,.501,.109])
 tint[k==75]=[.056,.21,.234];tint[k==76]=[1.,.327,.043];tint[k==77]=[.408,.173,.039]
 tint[k==79]=np.array([1.03,.817,.814])+tint[k==79,0:1]*np.array([.0,-.543,-.359])
 tint[k==80]=[.031,.199,.087];tint[k==81]=[.177,.056,.022]
 if filename=='cranes':
  tint[k==49]=np.array([[.51,.54,.56],[.51,.54,.56],[.27,.26,.24],[.016,.024,.031],[.63,.031,.014],[.32,.187,.049]])[np.round((v[k==49,8]%1)*10).astype(int)]
 tint[k==50]=[.41,.162,.02]
 tint[k==61]=[1.,.39,.071]
 tint[k==64]=[1.,.27,.31]
 tint[k==42]=[.023,.127,.144]
 tint[k==43]=np.array([1.,.463,.138])*(.113+1.28*tint[k==43,2:3])
 # Reuse a restrained fraction of the per-vertex bounce and occlusion
 # for the native material preview. Keep the lamp surfaces emissive.
 baked=C/('light-'+filename+'.npz')
 if baked.is_file():
  with np.load(baked) as lightfile:bake=lightfile['light']
  if filename in ('door','wild'):bake=bake[keep]
  if filename=='gardenlake':
   rawtypes=data['v'][:,9];bake=bake[~np.isin(rawtypes,[71,72])]
  assert len(bake)==len(tint),(filename,len(bake),len(tint))
  occlude=(.254*bake[:,0].astype('f4')+.131*bake[:,1]+.074*bake[:,3])[:,None]/255.
  occlude[np.isin(k,[9,19,21,43,50,61,65,76,82,83,85,93,94])]=0.
  tint*=1.-occlude
  tint+=np.minimum(.02,.21*tint)*(bake[:,2:3].astype('f4')/255.)*np.array([1.,.417,.158],dtype='f4')
  del bake,occlude
 color=np.ones((len(tint),4),'f4');color[:,:3]=tint
 a=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT');a.data.foreach_set('color',color.ravel())
 del color
 ids=m.attributes.new('Surface',type='INT',domain='POINT');ids.data.foreach_set('value',k)
 sel=np.zeros(len(k),'i4')
 if filename not in ('cascades','silverspray','ridge','horizon','wild'):
  recipes=[('Lacquer',0,.07,.39,'grain'),('Gold leaf',0,.84,.28,'metal'),('Jade roof tile',0,.18,.237,'glaze'),('Lattice screens',1.17,0,.63,'window'),('Paper lanterns',2.56,0,.71,'cloth')]
  sel[(k==18)&(tint[:,0]>.69)]=1;sel[np.isin(k,[42,20])]=2;sel[k==43]=3;sel[np.isin(k,[19,9,21,50,61,65,76,82,83,85])]=4;sel[np.isin(k,[45,8,77])]=1
  if filename=='whale':
   recipes=[('Wet indigo hide',0,.036,.241,'skin'),('Eye and amber iris',.113,.19,.156,'eye'),('Pearly flecks',.221,.23,.354,'shell')]
   sel[:]=0;sel[k==31]=1;sel[k==33]=2
  if filename=='bower':
   recipes+=[('Leaf cuticle',0.,.021,.431,'velvet'),('Petals',0.,.006,.51,'velvet'),('Cap bioluminescence',.57,0.,.26,'cloth')]
   recipes.append(('Wet schist',0.,.097,.366,'rock'))
   sel[k==5]=8
   sel[np.isin(k,[89,90,46])]=5;sel[k==91]=6;sel[np.isin(k,[92,93,94])]=7
  if filename.startswith('green-'):
   recipes=[('Cedar foliage',0.,.016,.687,'velvet'),('Cedar bark',0.,.04,.748,'grain')]
   sel[:]=0;sel[k==102]=1
  if filename=='acer':
   recipes=[('Maple leaves',0.,.012,.51,'velvet'),('Bark',0.,.017,.75,'grain')]
   sel[:]=0;sel[k!=86]=1
  if filename=='petalraft':
   recipes=[('Petals',.225,.024,.442,'velvet'),('Living wick',7.16,.0,.624,'cloth')]
   sel[:]=0;sel[k==107]=1
  if filename=='canal':
   recipes=[('Canal reflections',0,.52,.158,'water')];sel[:]=0
 else:
  recipes=[('Water • current',.23,.042,.225,'fall'),('Spray',.61,.021,.32,'foam'),('Basalt and moss',0,.08,.574,'rock')]
  sel[k==41]=1;sel[np.isin(k,[10,44,47,73,74])]=2
 for r in recipes:m.materials.append(make_shader(*r))
 if filename=='canal':
  waterShader=next(n for n in m.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  waterShader.inputs['Transmission Weight'].default_value=.64
  waterShader.inputs['IOR'].default_value=1.333
  waterShader.inputs['Metallic'].default_value=.091
 m.polygons.foreach_set('material_index',sel[i[:,0]].copy())
 if filename=='whale':key_flukes(o,xyz)
 print(name,len(v),len(i),flush=True)
 data.close()
 del xyz,tint,sel,i,v,k

outdoor={'soundings':(1301,2400),'lake':(2401,3744),'market':(3745,4896),
 'gardenlake':(4897,6096),'petalraft':(4897,6096),'pilgrimage':(6097,7440),'silverspray':(6097,7440),
 'cloudsea':(7441,8444),'whale':(7441,8444)}
for key in list(outdoor):
 if 'green-'+key in worlds:outdoor['green-'+key]=outdoor[key]
old_meshes=[o for o in S.objects if o.type in ('MESH','CURVE','FONT') and not o.hide_render and o not in [worlds[k] for k in outdoor]]
for o in old_meshes:
 for f,off in [(2400,False),(2401,True),(8445,False)]:
  o.hide_render=o.hide_viewport=off
  for prop in ('hide_render','hide_viewport'):o.keyframe_insert(data_path=prop,frame=f)
for key,(lo,hi) in outdoor.items():span(worlds[key],lo,hi)
water=worlds['canal'].copy();water.animation_data_clear();water.name='Water • outer basins'
land.objects.link(water);water.location.y=-54.;span(water,2401,6096)
from native import armillary,school
armillary(land,C,span,make_shader)
school(land,C,span,make_shader)
populate(land,worlds['whale'],span)
flights(S,C,make_shader)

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
source=np.load(C/'shots.npy')
assert len(source)==3244
shots=np.vstack([source[:2400],np.load(C/'voyage.npy'),source[2400:]])
np.save(C/'longshots.npy',shots)
from cut import cuts,inner
shot_list=cuts()
journey=[(f,end-1,n) for (f,n),end in zip(shot_list,[q[0] for q in shot_list[1:]]+[8445])]
extra=[(828,1116,'Aerial approach'),(1285,1452,'Beyond the bridge'),(1609,1844,'Climb to the citadel'),(2053,2400,'High oblique over the lotus city')]+[(a+(6044 if a>2400 else 0),b-1+(6044 if a>2400 else 0),name) for a,b,name,_ in inner]
for start,end,name in [(1,312,'01   Into the hollow'),(313,405,'Pollen | The guide'),(406,497,'02   Touch'),(498,737,'03   First light'),(738,827,'04   Beyond the clouds'),(8445,8600,'Leviathan | Passage'),(8809,9072,'Pilgrim | Scale'),(9073,9288,'05   Still in wonder')]+extra+journey:
 if 828<=start<8445 or start==8601:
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
for name,component in [('Aurelia   /   L','wing0'),('Aurelia   /   R','wing1'),('Aurelia • thorax','aurelia')]:
 o=O[name];o.animation_data_clear()
 for f in list(range(1,830,2))+list(range(8445,9289,2)):
  t=(f-1-7464*min(1,max(0,(f-827)/7617)))/48
  p,r,s=pose(t,component)
  o.location=p;o.rotation_euler=r;o.scale=(s,)*3
  for prop in ['location','rotation_euler','scale']:o.keyframe_insert(data_path=prop,frame=f)
ed=S.sequence_editor
for strip in list(ed.strips):
 if strip.type=='SOUND':ed.strips.remove(strip)
strip=ed.strips.new_sound('River • Musashi and ambient mix',str(D/'River.wav'),1,1)
strip.sound.pack()
strip.sound.filepath='//Mistfall/River.wav'
S.render.filepath='//Mistfall/frames/'

S['Animation']='Continuous world clock for the valley whale and pod. Match at 8445. Camera markers include beats within a moving shot.'
S['Final']='Mistfall-Cinema.mp4 | 193.5 seconds | Mistfall/render.py and outer.py supply lighting, atmosphere and water'
S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=100
S.render.fps=48
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/('Mistfall-Edit.blend' if '--candidate' in sys.argv else 'Mistfall.blend')),compress=True)
print(S.frame_end,S.render.fps,len(S.timeline_markers),strip.sound.packed_file is not None,flush=True)

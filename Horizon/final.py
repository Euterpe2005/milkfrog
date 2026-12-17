import bpy as b,sys,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache'
sys.path.insert(0,str(D));from flight import pose
S=b.context.scene;S.frame_set(1)
land=b.data.collections.new('08   /   The city of a thousand flames');S.collection.children.link(land)
creatures=b.data.collections.new('09   /   The celestial migration');S.collection.children.link(creatures)
for filename,name in [('maples','Autumn maples'),('palace','Palaces, eaves and suspended causeways'),('carving','Lantern walk and braided columns'),('inlay','Gilded vine and jade enamel'),('whale','The Tide Keeper'),('wing0','Aurelia   /   L'),('wing1','Aurelia   /   R'),('festival','Sky lanterns')]:
 a=np.load(C/(filename+'.npz'));v=a['v'];i=a['idx'];m=b.data.meshes.new(name);o=b.data.objects.new(name,m)
 moving=filename in ('whale','wing0','wing1','festival')
 (creatures if moving else land).objects.link(o)
 xyz=v[:,:3].copy()
 if filename=='inlay':
  o.parent=b.data.objects['Push • hinge'];xyz[:,0]+=1.5
 m.vertices.add(len(v));m.vertices.foreach_set('co',xyz.ravel())
 m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel());m.polygons.add(len(i))
 m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'));m.update(calc_edges=True)
 m.polygons.foreach_set('use_smooth',np.ones(len(i),dtype=bool))
 a=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',np.c_[v[:,6:9],np.ones(len(v),'f4')].ravel())
 ids=m.attributes.new('Surface',type='INT',domain='POINT');ids.data.foreach_set('value',v[:,9].astype('i4'))
 for luminous in (0,1):
  mat=b.data.materials.new(name+(' / light' if luminous else ' / shade'));mat.use_nodes=True
  nt=mat.node_tree;vs=nt.nodes.new('ShaderNodeVertexColor');vs.layer_name='Tint'
  bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
  nt.links.new(vs.outputs[0],bs.inputs[0])
  if luminous:
   nt.links.new(vs.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=3.2
  m.materials.append(mat)
 m.polygons.foreach_set('material_index',np.isin(v[i[:,0],9],[19,21,33,36]).astype('i4'))
 if moving:
  for f in range(1,1826,2 if filename.startswith('wing') else 4):
   p,r,s=pose((f-1)/48,filename)
   o.location=p;o.rotation_euler=r;o.scale=(s,)*3
   for prop in ['location','rotation_euler','scale']:o.keyframe_insert(data_path=prop,frame=f)
 if filename=='whale':
  o.shape_key_add(name='Basis')
  for j,d in enumerate(np.load(C/'swim.npy')):
   sk=o.shape_key_add(name='Stroke %02d'%j)
   sk.data.foreach_set('co',d[:,:3].copy().ravel())
   for frame in range(1+j*15-240,2050,240):
    for dx,value in [(-15,0),(0,1),(15,0)]:sk.value=value;sk.keyframe_insert(data_path='value',frame=frame+dx)
  for l in sk.id_data.animation_data.action.layers:
   for st in l.strips:
    for cb in st.channelbags:
     for fc in cb.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
 print(name,len(v),flush=True)
from recam import cameras
from mathutils import Vector
for i in list(range(313,406))+list(range(981,1609)):
 cam=b.data.objects['Pollen | The guide' if i<406 else 'Leviathan | Passage' if i<1345 else 'Pilgrim | Scale']
 loc,target,lens=cameras(i)
 cam.location=loc;delta=Vector(target)-Vector(loc)
 cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.dof.focus_distance=delta.length
 for o,p in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens'),(cam.data.dof,'focus_distance')]:o.keyframe_insert(data_path=p,frame=i)
S['Final']='Horizon-4K.mp4 | final light, haze and grade from Horizon/render.py'
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'Horizon.blend'))
print(S.frame_end,S.render.fps,len(S.timeline_markers),S.sequence_editor.strips[0].sound.packed_file is not None,flush=True)

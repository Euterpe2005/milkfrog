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
for filename,previous,name in [('palace','Palaces, eaves and suspended causeways','Vermilion courts'),('cascades','Cloudfall','Cloudfall • six cataracts')]:
 old=b.data.objects[previous];land=old.users_collection[0]
 b.data.objects.remove(old,do_unlink=True)
 data=np.load(C/(filename+'.npz'));v=data['v'];i=data['idx'];m=b.data.meshes.new(name);o=b.data.objects.new(name,m);land.objects.link(o)
 xyz=v[:,:3].copy()
 m.vertices.add(len(v));m.vertices.foreach_set('co',xyz.ravel())
 m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel());m.polygons.add(len(i))
 m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'));m.update(calc_edges=True)
 m.polygons.foreach_set('use_smooth',np.ones(len(i),dtype=bool))

 k=v[:,9].astype('i4')
 tint=v[:,6:9].copy()
 vec=m.attributes.new('Flow',type='FLOAT_VECTOR',domain='POINT');vec.data.foreach_set('vector',tint.ravel())
 tint[np.isin(k,[12,40,41])]=[.507,.829,.96]
 tint[k==42]=[.023,.127,.144]
 tint[k==43]=np.array([1.,.463,.138])*(.113+1.28*tint[k==43,2:3])
 a=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.c_[tint,np.ones(len(v),'f4')].ravel())
 ids=m.attributes.new('Surface',type='INT',domain='POINT');ids.data.foreach_set('value',k)
 sel=np.zeros(len(k),'i4')
 if filename=='palace':
  recipes=[('Lacquer',0,.07,.39,'grain'),('Gold leaf',0,.84,.28,'metal'),('Jade roof tile',0,.18,.237,'glaze'),('Lattice screens',1.17,0,.63,'window'),('Paper lanterns',2.56,0,.71,'cloth')]
  sel[(k==18)&(tint[:,0]>.69)]=1;sel[np.isin(k,[42,20])]=2;sel[k==43]=3;sel[k==19]=4
 else:
  recipes=[('Water • current',.23,.042,.225,'fall'),('Spray',.61,.021,.32,'foam'),('Basalt and moss',0,.08,.574,'rock')]
  sel[k==41]=1;sel[k==44]=2
 for r in recipes:m.materials.append(make_shader(*r))
 m.polygons.foreach_set('material_index',sel[i[:,0]].copy())
 print(name,len(v),len(i),flush=True)
S['Final']='Opal-4K.mp4 | final colour, atmosphere, water and lighting in Opal/render.py'
S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=100
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'Opal.blend'))
print(S.frame_end,S.render.fps,len(S.timeline_markers),S.sequence_editor.strips[0].sound.packed_file is not None,flush=True)

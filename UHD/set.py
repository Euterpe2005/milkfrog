import bpy as b,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache';S=b.context.scene;O=b.data.objects
S.frame_set(1)
for o in list(O):
 if (o.users_collection and o.users_collection[0].name.startswith('02') and o.name not in ['Palace of the tides','A thousand windows','The endless crossing']) or o.name in ['Blossom trees','Velvet moss'] or o.name.startswith('Cherry blossom'):
  O.remove(o,do_unlink=True)
land=b.data.collections.new('07   /   Heavenly gorge');S.collection.children.link(land)
for filename,name in [('range','Karst and granite'),('cedars','Mountain forest'),('vault','Cavern strata'),('water','Cloudfall'),('brush','Understory'),('joinery','Lattice and balustrades')]:
 a=np.load(C/(filename+'.npz'));v=a['v'];i=a['idx'];m=b.data.meshes.new(name);o=O.new(name,m);land.objects.link(o)
 if filename=='cedars':
  i=i[(v[i[:,0],1]>6)|(v[i[:,0],4]<.055)]
 m.vertices.add(len(v));m.vertices.foreach_set('co',v[:,:3].copy().ravel())
 m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel());m.polygons.add(len(i))
 m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'))
 m.update(calc_edges=True)
 attr=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 col=v[:,3:6].copy()
 if filename=='water':col[:]=[.55,.84,.92]
 attr.data.foreach_set('color',np.c_[col,np.ones(len(v),'f4')].ravel())
 mat=b.data.materials.new(name);mat.use_nodes=True;nt=mat.node_tree
 vs=nt.nodes.new('ShaderNodeVertexColor');vs.layer_name='Tint'
 nt.links.new(vs.outputs[0],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs[0])
 m.materials.append(mat);o['id']=int(v[0,-1])
 if filename=='water':
  uv=m.attributes.new('Flow',type='FLOAT_VECTOR',domain='POINT');uv.data.foreach_set('vector',v[:,3:6].copy().ravel())
for p in S.objects:
 if p.name.startswith('Paving'):p.location.z+=.013
for name in ('Blue basalt • grotto','Outer ravine','Cliff'):
 o=O.get(name)
 if o:
  mod=o.modifiers.new('Eroded stone','SUBSURF');mod.levels=2;mod.render_levels=2
  mod=o.modifiers.new('Fissures','DISPLACE');t=b.data.textures.new(name,'CLOUDS');t.noise_scale=.23;t.noise_depth=2;mod.texture=t;mod.strength=.21
S.world=b.data.worlds.new('Daybreak');S.world.use_nodes=True
nt=S.world.node_tree;sky=nt.nodes.new('ShaderNodeTexSky');nt.links.new(sky.outputs[0],next(n for n in nt.nodes if n.type=='BACKGROUND').inputs[0])
S.cycles.samples=24;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.38
b.context.preferences.filepaths.save_version=0
b.ops.outliner.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'RiverOfLight.blend'))
dep=b.context.evaluated_depsgraph_get()
def get(a,k,n,d='f4'):
 p=np.empty((len(a),n),d);a.foreach_get(k,p.ravel());return p
batches={key:[[],[],0] for key in ('cave','wild','door','gate')}
for o in list(S.objects):
 if o.type not in ['MESH','CURVE'] or o.hide_render:continue
 c=o.users_collection[0].name[:2];n=o.name.split('.')[0]
 if c in ['01','06']:continue
 key='wild' if c=='02' or c=='07' and n not in ['Cavern strata','Understory'] else 'door' if o.parent and o.parent.name.startswith('Push') else 'gate' if c=='04' and n!='Outer ravine' else 'cave'
 code=o.get('id',5)
 if c=='02':code=14 if n=='A thousand windows' else 13
 if n in ('Wildflowers','Meadow','Tendrils','Lichen'):code=11
 if n in ('Cliff path','Paving'):code=6
 if n=='Glowcaps':code=15
 if c=='04':
  if n in ['Splintered oak','Season crack','Grain']:code=7
  elif n in ['Amber lamp','Sunstone']:code=9
  elif n in ['Jamb','Capital','Voussoir']:code=16
  elif n not in ['Outer ravine','Lichen']:code=8
 e=o.evaluated_get(dep);m=e.to_mesh();m.calc_loop_triangles()
 if not len(m.vertices):e.to_mesh_clear();continue
 M=np.array(e.matrix_world,np.float32);p=get(m.vertices,'co',3)@M[:3,:3].T+M[:3,3]
 normal=get(m.vertices,'normal',3)@np.linalg.inv(M[:3,:3])
 a=m.color_attributes.get('Tint')
 col=get(a.data,'color',4)[:,:3] if a and a.domain=='POINT' else np.tile(o.active_material.diffuse_color[:3],(len(p),1))
 if code==12:col=get(m.attributes['Flow'].data,'vector',3)
 if code==7 and n=='Splintered oak':col=col*1.65
 v,ix,count=batches[key]
 v.append(np.c_[p,normal,col,np.full(len(p),code)].astype('f4'))
 ix.append(get(m.loop_triangles,'vertices',3,'i4')+count);batches[key][-1]+=len(p)
 e.to_mesh_clear()
for k,(v,ix,count) in batches.items():
 print(k,count,flush=True);np.savez(C/(k+'.npz'),v=np.vstack(v),idx=np.vstack(ix))

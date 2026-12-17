unit=2.4/825
"""Extract an independent, neutral character rig and render its model sheet."""
import bpy as b, math
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent.parent
s=b.context.scene
s.frame_set(1)
if s.sequence_editor:s.sequence_editor_clear()
s.timeline_markers.clear()
master=next(c for c in s.collection.children if c.name.startswith('01 '))
for c in list(s.collection.children):
 if c!=master:
  for o in list(c.objects):b.data.objects.remove(o,do_unlink=True)
  b.data.collections.remove(c)
for o in master.objects:
 o.animation_data_clear()
 if o.type=='MESH' and o.data.shape_keys:
  o.data.shape_keys.animation_data_clear()
  for k in o.data.shape_keys.key_blocks:k.value=0
 if o.name.startswith('Blink'):o.scale=(1,1,1)
for n in ['Walk path','Expression']:
 o=b.data.objects[n]
 o.rotation_euler=(0,0,0)
 if n=='Walk path':o.location=(0,0,0)
rig=b.data.objects['Mallow | Pose']
for pb in rig.pose.bones:pb.matrix_basis.identity()
b.context.view_layer.update()
from mathutils import Matrix
head=b.data.objects['Expression']
look=rig.pose.bones['Look']
head.parent=rig;head.parent_type='BONE';head.parent_bone=look.name
head.matrix_parent_inverse=(rig.matrix_world@look.matrix@Matrix.Translation((0,look.length,0))).inverted()
b.context.view_layer.update()
rig.show_in_front=True;rig.data.display_type='STICK'
b.ops.outliner.orphans_purge(do_recursive=True)
stage=b.data.collections.new('Studio');s.collection.children.link(stage)
def make(n,data,loc,target=None):
 o=b.data.objects.new(n,data);stage.objects.link(o);o.location=loc
 if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
cam=make('Portrait',b.data.cameras.new('Portrait'),(0,8,1.65),(0,0,1.23));s.camera=cam
s.view_settings.view_transform='Khronos PBR Neutral'
s.view_settings.look='None'
cam.data.type='ORTHO';cam.data.ortho_scale=2.94
for name,p,power,r,col in [('Key',(2.2,3.6,5),193,3.4,(1,.91,.79)),('Fill',(-3,2.5,3),147,4,(.83,.93,1)),('Rim',(-1.7,-2,4.9),190,3.2,(1,.88,.65))]:
 l=make(name,b.data.lights.new(name,'AREA'),p,(0,0,1.3));l.data.energy=power;l.data.shape='DISK';l.data.size=r;l.data.color=col
b.ops.mesh.primitive_plane_add(size=800,location=(0,0,.006))
floor=b.context.object
for c in list(floor.users_collection):c.objects.unlink(floor)
stage.objects.link(floor)
m=b.data.materials.new('Warm porcelain');m.use_nodes=True
a=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED');a.inputs[0].default_value=(.96,.95,.92,1);a.inputs['Emission Color'].default_value=(.94,.93,.87,1);a.inputs['Emission Strength'].default_value=.82
floor.data.materials.append(m)
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.31,.35,.42,1)
s.render.use_sequencer=False;s.render.resolution_percentage=100;s.render.resolution_x=1080;s.render.resolution_y=1080;s.frame_end=120;s.render.filepath='//preview/Character.png'
b.ops.object.select_all(action='DESELECT')
rig.select_set(True);b.context.view_layer.objects.active=rig
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.camera=cam
  a.spaces.active.region_3d.view_perspective='CAMERA'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Milkfrog.blend'))
for x,angle in [(401*unit,-math.pi/2),(-486*unit,math.pi)]:
 o=make('Profile',None,(x,0,0));o.instance_type='COLLECTION';o.instance_collection=master;o.rotation_euler.z=angle
s.render.resolution_x=1453;s.render.resolution_y=1080;cam.data.ortho_scale=1453*unit
cam.location=(-45.5*unit,8,448*unit);cam.rotation_euler=(math.pi/2,0,math.pi)
floor.hide_render=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(1,1,1,1)
t=s.world.node_tree
la=t.nodes.new('ShaderNodeLightPath')
sum1=t.nodes.new('ShaderNodeMath');sum1.operation='ADD';sum1.inputs[1].default_value=.43
t.links.new(la.outputs['Is Camera Ray'],sum1.inputs[0]);t.links.new(sum1.outputs[0],t.nodes.get('Background').inputs[1])
s.render.filepath=str(D/'preview'/'Milkfrog-Views.png')
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.samples=24;s.cycles.device='GPU'
b.ops.render.render(write_still=True)

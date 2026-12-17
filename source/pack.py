"""Pack the soundtrack and set up an editable camera timeline."""
from pathlib import Path
import bpy as b
D=Path(__file__).resolve().parent.parent
s=b.context.scene
seq=s.sequence_editor_create()
for a in list(seq.strips):
 if a.name=='Beyond | score and effects':seq.strips.remove(a)
sound=seq.strips.new_sound('Beyond | score and effects',str(D/'Beyond.wav'),1,1)
sound.sound.pack()
sound.sound.filepath='//Beyond.wav'
s.sync_mode='AUDIO_SYNC'
s.render.filepath='//frames/'
s.render.use_sequencer=False
s.frame_set(1)
b.context.preferences.filepaths.save_version=0
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.region_3d.view_perspective='CAMERA'
   sp.overlay.show_overlays=False
   sp.shading.color_type='VERTEX'
   sp.shading.light='STUDIO'
   sp.shading.show_cavity=True
   sp.shading.cavity_type='WORLD'
   sp.clip_end=500
for m in b.data.materials:
 if not m.use_nodes:continue
 for node in m.node_tree.nodes:
  if node.type=='BSDF_PRINCIPLED' and not node.inputs['Base Color'].is_linked:
   m.diffuse_color=node.inputs['Base Color'].default_value
# Mirror solid material colours to the Workbench preview.
for obj in b.data.objects:
 if obj.type!='MESH':continue
 me=obj.data
 if not obj.active_material or me.color_attributes or not len(me.vertices):continue
 a=me.color_attributes.new(name='Display',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',list(obj.active_material.diffuse_color)*len(me.vertices))
b.ops.wm.save_as_mainfile(filepath=str(D/'Beyond.blend'))
print('PACKED',bool(sound.sound.packed_file),len(s.objects),s.frame_end)

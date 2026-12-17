import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parent.parent
s=b.context.scene
assert s.frame_end==432 and s.render.fps==24
assert s.sequence_editor.strips[0].sound.packed_file
print("Camera cuts:")
for f in [1,109,152,232,341,432]:
 s.frame_set(f)
 print(f,s.camera.name,tuple(round(v,2) for v in s.camera.location))
print('Keyed rigs:',[(o.name,len(o.data.bones)) for o in s.objects if o.type=='ARMATURE'])
print('Facial controls:',[k.name for k in b.data.objects['Smile'].data.shape_keys.key_blocks])
print('Missing assets:',[p for p in b.utils.blend_paths(absolute=True,packed=False) if not Path(p).exists()])
s.frame_set(432)
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='VERTEX'
s.render.resolution_percentage=40;s.render.filepath=str(D/'preview'/'Workbench2.png')
b.ops.render.render(write_still=True)

import bpy as b
from pathlib import Path
s=b.context.scene
print("CAMERAS", [(m.frame,m.camera.name) for m in s.timeline_markers])
assert s.sequence_editor.strips[0].sound.packed_file is not None
assert s.frame_end==432 and s.render.fps==24
print("FILES", [p for p in b.utils.blend_paths(absolute=True,packed=False) if not Path(p).exists()])
for f in (1,134,341,365,373,379,399,432):
 s.frame_set(f)
 o=b.data.objects['Laugh • cavity'];arm=b.data.objects['Mallow • continuous skin']
 assert o.hide_render==(f<341)
 print(f,s.camera.name,round(arm.data.shape_keys.key_blocks['Hold belly'].value,2),o.hide_render)
print('VALID')

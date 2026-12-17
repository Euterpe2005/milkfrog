import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parent.parent
s=b.context.scene
s.frame_set(1)
s.frame_end=340
s.frame_preview_end=340
for marker in list(s.timeline_markers):
 if marker.frame>340:
  cam=marker.camera
  s.timeline_markers.remove(marker)
  if cam:b.data.objects.remove(cam,do_unlink=True)
for action in list(b.data.actions):
 for layer in action.layers:
  for strip in layer.strips:
   for cb in strip.channelbags:
    for fc in cb.fcurves:
     keys=fc.keyframe_points
     while len(keys) and keys[-1].co.x>340:keys.remove(keys[-1],fast=True)
     fc.update()
for n in ['Smile','Tongue']:
 k=b.data.objects[n].data.shape_keys.key_blocks['Delight']
 k.value=0
seq=s.sequence_editor_create()
for st in list(seq.strips):seq.strips.remove(st)
track=seq.strips.new_sound('Cloud Sea • music and ambience',str(D/'CloudSea.wav'),1,1)
track.sound.pack()
track.sound.filepath='//CloudSea.wav'
s.render.filepath='//final_frames/'
b.ops.outliner.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(D/'CloudSea.blend'))
b.ops.wm.open_mainfile(filepath=str(D/'CloudSea.blend'))
s=b.context.scene
assert s.frame_end==340 and len(s.timeline_markers)==4
assert s.sequence_editor.strips[0].sound.packed_file
for f in [1,110,154,230,340]:
 s.frame_set(f)
 print(f,s.camera.name)
 assert b.data.objects['Smile'].data.shape_keys.key_blocks['Delight'].value==0
print('Final camera',s.camera.name,'Audio',s.sequence_editor.strips[0].sound.filepath)
print('Missing assets', [x for x in b.utils.blend_paths(absolute=True,packed=False) if not Path(x).exists()])

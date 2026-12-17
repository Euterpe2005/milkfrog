import bpy as b
import numpy as np
from pathlib import Path
S=b.context.scene
D=Path(__file__).resolve().parent
a=np.load(D/'cache'/'camera.npy')
print('Frames',S.frame_end,'FPS',S.render.fps,'Resolution',S.render.resolution_x,S.render.resolution_y)
assert S.frame_end==864 and S.render.fps==48
for i in [1,113,217,265,303,389,463,556,680,681,745,864]:
 S.frame_set(i)
 dep=b.context.evaluated_depsgraph_get()
 m=np.array(S.camera.calc_matrix_camera(dep,x=3840,y=2160)@S.camera.matrix_world.inverted())
 err=np.abs(a[i-1,:16]-m.ravel()).max()
 print(i,S.camera.name,round(S.camera.data.lens,2),err)
 assert err<1e-4
 assert b.data.objects['Smile'].data.shape_keys.key_blocks['Delight'].value==0
assert S.sequence_editor.strips[0].sound.packed_file
print('Audio:',S.sequence_editor.strips[0].frame_final_duration)
print('Missing', [x for x in b.utils.blend_paths(absolute=True,packed=False) if not Path(x).exists()])

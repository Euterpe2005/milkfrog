import bpy as b,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
c=b.context.scene;O=b.data.objects
info=np.load(D/'cache'/'camera.npy')
assert c.render.fps==48 and c.frame_end==1824
assert len(c.timeline_markers)==8
print('Objects',len(O),'mesh vertices',sum(len(o.data.vertices) for o in O if o.type=='MESH'))
print('Audio duration',c.sequence_editor.strips[0].frame_final_duration,'packed',bool(c.sequence_editor.strips[0].sound.packed_file))
print('Missing assets',[x for x in b.utils.blend_paths(absolute=True,packed=False) if not Path(x).exists()])
for j in (49,313,400,406,491,558,737,738,980,981,1148,1344,1345,1581,1609,1677,1824):
 c.frame_set(j)
 cam=c.camera
 M=np.array(cam.calc_matrix_camera(b.context.evaluated_depsgraph_get(),x=3840,y=2160)@cam.matrix_world.inverted())
 err=np.abs(M.ravel()-info[j-1,:16]).max()
 print(j,cam.name,round(float(err),6),flush=True)
 assert err<.0002
 assert O['Smile'].data.shape_keys.key_blocks['Delight'].value==0.
print('Valid')

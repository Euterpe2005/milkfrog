from pathlib import Path
import bpy as b,numpy as np
D=Path(__file__).resolve().parent
S=b.context.scene
a=np.load(D/'cache'/'camera.npy')
S.frame_set(470)
cam=S.camera
for l in cam.data.animation_data.action.layers:
 for st in l.strips:
  for cb in st.channelbags:
   for fc in cb.fcurves:
    if fc.data_path!='lens':continue
    for k in fc.keyframe_points:
     q=min(1,max(0,(k.co.x-463)/164));s=1-.131*q*q*(3-2*q)
     k.co.y*=s
    fc.update()
for i in range(463,681):
 S.frame_set(i)
 dep=b.context.evaluated_depsgraph_get()
 a[i-1,:16]=np.array(cam.calc_matrix_camera(dep,x=3840,y=2160)@cam.matrix_world.inverted()).ravel()
np.save(D/'cache'/'camera.npy',a)
S.frame_set(1)
S['Master']='RiverOfLight-4K.mp4 | Blender rig and geometry / custom GLSL film shading in UHD'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'RiverOfLight.blend'))
print(S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y,[(m.frame,m.name) for m in S.timeline_markers])
print('audio packed',S.sequence_editor.strips[0].sound.packed_file is not None)
print('last lens',cam.data.lens)

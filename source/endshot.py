from pathlib import Path
import bpy as b, sys
D=Path(__file__).resolve().parent.parent
s=b.context.scene;R=s.render
assert s.frame_end==462 and s.render.fps==24
assert s.sequence_editor.strips[0].sound.packed_file
assert b.data.images['Laugh | expression'].packed_file
if int(sys.argv[-2])==341:
 # Keep fingertips within the palm silhouette until the hands settle.
 finger_objects=sorted([o for o in b.data.objects if o.name.startswith('Fingers')],key=lambda o:o.name)
 assert len(finger_objects)==12
 s.frame_set(364)
 poses=[(o.location.copy(),o.scale.copy()) for o in finger_objects]
 for i,(o,(loc,scale)) in enumerate(zip(finger_objects,poses)):
  sign=1 if loc.x>0 else -1
  for f,t in [(358,0),(359,0),(360,.12),(361,.52),(362,.91),(363,1)]:
   o.location=loc*t+(1-t)*type(loc)((sign*.188,.645,1.237))
   o.scale=scale*(.001+.999*t)
   for path in ['location','scale']:o.keyframe_insert(data_path=path,frame=f)
 s.frame_set(1)
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D/'CloudDoor.blend'))
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.samples=7
R.use_persistent_data=True;R.resolution_percentage=100
R.image_settings.file_format='PNG';R.image_settings.compression=13
(D/'final_frames').mkdir(exist_ok=True)
start,end=map(int,sys.argv[-2:])
for f in range(start,end+1):
 out=D/'final_frames'/('%04d.png'%f)
 if out.exists():continue
 s.frame_set(f);R.filepath=str(out);b.ops.render.render(write_still=True)

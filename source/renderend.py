from pathlib import Path
import bpy as b,shutil
D=Path(__file__).resolve().parent.parent
s=b.context.scene;R=s.render
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.samples=7
R.use_persistent_data=True;R.resolution_percentage=100
R.image_settings.file_format='PNG';R.image_settings.compression=12
(D/'frames2').mkdir(exist_ok=True)
for f in range(341,433):
 out=D/'frames2'/('%04d.png'%f)
 if out.exists():raise RuntimeError('Frame already rendered '+str(f))
 if 265<=f<=340:
  shutil.copyfile(D/'frames'/out.name,out);continue
 s.frame_set(f);R.filepath=str(out);b.ops.render.render(write_still=True)

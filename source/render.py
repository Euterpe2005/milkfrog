R.resolution_x=1920;R.resolution_y=1080;C.samples=10
active(body)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL'
R.image_settings.file_format='PNG'
S.frame_set(1)
if 'save' in sys.argv:
 b.ops.wm.save_as_mainfile(filepath=str(D/'Beyond.blend'))
if 'test' in sys.argv:
 R.resolution_percentage=55;C.samples=5
 for k in sys.argv[sys.argv.index('test')+1:]:
  S.frame_set(int(k));R.filepath=str(D/'preview'/(k+'.png'));b.ops.render.render(write_still=True)

if 'full' in sys.argv:
 R.resolution_percentage=100;R.resolution_x=1920;R.resolution_y=1080
 R.image_settings.file_format='PNG'; R.image_settings.compression=16
 C.samples=9
 for f in range(1,433):
  out=D/'frames'/('%04d.png'%f)
  if out.exists():continue
  S.frame_set(f);R.filepath=str(out)
  b.ops.render.render(write_still=True)

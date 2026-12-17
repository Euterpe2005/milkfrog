R.resolution_x=1920;R.resolution_y=1080;C.samples=8
active(body)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL'
S.frame_set(1)
if 'save' in sys.argv:
 exec(compile((D/'source'/'pack2.py').read_text(encoding='utf-8-sig'),'pack2.py','exec'),dict(__file__=__file__))
R.filepath='//frames2/'
R.image_settings.file_format='PNG';R.image_settings.compression=10
if 'save' in sys.argv:
 b.ops.wm.save_as_mainfile(filepath=str(D/'Milkfrog_Film.blend'))
if 'test' in sys.argv:
 R.resolution_percentage=44;C.samples=5
 for k in sys.argv[sys.argv.index('test')+1:]:
  S.frame_set(int(k));R.filepath=str(D/'preview'/('v2-'+k+'.png'));b.ops.render.render(write_still=True)

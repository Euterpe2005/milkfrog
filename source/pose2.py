import bpy as b
from pathlib import Path
from math import *
D=Path(__file__).resolve().parent.parent
s=b.context.scene; rig=b.data.objects['Mallow | Pose']
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def reach(f):return sm((f-111)/24)-sm((f-151)/24)
arm=rig.pose.bones['Reach1']
for f in range(111,176):
 s.frame_set(f)
 arm.rotation_euler.x-=.23*reach(f)
 arm.location.x=.096*reach(f)
 arm.keyframe_insert(data_path='rotation_euler',frame=f)
 arm.keyframe_insert(data_path='location',frame=f)
for name,off in [('Smile',.0015),('Tongue',.0023)]:
 mouth=b.data.objects[name]
 for sk in mouth.data.shape_keys.key_blocks:
  for v in sk.data:v.co.y+=.055
 mod=mouth.modifiers.new('Follow soft muzzle','SHRINKWRAP');mod.wrap_method='PROJECT';mod.use_project_y=True;mod.use_negative_direction=True;mod.use_positive_direction=False;mod.target=b.data.objects['Mallow • continuous skin'];mod.offset=off
s.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Milkfrog_Final.blend'))
s.render.resolution_percentage=44;s.cycles.samples=5
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
for f in [130,136,144,151,367,376,381,395,432]:
 s.frame_set(f);s.render.filepath=str(D/'preview'/('q'+str(f)+'.png'));b.ops.render.render(write_still=True)

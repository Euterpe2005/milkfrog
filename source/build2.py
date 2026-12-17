import bpy as b, bmesh, os, sys, random, math, time
import numpy as np
from math import *
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
D=Path(__file__).resolve().parent.parent
os.chdir(D)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
R=S.render
R.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX'
p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
C=S.cycles
C.device='GPU'; C.samples=8; C.use_denoising=True; C.denoiser='OPTIX'
C.max_bounces=2; C.diffuse_bounces=1; C.glossy_bounces=1; C.use_adaptive_sampling=False
C.sample_clamp_indirect=1.5; C.use_light_tree=True
R.use_persistent_data=True; R.fps=24
R.resolution_x=1600; R.resolution_y=900;R.resolution_percentage=100
S.frame_end=432
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('Twilight'); S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.08,.115,.19,1)
R.image_settings.file_format='PNG'
R.image_settings.color_mode='RGB'
R.filepath='//frames/'
b.context.preferences.filepaths.save_version=0
random.seed(512)
u=random.uniform; pick=random.choice
def cl(x):return max(0,min(1,x))
def sm(x):x=cl(x);return x*x*(3-2*x)
def ease(f,a,z):return sm((f-a)/(z-a))
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mix(a,c,t):return tuple(x*(1-t)+y*t for x,y in zip(a,c))
def coll(name):
 global L
 L=b.data.collections.new(name);S.collection.children.link(L)
def mesh(n,v,f,m=None,par=None,smooth=False):
 q=b.data.meshes.new(n);q.from_pydata(v,[],f);q.update()
 o=obj(n,q,par=par)
 if m:q.materials.append(m)
 if smooth:q.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 return o
def obj(n,data=None,loc=(0,0,0),par=None):
 if isinstance(data,tuple):par,loc,data=loc if isinstance(loc,b.types.Object) else par,data,None
 o=b.data.objects.new(n,data);L.objects.link(o);o.location=loc
 if par:o.parent=par
 if data==None:o.empty_display_size=.14
 return o
def key(o,a,f,val):
 setattr(o,a,val);o.keyframe_insert(data_path=a,frame=f)
def mat(n,h,e=0,met=0,rough=.68,noise=None):
 m=b.data.materials.new(n);m.use_nodes=True;t=m.node_tree;N=t.nodes.new;link=t.links.new
 sh=t.nodes.get('Principled BSDF')
 sh.inputs['Roughness'].default_value=rough;sh.inputs['Metallic'].default_value=met
 sh.inputs['Specular IOR Level'].default_value=.22
 if h:
  rgb=(*color(h),1)
  m.diffuse_color=rgb;sh.inputs['Base Color'].default_value=rgb;sh.inputs['Emission Color'].default_value=rgb
 if not h or noise:
  if noise:
   sc,contrast,relief=noise
   tex=N('ShaderNodeTexCoord');tex.location=(-1120,0)
   vec=N('ShaderNodeVectorMath');vec.operation='MULTIPLY'; vec.inputs[1].default_value=sc;vec.location=(-900,0)
   link(tex.outputs['Object'],vec.inputs[0])
   no=N('ShaderNodeTexNoise');no.location=(-710,0);no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=4
   link(vec.outputs[0],no.inputs[0])
   ramp=N('ShaderNodeValToRGB');ramp.location=(-450,200)
   for el,pos,mult in zip(ramp.color_ramp.elements,[.27,.72],[1-contrast,1+contrast]):
    el.position=pos;el.color=(*[x*mult for x in rgb[:3]],1)
   link(no.outputs['Fac'],ramp.inputs[0]);out=ramp.outputs[0]
   if relief:
    bump=N('ShaderNodeBump');bump.location=(-340,-160);bump.inputs['Strength'].default_value=.45;bump.inputs['Distance'].default_value=relief
    link(no.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],sh.inputs['Normal'])
  else:
   a=N('ShaderNodeVertexColor');a.layer_name='Tint';a.location=(-350,100);out=a.outputs[0]
  link(out,sh.inputs['Base Color']);link(out,sh.inputs['Emission Color'])
 sh.inputs['Emission Strength'].default_value=e
 if e:m.cycles.emission_sampling='NONE'
 return m
def tint(o,cols):
 a=o.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',np.asarray([(*c,1) for c in cols],dtype='f').ravel())
def bevel(o,w,seg=2):
 mod=o.modifiers.new('Worn edges','BEVEL');mod.width=w;mod.segments=seg;mod.harden_normals=True
 return o
def ball(n,p,r,m,par=None,seg=24):
 bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1)
 q=b.data.meshes.new(n);bm.to_mesh(q);bm.free()
 o=obj(n,q,p,par);o.scale=r;q.materials.append(m)
 for a in q.polygons:a.use_smooth=True
 return o
def box(n,p,h,m,par=None,w=0,rot=(0,0,0)):
 x,y,z=[i/2 for i in h]
 o=mesh(n,[(i,j,k) for k in [-z,z] for i,j in [(-x,-y),(x,-y),(x,y),(-x,y)]],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,par)
 o.location=p;o.rotation_euler=rot
 if w:bevel(o,w)
 return o
def tube(n,pts,r,m,par=None,closed=False,res=2):
 q=b.data.curves.new(n,'CURVE');q.dimensions='3D';q.bevel_depth=r;q.bevel_resolution=res;q.use_fill_caps=True
 sp=q.splines.new('POLY');sp.points.add(len(pts)-1)
 for a,pt in zip(sp.points,pts):a.co=(*pt[:3],1);a.radius=pt[3] if len(pt)>3 else 1
 sp.use_cyclic_u=closed;q.materials.append(m)
 return obj(n,q,par=par)
def ring(n,p,r,w,m,par=None,tilt=0):
 x,y,z=p
 return tube(n,[(x+r*cos(a),y+r*sin(a)*sin(tilt),z+r*sin(a)*cos(tilt)) for a in np.arange(96)*tau/96],w,m,par,True)
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,p,h,power,r,target=None,typ='AREA'):
 q=b.data.lights.new(n,typ if target else 'POINT');q.color=color(h);q.energy=power
 o=obj(n,q,p)
 if target:
  aim(o,target)
  if typ=='SUN':q.angle=r
  else:q.shape='DISK';q.size=r
 else:q.shadow_soft_size=r
 return o
def loft(n,profile,m,par=None,N=48):
 v=[];f=[]
 for z,x,y,A,B in profile:
  for i in range(N):
   a=tau*i/N;v.append((x+A*cos(a),y+B*sin(a),z))
 for j in range(len(profile)-1):
  for i in range(N):
   a=j*N+i;c=j*N+(i+1)%N;f.append((a,c,c+N,a+N))
 f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 return mesh(n,v,f,m,par,True)
def sub(o,l=2):
 a=o.modifiers.new('Silhouette','SUBSURF');a.levels=l;a.render_levels=l
 return o
def active(o):
 b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def run(name):exec(compile((D/'source'/name).read_text(encoding='utf-8-sig'),name,'exec'),globals())
run('hero2.py')
if 'sheet' in sys.argv:run('character2.py')
else:
 run('world.py');run('cave.py');run('shots.py');run('render2.py')

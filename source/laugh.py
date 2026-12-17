import bpy as b, os, sys, numpy as np
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path
D=Path(__file__).resolve().parent.parent
s=b.context.scene;R=s.render;O=b.data.objects
H=O['Expression'];face=O['Eyes and smile'];body=O['Mallow • continuous skin'];rig=O['Mallow | Pose'];root=O['Walk path']
s.frame_set(341);cam=s.camera
def key(o,a,f,v):
 setattr(o,a,v);o.keyframe_insert(data_path=a,frame=f)
def sm(x):x=min(1,max(0,x));return x*x*(3-2*x)
def interp(f,points):
 return points[0][1]+sum((b-a)*sm((f-u)/(v-u)) for (u,a),(v,b) in zip(points,points[1:]))
def gate(o,start):
 key(o,'hide_render',start-1,True);key(o,'hide_render',start,False)
 key(o,'hide_viewport',start-1,True);key(o,'hide_viewport',start,False)
def shader(n,c,e):
 m=b.data.materials.new(n);m.use_nodes=True;sh=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
 for nm in ['Base Color','Emission Color']:sh.inputs[nm].default_value=(*c,1)
 sh.inputs['Emission Strength'].default_value=e;sh.inputs['Specular IOR Level'].default_value=.04
 m.diffuse_color=(*c,1)
 return m
milk=shader('Porcelain ivory',(1,.94,.8),.52);lip=shader('Laughter • velvet',(.018,.006,.008),.12)
hand=shader('Walnut tips',(.088,.045,.018),.14)
def project(n,v,f,m,off,par=face):
 q=b.data.meshes.new(n);q.from_pydata(v,[],f);q.update()
 o=b.data.objects.new(n,q);body.users_collection[0].objects.link(o);o.parent=par;q.materials.append(m)
 for a in q.polygons:a.use_smooth=True
 mod=o.modifiers.new('Surface','SHRINKWRAP');mod.target=body;mod.wrap_method='PROJECT'
 mod.use_project_y=True;mod.use_negative_direction=True;mod.use_positive_direction=False;mod.offset=off
 return o
# Bend both arms around the abdomen. Parallel cross sections follow an elbow arc.
base=body.shape_key_add(name='Neutral')
hug=body.shape_key_add(name='Hold belly')
swing=body.shape_key_add(name='Fold elbows')
armidx={body.vertex_groups[n].index for n in ['Reach1','Reach-1']}
guide=[(1.74,.354,.003,.35,.01),(1.61,.45,-.01,.456,.045),(1.50,.51,-.018,.544,.104),(1.38,.572,-.009,.591,.233),(1.30,.598,.018,.58,.342),(1.22,.602,.069,.498,.455),(1.12,.602,.102,.373,.555),(.985,.602,.151,.231,.62),(.916,.595,.16,.167,.644),(.84,.577,.165,.11,.658),(.76,.548,.165,.066,.661)]
# Target centre line X,Y,Z
zz=[1.74,1.61,1.49,1.39,1.31,1.288,1.277,1.268,1.259,1.256,1.254]
a=np.asarray([[g[0],g[1],g[2],g[3],g[4],zz[i]] for i,g in enumerate(guide)][::-1])
def pt(z):return np.array([np.interp(z,a[:,0],a[:,i]) for i in range(1,6)])
cache={}
for v in body.data.vertices:
 w=sum(g.weight for g in v.groups if g.group in armidx)
 if w<.0001:continue
 x,y,z=v.co;sg=1 if x>0 else -1;x=abs(x);j=round(z,3)
 if j not in cache:
  X,Y,tx,ty,tz=pt(j);tangent=V((pt(j-.05)-pt(j+.05))[2:]).normalized()
  rot=V((0,0,-1)).rotation_difference(tangent)
  cache[j]=(X,Y,V((tx,ty,tz)),rot)
 X,Y,center,rot=cache[j]
 q=center+rot@V(((x-X)*(1+.13*sm((1.32-z)/.19)),(y-Y)*.996,0))
 q.x*=sg
 hug.data[v.index].co=v.co.lerp(q,w)
 swing.data[v.index].co=v.co+V((sg*.104,.269,.007))*w*sm((1.49-z)/.5)
# Curved smiling eyelids
lids=[]
for sign in [-1,1]:
 vv=[];ff=[]
 for j in range(2):
  for i in range(41):
   t=i/20-1
   vv.append((sign*.142+t*.064,.53,2.223+.038*(1-t*t)-.009*t*sign+(.009 if j else -.009)*(1-t*t)**.46))
 for i in range(40):ff.append((i,i+41,i+42,i+1))
 o=project('Crescent',vv,ff,lip,.005)
 gate(o,367);lids.append(o)
# Build a widening laugh, with separate curved upper and lower teeth
for name in ['Smile','Tongue']:
 o=O[name];key(o,'hide_render',340,False);key(o,'hide_render',341,True)
 key(o,'hide_viewport',340,False);key(o,'hide_viewport',341,True)
def mouth(kind,w):
 vv=[]
 for j in range(8):
  for i in range(81):
   t=i/40-1
   if kind=='upper':t*=.895
   if kind=='lower':t*=.714
   x=t*(.037+.132*sm(w*1.56))
   h=(max(0,1-t*t))**(.58+.24*w)
   top=2.095+.022*h+.014*w+.005*t*t
   bottom=top-(.045+.17*w)*h-.023*(1-w)*t*t*h
   if kind=='upper':
    a0=top-.004
    b0=a0-w*(.025+.004*cos(t*8*pi))*h
   elif kind=='lower':
    b0=bottom+.009
    a0=b0+w*(.013+.003*cos(t*7*pi))*h
   else:a0,b0=top,bottom
   vv.append((x,.55,b0+(a0-b0)*j/7))
 return vv
keys=[]
for kind in ['cavity','upper','lower']:
 vv=mouth(kind,0)
 ff=[(i,i+81,i+82,i+1) for i in range(7*81) if i%81!=80]
 o=project('Laugh • '+kind,vv,ff,lip if kind=='cavity' else milk,.002 if kind=='cavity' else .0045)
 gate(o,341 if kind=='cavity' else 359)
 o.shape_key_add(name='Gasp')
 for j,w in enumerate([.31,.59,1.0]):
  k=o.shape_key_add(name=['Grin','Chuckling','Belly laugh'][j]);keys.append((k,j))
  for v,p in zip(k.data,mouth(kind,w)):v.co=p
# Additional dark fingers are curled over the cream patch.
for sg in [-1,1]:
 for i in range(4):
  b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12)
  o=b.context.object;o.name='Curled fingers';o.parent=root
  o.location=(sg*(.104+abs(i-1.4)*.009),.664-abs(i-1.2)*.005,1.207+.036*i)
  o.rotation_euler=(0,sg*(i-1.4)*.079,-sg*.13);o.data.materials.append(hand)
  for p in o.data.polygons:p.use_smooth=True
  gate(o,369)
  for f,amount in [(369,.02),(373,1)]:key(o,'scale',f,(.079*amount,.03*amount,.023*amount))
eyes=[o for o in O if o.name.startswith('Blink')]
for f in range(341,433):
 t=(f-341)/91
 hold=sm((f-351)/21)
 key(hug,'value',f,hold)
 key(swing,'value',f,sin(pi*hold))
 for k in ['Reach1','Reach-1']:
  key(rig.pose.bones[k],'rotation_euler',f,(0,0,0))
 back=interp(f,[(341,0),(355,-.018),(365,-.115),(377,.21),(382,.185),(387,.214),(399,-.353),(404,-.34),(409,-.367),(418,.10),(423,.135),(432,-.085)])
 roll=.062*sin((f-356)*.157)*hold
 rot=Euler((back,roll,-.09+.195*sin(t*pi)))
 key(root,'rotation_euler',f,rot)
 key(root,'location',f,V((0,4.23,1.02+.024*hold*sin(f*1.26)))-rot.to_matrix()@V((0,0,1.02)))
 r=(.093*(1-hold)+.38*back+.036*hold*sin(f*.91),-.6*roll,-.044+.052*sin(t*8))
 key(H,'rotation_euler',f,r)
 basis=rig.data.bones['Look'].matrix_local.to_3x3()
 key(rig.pose.bones['Look'],'rotation_euler',f,(basis.transposed()@Euler(r).to_matrix()@basis).to_euler())
 blink=interp(f,[(341,1),(363,1),(367,0),(373,0),(376,1),(389,1),(393,0),(413,0),(417,1),(423,1),(427,0),(432,0)])
 for o in eyes:key(o,'scale',f,(max(.001,sm(blink*7)),max(.001,blink),max(.001,blink)))
 for o in lids:
  visible=blink<.31
  key(o,'hide_render',f,not visible);key(o,'hide_viewport',f,not visible)
 level=interp(f,[(341,0),(355,0),(363,.325),(371,.96),(374,.75),(380,1),(384,.69),(388,.92),(394,.49),(400,.96),(405,.49),(409,.93),(413,.55),(420,1),(425,.73),(429,1),(432,.73)])
 levels=[0,.31,.59,1.]
 for k,j in keys:
  lo,mid,hi=levels[j],levels[j+1],levels[min(j+2,3)]
  weight=sm((level-lo)/(mid-lo)) if level<=mid else 1-sm((level-mid)/(hi-mid))
  key(k,'value',f,weight)
 pull=sm((f-350)/23)
 loc=(-.75-1.26*t,7.98+1.47*pull,2.36+.22*pull)
 key(cam,'location',f,loc)
 target=V((0,4.37,1.966-.386*pull+.24*back))
 key(cam,'rotation_euler',f,(target-V(loc)).to_track_quat('-Z','Y').to_euler())
 key(cam.data,'lens',f,60-4*pull)
 key(cam.data.dof,'focus_distance',f,(V(loc)-V((0,4.51-back,1.94))).length)
s.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Milkfrog_Laugh.blend'))
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.samples=5;R.resolution_percentage=45
for f in [342,362,368,373,379,399,432]:
 s.frame_set(f);R.filepath=str(D/'preview'/('laugh'+str(f)+'.png'));b.ops.render.render(write_still=True)

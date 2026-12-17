import bpy as b, os, sys, numpy as np
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path
D=Path(__file__).resolve().parent.parent
s=b.context.scene;R=s.render;O=b.data.objects
H=O['Expression'];face=O['Eyes and smile'];body=O['Mallow • continuous skin'];rig=O['Mallow | Pose'];root=O['Walk path']
s.frame_set(341);cam=s.camera;s.frame_end=462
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
milk=shader('Porcelain ivory',(1,.94,.8),.52);lip=shader('Laughter • velvet',(.012,.002,.005),.13)
hand=shader('Walnut tips',(.085,.053,.03),.135)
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
guide=[(1.74,.354,.003,.35,.01),(1.61,.45,-.01,.456,.045),(1.50,.51,-.018,.544,.104),(1.38,.572,-.009,.591,.233),(1.30,.598,.018,.58,.342),(1.22,.602,.069,.498,.455),(1.12,.602,.102,.373,.555),(.985,.602,.151,.28,.595),(.916,.595,.16,.204,.637),(.84,.577,.165,.178,.651),(.76,.548,.165,.146,.659)]
# Target centre line X,Y,Z
zz=[1.74,1.61,1.49,1.435,1.378,1.318,1.277,1.245,1.234,1.225,1.209]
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
 q=center+rot@V(((x-X)*(1+.14*sm((1.32-z)/.19)),(y-Y)*1.094,0))
 q.x*=sg
 hug.data[v.index].co=v.co.lerp(q,w)
 swing.data[v.index].co=v.co+V((sg*.091,.304,.007))*w*sm((1.49-z)/.5)

# Smooth the shoulder-to-arm transition on the folded pose.
co=np.empty(len(body.data.vertices)*3,dtype='f')
hug.data.foreach_get('co',co);co=co.reshape(-1,3)
edges=np.empty(len(body.data.edges)*2,dtype=np.int32);body.data.edges.foreach_get('vertices',edges)
edges=edges.reshape(-1,2);src,dst=np.concatenate([edges,edges[:,::-1]]).T
den=np.bincount(src,minlength=len(co)).clip(1)
idx=np.where((co[:,2]>1.05)&(co[:,2]<1.82)&(abs(co[:,0])>.29))[0]
for count in range(58):
 avg=np.stack([np.bincount(src,weights=co[dst,i],minlength=len(co))/den for i in range(3)],axis=1)
 co[idx]=.18*co[idx]+.82*avg[idx]
hug.data.foreach_set('co',co.ravel())
# Frame-accurate audio and material controls
energy=np.loadtxt(D/'source'/'pulse.txt')
seq=s.sequence_editor_create()
for st in list(seq.strips):seq.strips.remove(st)
mix=seq.strips.new_sound('Original laugh and score',str(D/'Milkfrog_mix.wav'),1,1)
mix.sound.pack()
for n in ['Smile','Tongue']:
 o=O[n]
 for path in ['hide_render','hide_viewport']:
  key(o,path,350,False);key(o,path,351,True)
def show(o,f,vis):
 key(o,'hide_render',f,not vis);key(o,'hide_viewport',f,not vis)
def solid(n,v,f,m,par=face):
 q=b.data.meshes.new(n);q.from_pydata(v,[],f);q.update()
 o=b.data.objects.new(n,q);body.users_collection[0].objects.link(o);o.parent=par;q.materials.append(m)
 for a in q.polygons:a.use_smooth=True
 return o
def bulb(n,m,par=face):
 b.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=18)
 o=b.context.object;o.name=n;o.parent=par;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
# Sculpt the chin, cheeks and recessed cavity into the original skin.
count=len(body.data.vertices)
p0=np.empty(count*3,dtype=np.float32);body.data.vertices.foreach_get('co',p0);p0=p0.reshape(-1,3)
x,y,z=p0.T
def sat(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def sculpt(name,p):
 k=body.shape_key_add(name=name);k.data.foreach_set('co',np.array(p,dtype='f').ravel());return k

# Keep the skin topology smooth. The expression follows undeformed face coordinates.
p3=p0.copy()
leg=sat((.875-z)/.395);knee=np.exp(-((z-.416)/.29)**2)
p3[:,1]+=.105*knee*leg;p3[:,0]+=np.sign(x)*(.07*knee+.038)*leg
p3[:,2]+=.087*sat((.795-z)/.71)
crouch=sculpt('Bend knees',p3)
vg=body.vertex_groups.new(name='Soften shoulders')
for i in range(1,11):
 weights=sat((1.944-z)/.29)*sat((z-.86)/.28)
 ids=np.where((weights*10).round()==i)[0].tolist()
 if ids:vg.add(ids,i/10,'REPLACE')
smooth=body.modifiers.new('Continuous shoulders','SMOOTH')
smooth.vertex_group=vg.name;smooth.factor=.83;smooth.iterations=39
key(smooth,'show_render',340,False);key(smooth,'show_render',341,True)
key(smooth,'show_viewport',340,False);key(smooth,'show_viewport',341,True)
white=shader('Eye whites',(.9,.89,.84),.24)
pupil=shader('Laughing pupil',(.009,.005,.009),.15)
# A smile painted in the skin material, no overlapping model parts at the mouth.
coords=body.data.attributes.new('FaceCoord','FLOAT_VECTOR','POINT')
uv=np.stack([np.where(y>.11,x,4.),z-2.117,z*0],axis=1)
coords.data.foreach_set('vector',np.float32(uv).ravel())
ny,nx=np.mgrid[-1.24:.24:768j,-1.24:1.24:1024j]
d=-ny
border=(abs(nx)/(1.02-.315*np.maximum(0,d)**1.47))**3.2+abs((d-.49)/.49)**2.77
opacity=sat((1.04-border)/.07)
pix=np.zeros((*d.shape,4),'f');pix[:,:,3]=opacity
tone=.45+.43*d-.14*nx**2
pix[:,:,:3]=tone[:,:,None]*np.array([.036,.006,.012])
tip=((nx/.46)**2+((d-.907)/.155)**2)
pix[:,:,:3]+=sat((1-tip)/.31)[:,:,None]*np.array([.112,.009,.014])
def teethmask(a,w,h,pos,curv,edge):
 q=np.minimum(abs(nx)/w,2.)
 line=pos+curv*q*q
 tooth=((abs(nx)/w)**8+abs((d-line)/h)**4)
 cover=sat((1.18-tooth)/.23)
 seam=.28*(.5+.5*np.cos(nx*edge))**8
 return cover,((1-.35*q*q-seam-.11*((d-line)/h)**2).clip(.05,1))
for m,v in [teethmask(nx,.79,.082,.082,.054,32),teethmask(nx,.51,.069,.888,-.102,27)]:
 pix[:,:,:3]=pix[:,:,:3]*(1-m[:,:,None])+(m*v)[:,:,None]*np.array([1,.937,.847])
tex=b.data.images.new('Laugh | expression',width=1024,height=768,alpha=True,float_buffer=True)
tex.pixels.foreach_set(pix.ravel());tex.pack()
tree=body.active_material.node_tree;N=tree.nodes.new;link=tree.links.new
co=N('ShaderNodeAttribute');co.attribute_name='FaceCoord';co.location=(-1220,570)
mult=N('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.location=(-980,570)
bias=N('ShaderNodeVectorMath');bias.operation='ADD';bias.location=(-780,570)
im=N('ShaderNodeTexImage');im.image=tex;im.extension='CLIP';im.location=(-555,595)
link(co.outputs['Vector'],mult.inputs[0]);link(mult.outputs[0],bias.inputs[0]);link(bias.outputs[0],im.inputs[0])
blend=N('ShaderNodeMixRGB');blend.location=(-190,570)
sh=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
link(sh.inputs['Base Color'].links[0].from_socket,blend.inputs[1]);link(im.outputs[0],blend.inputs[2])
gain=N('ShaderNodeMath');gain.operation='MULTIPLY';gain.location=(-290,880)
link(im.outputs[1],gain.inputs[0]);link(gain.outputs[0],blend.inputs[0])
link(blend.outputs[0],sh.inputs['Base Color']);link(blend.outputs[0],sh.inputs['Emission Color'])
key(gain.inputs[1],'default_value',350,0);key(gain.inputs[1],'default_value',351,1)
# Replace blinking green eyes during the laugh with the video expression.
eyes=[o for o in O if o.name.startswith('Blink')]
arches=[];newEyes=[]
for sg in [-1,1]:
 vv=[];ff=[]
 for j in range(2):
  for i in range(49):
   t=i/24-1
   vv.append((sg*.14+t*.069,.6,2.213+.039*(1-t*t)-.005*t*sg+(.010 if j else -.010)*max(0,1-t*t)**.54))
 for i in range(48):ff.append((i,i+49,i+50,i+1))
 o=project('Smile • curved eyelid',vv,ff,lip,.007);gate(o,361);arches.append(o)
 center=next(o for o in eyes if sg*o.location.x>0).location.copy()
 for material,local,rad in [(white,(0,.006,0),(.067,.025,.056)),(pupil,(-sg*.008,.028,-.012),(.035,.014,.036)),(milk,(.006-sg*.008,.044,-.002),(.007,.004,.007))]:
  o=bulb('Laughing eye',material)
  rot=Euler((.27,0,-sg*.60));o.rotation_euler=rot
  o.location=center+rot.to_matrix()@V(local);o.scale=rad;newEyes.append((o,rad));gate(o,367)
 vv=[];ff=[]
 for j in range(2):
  for i in range(49):
   t=i/24-1
   vv.append((sg*.137+t*.07,.58,2.236+.052*(1-t*t)+(.01 if j else -.01)*max(0,1-t*t)**.46))
 for i in range(48):ff.append((i,i+49,i+50,i+1))
 o=project('Raised lid',vv,ff,pupil,.01);gate(o,367);newEyes.append((o,None))
# Broader hands with splayed thumbs and curled fingers.
fingers=[]
for sg in [-1,1]:
 for i in range(6):
  o=bulb('Fingers',hand,root);gate(o,358)
  fingers.append((o,sg,i))
for f in range(341,463):
 t=(f-341)/121;env=energy[f-1]
 hold=sm((f-345)/15)
 bend=interp(f,[(341,0),(351,.034),(363,-.19),(375,-.116),(381,-.16),(393,.285),(405,.33),(410,.261),(422,-.31),(436,-.65),(441,-.628),(446,-.665),(457,-.09),(462,-.145)])
 beat=(env-.48)*hold
 bend+=.054*beat
 knee=hold*(.63-.64*bend)
 yaw=interp(f,[(341,.04),(365,.24),(403,.14),(426,.28),(443,.41),(462,.2)])
 rot=Euler((bend,.045*sin(t*tau*1.38)*hold,yaw))
 key(root,'rotation_euler',f,rot)
 key(root,'location',f,V((0,4.23,1.064-.147*knee+.034*beat))-rot.to_matrix()@V((0,0,1.064)))
 nod=(.058*(1-hold)+.28*bend+.055*beat,-.024*hold,-.044+.043*sin(t*8))
 key(H,'rotation_euler',f,nod)
 basis=rig.data.bones['Look'].matrix_local.to_3x3()
 key(rig.pose.bones['Look'],'rotation_euler',f,(basis.transposed()@Euler(nod).to_matrix()@basis).to_euler())
 for sg in [-1,1]:
  key(rig.pose.bones['Reach'+str(sg)],'rotation_euler',f,(0,0,0))
  key(rig.pose.bones['Step'+str(sg)],'rotation_euler',f,(-bend+.19*knee,0,-sg*.184*knee))
 key(hug,'value',f,hold)
 key(swing,'value',f,sin(pi*hold))
 key(crouch,'value',f,knee)
 for o,sg,i in fingers:
  u=i-1.5;vis=max(.001,sm((f-358)/3));xv=.122+abs(u)*.009+.013*env
  loc=(sg*xv,.665-abs(u)*.008,1.23+u*.036) if i<4 else (sg*.169,.662,1.318)
  scale=(.091-.007*abs(u),.032,.024) if i<4 else (.076,.035,.028)
  if i==5:loc=(sg*.189,.644,1.235);scale=(.076,.061,.088)
  if f<361:
   loc=(loc[0]+sg*.035*(1-vis),loc[1]-.05*(1-vis),loc[2]-.046*(1-vis))
   scale=(scale[0],scale[1],scale[2])
  key(o,'location',f,loc);key(o,'scale',f,(scale[0]*vis,scale[1]*vis,scale[2]*vis))
  key(o,'rotation_euler',f,(0,sg*(.22+u*.067 if i<4 else .44),-sg*.23))
 old=1-sm((f-355)/4)
 for o in eyes:key(o,'scale',f,(max(.001,sm(old*4)),max(.001,old),max(.001,old)))
 eye=interp(f,[(341,0),(385,0),(390,1),(409,1),(414,0),(462,0)])
 for o in arches:show(o,f,old<.26 and eye<.2)
 for o,scale in newEyes:
  show(o,f,eye>=.2)
  if scale:key(o,'scale',f,(scale[0],scale[1],scale[2]*max(.01,eye)))
 amount=sm((f-351)/12)
 w=amount*(.707+.293*env)
 sx=.032+.115*sm(amount/.73)
 sy=.042+.18*w
 top=2.112+.017*amount
 key(mult.inputs[1],'default_value',f,(1/(2.48*sx),1/(1.48*sy),1))
 key(bias.inputs[1],'default_value',f,(.5,(1.24+(2.117-top)/sy)/1.48,0))
 pull=sm((f-344)/20)
 loc=(.40+.98*pull,8.58+1.17*pull,2.40-.18*pull)
 key(cam,'location',f,loc)
 target=V((0,4.48-.49*bend,1.965-.398*pull+.145*bend-.308*max(0,-bend)))
 key(cam,'rotation_euler',f,(target-V(loc)).to_track_quat('-Z','Y').to_euler())
 key(cam.data,'lens',f,62+.26*pull)
 key(cam.data.dof,'focus_distance',f,(V(loc)-V((0,4.54-bend,1.8))).length)
s.frame_set(1);R.filepath='//final_frames/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'CloudDoor.blend'))
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.samples=5;R.resolution_percentage=44
for f in [359,361,371,399,437,462]:
 s.frame_set(f);R.filepath=str(D/'preview'/('act'+str(f)+'.png'));b.ops.render.render(write_still=True)

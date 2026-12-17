import bpy as b,bmesh,numpy as np,sys,time
from mathutils import Euler,Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent;C=D
S=b.context.scene;O=b.data.objects;S.frame_set(1)
S.render.filepath='//Pearl/'
root=O['Walk path'];head=O['Expression'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
eyes=[O['Blink'],O['Blink.001']]
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def active(o):
 b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def smooth(v):
 t=np.clip(v,0.,1.);return t*t*(3.-2.*t)
# Round the lower flanks and make the transition across the scapula broad and continuous.
m=skin.data
v=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',v.ravel())
x,y,z=v.T;ax=np.abs(x)
a=np.load(D.parent/'Horizon'/'cache'/'weights.npz')
arm=a['Reach1']+a['Forearm1']+a['Reach-1']+a['Forearm-1']
bel=smooth((z-.46)/.52)*smooth((1.99-z)/.55)
x*=1.+.061*bel*(1-.27*arm)
y+=.097*(y-.135)*bel*(1-arm)
x+=np.sign(x)*arm*(.013+.013*smooth((1.57-z)/.39))
inter=smooth((.15-y)/.19)*smooth((z-1.15)/.33)*smooth((1.94-z)/.23)
y-=inter*.041*np.exp(-((ax-.425)/.117)**2)
# Taper into a radial wrist, leaving the inner edge of the palm unobstructed.
x*=1.-.033*smooth((z-.49)/.28)*smooth((2.01-z)/.32)
x-=np.sign(x)*arm*.012
gate=smooth((1.151-z)/.148)*smooth((arm-.47)/.3)
x+=gate*(np.sign(x)*.641-x)*.24
y+=gate*(.151-y)*.22
m.vertices.foreach_set('co',v.ravel());m.update()
for side in [-1,1]:
 k=str(side);palm=bmesh.new()
 def oval(center,r,angle=0):
  mat=Matrix.Translation(V(center))@Matrix.Rotation(angle,4,'Y')@Matrix.Diagonal((*r,1.))
  bmesh.ops.create_uvsphere(palm,u_segments=24,v_segments=16,radius=1,matrix=mat)
 # Shape the hand as a swept soft pad. Its palm faces the thigh.
 def pad(cx,cy,h,rx,ry,rz,ang=0):oval((side*cx,cy,h),(rx,ry,rz),ang*side)
 pad(.63,.137,1.021,.064,.076,.094)
 pad(.627,.15,.971,.058,.068,.089)
 pad(.628,.158,.921,.049,.066,.091,.113)
 pad(.628,.159,.887,.043,.064,.073,.202)
 pad(.614,.157,.852,.041,.060,.062,.465)
 # Grouped outer fingers. Only the ends read as two soft lobes.
 pad(.6,.134,.838,.034,.039,.058,.77)
 pad(.596,.181,.844,.031,.039,.061,.81)
 pad(.569,.183,.821,.026,.034,.036,.93)
 pad(.576,.136,.815,.027,.033,.036,.93)
 # The thumb comes off the inside edge, forward of the fingers.
 pad(.578,.178,.947,.033,.04,.071,.615)
 pad(.547,.193,.9,.0245,.031,.062,.51)
 pad(.525,.202,.863,.022,.026,.029,.5)
 mesh=b.data.meshes.new('Remesh');palm.to_mesh(mesh);palm.free()
 obj=O.new('Temporary hand',mesh);S.collection.objects.link(obj);active(obj)
 mesh.remesh_voxel_size=.004;b.ops.object.voxel_remesh()
 mod=obj.modifiers.new('Relax','SMOOTH');mod.iterations=17;mod.factor=.7
 b.ops.object.modifier_apply(modifier=mod.name)
 # Bridge the new palm to the original wrist, preserving a single surface.
 active(skin);bm=bmesh.new();bm.from_mesh(m)
 dead=[p for p in bm.verts if p.co.x*side>.493 and .745<p.co.z<1.015 and p.co.y>-.012 and arm[p.index]>.35] if side==-1 else []
 # Select wrist vertices by group, independent of changed mesh indices.
 dv=bm.verts.layers.deform.active;g=skin.vertex_groups['Forearm'+k].index
 dead=[p for p in bm.verts if p.co.z<1.019 and p[dv].get(g,0)>.51]
 bmesh.ops.delete(bm,geom=dead,context='VERTS')
 edge1=[e for e in bm.edges if e.is_boundary and e.verts[0].co.x*side>.48 and abs(e.verts[0].co.z-1.02)<.057]
 new=bmesh.new();new.from_mesh(obj.data);bmesh.ops.delete(new,geom=[p for p in new.verts if p.co.z>.99],context='VERTS')
 mapping={p:bm.verts.new(p.co) for p in new.verts}
 for face in new.faces:
  nf=bm.faces.new([mapping[p] for p in face.verts]);nf.smooth=True
 edge2=[bm.edges.get(tuple(mapping[u] for u in ed.verts)) for ed in new.edges if ed.is_boundary]
 print('wrist',k,len(edge1),len(edge2),flush=True)
 for p in mapping.values():p[dv][g]=1
 res=bmesh.ops.bridge_loops(bm,edges=edge1+edge2)
 for face in res['faces']:face.smooth=True
 bmesh.ops.recalc_face_normals(bm,faces=list(res['faces']))
 seam=[p for p in bm.verts if .941<p.co.z<1.08 and p.co.x*side>.525]
 for _ in range(20):bmesh.ops.smooth_vert(bm,verts=seam,factor=.61,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 print('boundary',sum(e.is_boundary for e in bm.edges))
 bm.to_mesh(m);bm.free();new.free();O.remove(obj,do_unlink=True)
active(rig);b.ops.object.mode_set(mode='EDIT')
for s in [-1,1]:
 k=str(s)
 hand=rig.data.edit_bones.new('Wrist'+k);hand.head=(s*.631,.146,.996);hand.tail=(s*.631,.146,.812);hand.parent=rig.data.edit_bones['Forearm'+k]
b.ops.object.mode_set(mode='OBJECT')
for s in [-1,1]:
 k=str(s);rig.pose.bones['Wrist'+k].rotation_mode='XYZ'
 fore=skin.vertex_groups['Forearm'+k];wr=skin.vertex_groups.new(name='Wrist'+k)
 ids=[p.index for p in m.vertices if p.co.z<1.145 and any(g.group==fore.index and g.weight>.32 for g in p.groups)]
 for j in ids:
  t=sm((1.144-m.vertices[j].co.z)/.218)
  fore.add([j],1-t,'REPLACE');wr.add([j],t,'REPLACE')
  c=sm((m.vertices[j].co.z-.928)/.166)
  m.color_attributes['Tint'].data[j].color=(*((1-c)*np.array([.098,.063,.028])+c*np.array([.986,.558,.033])),1.)
print('skin',len(m.vertices),flush=True)
active(skin)
# A broad smooth transition from the back into the arm roots.
for mod in skin.modifiers:
 if mod.type=='SMOOTH':mod.iterations=24
g=skin.vertex_groups.new(name='Soft scapula')
for p in m.vertices:
 x,y,z=p.co;t=sm((abs(x)-.173)/.193)*sm((1.97-z)/.216)*sm((z-1.28)/.224)
 if t>.002:g.add([p.index],t,'REPLACE')
mod=skin.modifiers.new('Shoulder roll-off','SMOOTH');mod.factor=.81;mod.iterations=98;mod.vertex_group=g.name


for o in (rig,root,head,*eyes):o.animation_data_clear()
cams=[O['01   Into the hollow'],O['02   Touch'],O['03   First light']]
for o in cams:o.animation_data_clear();o.data.animation_data_clear()
src=np.load(D.parent/'Horizon'/'cache'/'camera.npy')
# Bake the relaxed shoulder contour at rest and leave a light dynamic smoothing pass.
mod=skin.modifiers.get('Shoulder roll-off')
skin.modifiers.move(len(skin.modifiers)-1,0)
b.context.view_layer.objects.active=skin
b.ops.object.modifier_apply(modifier=mod.name)
# Fillet the shoulder and the wrist. Keep the outer arm close to the flank.
m=skin.data
p=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',p.ravel())
wt=np.zeros(len(p),'f4')
groups={g.index for g in skin.vertex_groups if g.name.startswith(('Reach','Forearm','Wrist'))}
for v in m.vertices:wt[v.index]=sum(g.weight for g in v.groups if g.group in groups)
x,y,z=p.T
t=np.exp(-((z-1.526)/.212)**2)*wt
x+=.158*t*(x-np.sign(x)*.545)
y+=.197*t*(y-.018)
# Add a continuous calf-to-thigh transition without a pinched kneecap.
u=np.exp(-((z-.444)/.13)**2)
y+=.064*u*(y-.026)
x+=.052*u*(x-np.sign(x)*.282)
m.vertices.foreach_set('co',p.ravel());m.update()
g=skin.vertex_groups.new(name='Palm transition')
for v in m.vertices:
 if wt[v.index]>.85 and .91<v.co.z<1.17:g.add([v.index],float(exp(-((v.co.z-1.017)/.086)**2)),'REPLACE')
mod=skin.modifiers.new('Wrist easing','SMOOTH');mod.factor=.8;mod.iterations=52;mod.vertex_group=g.name
def cl(v):return max(0,min(1,v))
def sm(v):v=cl(v);return v*v*(3-2*v)
def ease(a,b):return sm((f-a)/(b-a))
def interp(fr):return sum((b-a)*ease(s,t) for (s,a),(t,b) in zip(fr,fr[1:]))+fr[0][1]
def key(o,p,x):
 setattr(o,p,x);o.keyframe_insert(data_path=p,frame=i)
def shot(id,loc,tar,lens):
 cam=cams[id];d=V(tar)-V(loc)
 key(cam,'location',loc);key(cam,'rotation_euler',d.to_track_quat('-Z','Y').to_euler())
 key(cam.data,'lens',lens);key(cam.data.dof,'focus_distance',d.length)
def B(n):return rig.pose.bones[n]
def pose(n,rot):key(B(n),'rotation_euler',rot)
basis=B('Look').bone.matrix_local.to_3x3()
def Rx(a):return Matrix.Rotation(a,3,'X')
frames=[1,60,63,66,69,71,74,77,80,83,86,89,92,95,98,101,104,107,110,113,116,119,122,125,128,131,134,137,140,405,428,440,452,458,468,478,493]
for i in frames:
 f=(i-1)/48
 start,end,N,y0,travel=(1,313,15,-8.23,7.14) if i<493 else (493,737,10,-1.09,5.32)
 q=N*cl((i-start)/(end-start));step=travel/(N-1)
 q+=.094*sin(q*2*pi/N)+.027*sin(q*4*pi/N)
 walk=sm(q/.91)*sm((N-q)/1.06);phase=q*pi
 d=q-.5 if 1<=q<=N-1 else .5*q*q if q<1 else N-1-.5*(N-q)**2
 lean=ease(8.49,9.54)-ease(10.11,11.23);reach=ease(8.39,9.438)-ease(10.015,10.96)
 push=.079*(ease(8.83,9.56)-ease(10.24,11.29))+.072*(ease(9.51,10.13)-ease(10.24,11.18))
 y=y0+d*step+push+.01*lean
 # A low point after heel contact, then rise over the supporting foot.
 bounce=-.022-.012*cos(2*phase-.72)-.003*sin(phase+.71)
 loc=V((-.049*sin(phase-.095)*walk,y,.0005+bounce*walk+.003*sin(f*3.01)-.012*lean))
 rot=Euler((-.035*walk-.089*lean+.011*sin(phase*2-.85)*walk,-.022*walk*sin(phase-.45)+.005*sin(f*1.91)*(1-walk),.059*walk*cos(phase-.47)-.021*lean))
 R=rot.to_matrix()
 key(root,'location',loc);key(root,'rotation_euler',rot)
 hp=Euler((0,-.038*walk*sin(phase-.29),-.073*walk*cos(phase+.084)))
 H=R.transposed()@hp.to_matrix()
 pose('Pelvis',(basis.transposed()@H@basis).to_euler())
 pitch=interp([(0,.01),(2,.075),(4,-.037),(6.4,.126),(7.79,-.016),(9.2,-.052),(11.45,.105),(15.36,.164),(20,.219),(28,.305),(33.5,.241),(35,.14),(37.7,.044)])
 yaw=interp([(0,-.09),(1.7,.2),(4.43,-.14),(6.5,-.17),(9.5,-.23),(12.5,0),(15.36,.21),(19,.33),(27,.12),(33.5,-.21),(35,-.07),(37.5,.012)])
 r=Euler((pitch-.007*sin(phase*2-.68)*walk,.018*sin(f*1.29),yaw-.044*cos(phase-.67)*walk))
 pose('Look',(basis.transposed()@r.to_matrix()@basis).to_euler());key(head,'rotation_euler',r)
 blink=1-max(exp(-((f-t)/.070)**2) for t in (1.92,5.29,8.81,11.32,15.1,32.9,35.48))
 for o in eyes:key(o,'scale',(1,.26+.74*blink,.055+.945*blink))
 for s in (1,-1):
  k=str(s);l=0 if s==1 else 1
  j=max(l,l+2*floor((q-l)/2))
  u=cl((q-j)/1.0)
  a=max(0,min(N-1,j-1));z=min(N-1,j+1)
  # Roll over the toes before the knee leads. The heel lands before the sole settles.
  prog=sm(cl((u-.048)/.934))
  fy=y0+(a+(z-a)*prog)*step
  roll=-.176*sm(u/.307)*(1-sm((u-.307)/.405))+.055*sm((u-.619)/.24)*(1-sm((u-.859)/.141))
  lift=.358*max(0,-sin(roll))+.077*max(0,sin(roll))+.028*sin(pi*u)**2
  fy+=.36*(1-cos(min(roll,0)))
  fx=.316-.077*(sm(a/1.35)*sm((N-1-a)/1.35)*(1-prog)+prog*sm(z/1.35)*sm((N-1-z)/1.35))
  target=V((s*(fx+.006*sin(pi*u)**2),fy,.089+lift))
  hip=V((s*.27,0,.75));ankle=V((s*.33,0,.09));base=V((0,0,.75))
  off=H.transposed()@(R.transposed()@(target-loc)-base)-(hip-base)
  ang=atan2(off.y,-off.z)
  gap=.661-hypot(off.y,off.z)
  bend=sqrt(.002+(gap+sqrt(gap*gap+.00026))/.66)
  side=-atan2(off.x-s*.06,.66)
  L=Euler((ang+bend,side,0.)).to_matrix();K=L@Rx(-2*bend)
  axis=rig.data.bones['Step'+k].matrix_local.to_3x3()
  pose('Step'+k,(axis.transposed()@L@axis).to_euler());pose('Shin'+k,(-2*bend,0,0))
  shift=off-L@V((0,0,-.33))-K@V((s*.06,0,-.33))
  key(B('Step'+k),'location',(shift.x,-shift.z,shift.y))
  yawfoot=s*(.19+.087*walk)
  pose('Foot'+k,(K.transposed()@H.transposed()@R.transposed()@Euler((roll,0,yawfoot)).to_matrix()).to_euler())

  ext=reach if s==1 else 0
  sw=s*cos(phase-.31)
  upper=(.191*sw-.099)*walk-.049+.029*sin(f*2.31+s)+.013*sin(f*4.22)
  elbow=.084+walk*(.138+.119*s*cos(phase-.92))+.018*sin(f*3.8)
  wrist=-.021+.044*walk*s*cos(phase-1.17)
  twist=-s*.023
  shoulder=V((s*(-.005-.002*walk),-.006*walk*s*cos(phase),.006*walk*s*sin(phase-.57)))
  if ext>0:
   # Contact is anchored to the high point of the swinging ring.
   A=src[min(i-1,480),19:35].reshape(4,4)
   hit=(Matrix(A.tolist())@V((.662,-.43,1.292)))
   wristLocal=R.transposed()@(hit-loc)
   delta=wristLocal-V((.461,0,1.617))
   a=.31441;bLen=.3334
   reachDist=hypot(delta.y,delta.z)
   length=min(reachDist,.643)
   az=atan2(delta.y,-delta.z)
   alpha=acos(min(1,(a*a+length*length-bLen*bLen)/(2*a*length)))
   beta=acos(min(1,(bLen*bLen+length*length-a*a)/(2*bLen*length)))
   deltaArm=az-alpha-.05096
   deltaElbow=alpha+beta-.349
   extra=reachDist-length
   shoulder=shoulder.lerp(V((delta.x-.17,extra*sin(az),-extra*cos(az))),ext)
   upper=(1-ext)*upper+ext*deltaArm-.265*sin(pi*ext)
   elbow=(1-ext)*elbow+ext*deltaElbow+.575*sin(pi*ext)
   wrist=wrist*(1-ext)+(2.34-rot.x-deltaArm-deltaElbow)*ext
   twist=(1-ext)*twist+1.367*ext
  pose('Reach'+k,(upper,0,s*(.009*walk+.003)*(1-ext)))
  pose('Forearm'+k,(elbow,0,0))
  wristAxis=rig.data.bones['Wrist'+k].matrix_local.to_3x3()
  pose('Wrist'+k,(wristAxis.transposed()@Rx(wrist)@Matrix.Rotation(twist,3,'Z')@wristAxis).to_euler())
  key(B('Reach'+k),'location',(shoulder.x,-shoulder.z,shoulder.y))


S.frame_set(1)
b.context.preferences.filepaths.save_version=0
# Keep a separate character study. Discard the environment in this in-memory copy.
parts=[skin]+[o for o in skin.users_collection[0].objects if o.type=='MESH' and o!=skin]
print([o.name for o in parts],flush=True)
for c in b.context.view_layer.layer_collection.children:
 if c.name[:2] in ('02','03','07','08','09'):c.exclude=True
dep=b.context.evaluated_depsgraph_get()
def fetch(ar,p,n):
 r=np.empty((len(ar),n),np.float32 if p!='vertices' else np.int32);ar.foreach_get(p,r.ravel());return r
def triangles(m):
 m.calc_loop_triangles();return fetch(m.loop_triangles,'vertices',3)
def color(o,m):
 a=m.color_attributes.get('Tint')
 return fetch(a.data,'color',4)[:,:3] if a else np.tile(o.active_material.diffuse_color[:3],(len(m.vertices),1))
def vert(o,init=False):
 e=o.evaluated_get(dep);m=e.data
 if init:
  code=1 if o==skin else 2 if o.name.startswith(('Pupil','Iris','Rim')) else 3 if o.name.startswith(('Tongue','Smile')) else 4
  return np.c_[color(o,m),np.full(len(m.vertices),code)],triangles(m)
 M=np.array(e.matrix_world,np.float32)
 p=fetch(m.vertices,'co',3);n=fetch(m.vertices,'normal',3)
 return np.c_[p@M[:3,:3].T+M[:3,3],n@np.linalg.inv(M[:3,:3])]

allc=[];idx=[];off=0
for o in parts:
 a,indices=vert(o,True);allc.append(a);idx.append(indices+off);off+=len(a)
np.savez(D/'sculpt.npz',col=np.vstack(allc).astype('f4'),idx=np.vstack(idx))
for i in frames:
 S.frame_set(i)
 ar=np.vstack([vert(o) for o in parts])
 ar[:,1]-=root.location.y
 np.save(D/('frame%d.npy'%i),ar)
 if i in (1,80,458):print(i,tuple(root.location),flush=True)
print('Preview poses ready')


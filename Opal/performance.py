import bpy as b,bmesh,numpy as np,sys,time
from mathutils import Euler,Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache'
S=b.context.scene;O=b.data.objects;S.frame_set(1)
S.render.filepath='//Opal/frames/'
root=O['Walk path'];head=O['Expression'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
eyes=[O['Blink'],O['Blink.001']]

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
x-=np.sign(x)*wt*.012
# Reference hand silhouette. Round the knuckles, group the three fingertips and curl them toward the palm.
def fade(a):
 a=np.clip(a,0,1)
 return a*a*(3.-2.*a)
w=fade((1.15-z)/.179)*wt
end=fade((.948-z)/.203)*wt
sg=np.sign(x)
x+=sg*.026*w
x-=sg*(abs(x)-.66)*(.16*w+.32*end)
x-=sg*.012*end
y-=.04*end
# Keep the thumb bound to the same palm even along its innermost contour.
for side in [-1,1]:
 ids=np.where((wt>.94)&(z<.937)&(x*side>0))[0].tolist()
 skin.vertex_groups['Forearm'+str(side)].remove(ids)
 skin.vertex_groups['Wrist'+str(side)].add(ids,1.,'REPLACE')
tint=m.color_attributes['Tint'];co=np.empty((len(p),4),'f4')
tint.data.foreach_get('color',co.ravel())
ix=(wt>.9)&(z<1.076)
h=fade((z[ix]-.93)/.154)[:,None]
co[ix,:3]=(1-h)*np.array([.108,.064,.029])+h*np.array([.986,.558,.033])
co[ix,3]=1
tint.data.foreach_set('color',co.ravel())
u=np.exp(-((z-1.029)/.072)**2)*wt
x+=u*.186*(x-sg*.646)
y+=u*.192*(y-.146)
x*=1.-.033*fade((z-.49)/.28)*fade((2.01-z)/.32)
z+=.046*end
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
for i in range(1,1825):
 f=(i-1)/48
 start,end,N,y0,travel=(1,313,13,-8.23,7.14) if i<493 else (493,737,10,-1.09,5.32)
 q=N*cl((i-start)/(end-start));step=travel/(N-1)
 q+=.094*sin(q*2*pi/N)+.027*sin(q*4*pi/N)
 walk=sm(q/.91)*sm((N-q)/1.06);phase=q*pi
 d=q-.5 if 1<=q<=N-1 else .5*q*q if q<1 else N-1-.5*(N-q)**2
 lean=ease(8.49,9.54)-ease(10.11,11.23);reach=ease(8.39,9.438)-ease(10.015,10.96)
 push=.079*(ease(8.83,9.56)-ease(10.24,11.29))+.072*(ease(9.51,10.13)-ease(10.24,11.18))
 y=y0+d*step+push+.01*lean
 # A low point after heel contact, then rise over the supporting foot.
 bounce=-.031-.014*cos(2*phase-.87)-.003*sin(phase+.71)
 loc=V((-.062*sin(phase-.095)*walk,y,.0005+bounce*walk+.003*sin(f*3.01)-.012*lean))
 rot=Euler((-.035*walk-.089*lean+.011*sin(phase*2-.85)*walk,-.022*walk*sin(phase-.45)+.005*sin(f*1.91)*(1-walk),.059*walk*cos(phase-.47)-.021*lean))
 R=rot.to_matrix()
 key(root,'location',loc);key(root,'rotation_euler',rot)
 hp=Euler((0,-.056*walk*sin(phase-.29),-.088*walk*cos(phase+.084)))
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
  prog=sm(cl((u-.035)/.916))
  fy=y0+(a+(z-a)*prog)*step
  roll=-.263*sm(u/.276)*(1-sm((u-.276)/.405))+.091*sm((u-.57)/.23)*(1-sm((u-.80)/.20))
  lift=.358*max(0,-sin(roll))+.077*max(0,sin(roll))+.054*sin(pi*u)**2
  fy+=.36*(1-cos(min(roll,0)))
  fx=.31-.105*(sm(a/1.35)*sm((N-1-a)/1.35)*(1-prog)+prog*sm(z/1.35)*sm((N-1-z)/1.35))
  target=V((s*(fx+.006*sin(pi*u)**2),fy,.089+lift))
  hip=V((s*.27,0,.75));ankle=V((s*.33,0,.09));base=V((0,0,.75))
  off=H.transposed()@(R.transposed()@(target-loc)-base)-(hip-base)
  ang=atan2(off.y,-off.z)
  gap=.661-hypot(off.y,off.z)
  bend=sqrt((gap+sqrt(gap*gap+.000105))/.66)
  side=-atan2(off.x-s*.06,.66)
  L=Euler((ang+bend,side,0.)).to_matrix();K=L@Rx(-2*bend)
  axis=rig.data.bones['Step'+k].matrix_local.to_3x3()
  pose('Step'+k,(axis.transposed()@L@axis).to_euler());pose('Shin'+k,(-2*bend,0,0))
  shift=off-L@V((0,0,-.33))-K@V((s*.06,0,-.33))
  key(B('Step'+k),'location',(shift.x,-shift.z,shift.y))
  yawfoot=s*(.255+.117*walk)
  pose('Foot'+k,(K.transposed()@H.transposed()@R.transposed()@Euler((roll,0,yawfoot)).to_matrix()).to_euler())

  ext=reach if s==1 else 0
  sw=s*cos(phase-.31)
  upper=(.191*sw-.099)*walk-.049+.029*sin(f*2.31+s)+.013*sin(f*4.22)
  elbow=.084+walk*(.138+.119*s*cos(phase-.92))+.018*sin(f*3.8)
  wrist=-.025+.051*walk*s*cos(phase-1.17)
  twist=-s*.883
  shoulder=V((s*(-.012-.001*walk),-.006*walk*s*cos(phase),.006*walk*s*sin(phase-.57)))
  if ext>0:
   # Contact is anchored to the high point of the swinging ring.
   A=src[min(i-1,480),19:35].reshape(4,4)
   hit=(Matrix(A.tolist())@V((.652,-.369,1.276)))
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
   shoulder=shoulder.lerp(V((delta.x-.173,extra*sin(az),-extra*cos(az))),ext)
   upper=(1-ext)*upper+ext*deltaArm-.265*sin(pi*ext)
   elbow=(1-ext)*elbow+ext*deltaElbow+.575*sin(pi*ext)
   wrist=wrist*(1-ext)+(2.429-rot.x-deltaArm-deltaElbow)*ext
   twist*=1-ext
  pose('Reach'+k,(upper,0,s*(.009*walk+.003)*(1-ext)))
  pose('Forearm'+k,(elbow,0,0))
  wristAxis=rig.data.bones['Wrist'+k].matrix_local.to_3x3()
  pose('Wrist'+k,(wristAxis.transposed()@Rx(wrist)@Matrix.Rotation(twist,3,'Z')@wristAxis).to_euler())
  key(B('Reach'+k),'location',(shoulder.x,-shoulder.z,shoulder.y))
 if i<313:
  t=(i-1)/312
  shot(0,(2.94*(1-t)**2+.18,y-5.24-.24*t,.975+.84*sm(t)),(0,y+.59,1.177+.33*t),28.4+3*t)
 elif 406<=i<498:
  t=(i-406)/92
  shot(1,(2.095-.126*t,-1.788+.33*t,1.69-.107*t),(.614,-.376,1.354+.103*t),38+4*t)
 elif 498<=i<738:
  t=(i-498)/240
  shot(2,(.79-.9*t,-5.58+5.76*t,1.41+.91*t),(0,y+1.48,1.34+.73*t),29-6*t)
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(C/'Pose.blend'))


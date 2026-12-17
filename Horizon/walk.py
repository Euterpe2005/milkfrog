import bpy as b,numpy as np
from mathutils import Euler,Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent
C=D/'cache'
S=b.context.scene; O=b.data.objects
S.frame_set(1)
S.frame_end=S.frame_preview_end=1824
S.render.filepath='//Horizon/frames/'
seq=S.sequence_editor_create()
for st in list(seq.strips):seq.strips.remove(st)
st=seq.strips.new_sound('Musashi | Hinata vs Neji - 40.15 to 78.15 incl. foley',str(D/'Sky.wav'),1,1);st.sound.pack()
st.sound.filepath='//Horizon/Sky.wav'
root=O['Walk path'];head=O['Expression'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
eyes=[O['Blink'],O['Blink.001']]
for o in (root,head,rig,*eyes):o.animation_data_clear()
for o in [O['Smile'],O['Tongue']]:
 keys=o.data.shape_keys;keys.animation_data_clear()
 keys.key_blocks['Delight'].value=0
 for i,v in [(1,0),(445,0),(557,.47),(752,.88),(1380,1),(1609,.96),(1735,.79),(1824,.76)]:
  k=keys.key_blocks['Awe'];k.value=v;k.keyframe_insert(data_path='value',frame=i)
cams=[]
for m in sorted(S.timeline_markers,key=lambda m:m.frame):
 cams.append(m.camera);S.timeline_markers.remove(m)
for name in ['Pollen | The guide','Leviathan | Passage','Pilgrim | Scale']:
 cam=O.new(name,b.data.cameras.new(name));cams[0].users_collection[0].objects.link(cam);cams.append(cam)
for c in cams:
 c.animation_data_clear();c.data.animation_data_clear();c.data.clip_end=520;c.data.clip_start=.045
 c.data.dof.use_dof=True;c.data.dof.aperture_fstop=4.5
for start,idx in [(1,0),(313,5),(406,1),(498,2),(738,3),(981,6),(1345,7),(1609,4)]:
 S.timeline_markers.new(cams[idx].name,frame=start).camera=cams[idx]
# Retime the existing door, cranes and motes
for o in [O['Push • hinge']]+list(O['Wing'].users_collection[0].objects):
 if not o.animation_data or not o.animation_data.action:continue
 for l in o.animation_data.action.layers:
  for st in l.strips:
   for cb in st.channelbags:
    for fc in cb.fcurves:
     for k in fc.keyframe_points:
      k.co.x=np.interp(k.co.x,[0,217,303,463,681,864],[0,406,498,738,1051,1824])
     fc.update()
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
b.ops.object.mode_set(mode='EDIT');bones=rig.data.edit_bones
def bone(n,h,t,p):
 a=bones.new(n);a.head=h;a.tail=t;a.parent=bones[p]
bone('Pelvis',(0,0,.75),(0,0,1.07),'Body')
for s in [-1,1]:
 k=str(s)
 thigh=bones['Step'+k];thigh.parent=bones['Pelvis'];thigh.tail=(s*.27,0,.42)
 bone('Shin'+k,(s*.27,0,.42),(s*.27,0,.09),'Step'+k);bones['Foot'+k].parent=bones['Shin'+k]
 upper=bones['Reach'+k];upper.head=(s*.461,0,1.617);upper.tail=(s*.461,0,1.303)
 bone('Forearm'+k,(s*.582,.016,1.303),(s*.582,.016,.83),'Reach'+k)
b.ops.object.mode_set(mode='OBJECT')
for a in rig.pose.bones:a.rotation_mode='XYZ'
w=np.load(C/'weights.npz')
skin.data.vertices.foreach_set('co',w['v'].ravel());skin.data.update()
skin.vertex_groups.clear()
for name in w.files:
 if name=='v':continue
 g=skin.vertex_groups.new(name=name)
 a=np.rint(w[name]*1024).astype(int)
 order=np.argsort(a);v,c=np.unique(a,return_counts=True);start=0
 for u,count in zip(v,c):
  if u>0:g.add(order[start:start+count].tolist(),float(u)/1024,'REPLACE')
  start+=count
mod=skin.modifiers.new('Seamless shoulder and hip blend','SMOOTH');mod.factor=.78;mod.iterations=16;mod.vertex_group='Polish'
print('Reweighted',len(skin.data.vertices),flush=True)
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
 walk=sm(q/.89)*sm((N-q)/1.06);phase=q*pi
 d=q-.5 if 1<=q<=N-1 else .5*q*q if q<1 else N-1-.5*(N-q)**2
 lean=ease(8.6,9.58)-ease(10.21,11.27);reach=ease(8.44,9.58)-ease(10.17,11.33)
 push=.105*(ease(9.48,10.07)-ease(10.22,11.43))
 y=y0+d*step+push+.01*lean
 # A low point after heel contact, then rise over the supporting foot.
 bounce=-.037-.021*cos(2*phase-.86)-.002*sin(phase+.71)
 loc=V((-.049*sin(phase-.13)*walk,y,.0005+bounce*walk+.003*sin(f*3.01)-.012*lean))
 rot=Euler((-.017*walk-.051*lean+.008*sin(phase*2-.42)*walk,-.014*walk*sin(phase-.45)+.005*sin(f*1.91)*(1-walk),.075*walk*cos(phase-.32)-.044*lean))
 R=rot.to_matrix()
 key(root,'location',loc);key(root,'rotation_euler',rot)
 hp=Euler((0,-.041*walk*sin(phase-.24),-.107*walk*cos(phase+.084)))
 H=R.transposed()@hp.to_matrix()
 pose('Pelvis',(basis.transposed()@H@basis).to_euler())
 pitch=interp([(0,.01),(2,.075),(4,-.037),(6.4,.126),(7.79,-.016),(9.2,-.052),(11.45,.105),(15.36,.164),(20,.219),(28,.305),(33.5,.241),(35,.14),(37.7,.044)])
 yaw=interp([(0,-.09),(1.7,.2),(4.43,-.14),(6.5,-.17),(9.5,-.23),(12.5,0),(15.36,.21),(19,.33),(27,.12),(33.5,-.21),(35,-.07),(37.5,.012)])
 r=Euler((pitch-.007*sin(phase*2-.68)*walk,.018*sin(f*1.29),yaw-.057*cos(phase-.48)*walk))
 pose('Look',(basis.transposed()@r.to_matrix()@basis).to_euler());key(head,'rotation_euler',r)
 blink=1-max(exp(-((f-t)/.070)**2) for t in (1.92,5.29,8.81,11.32,15.1,32.9,35.48))
 for o in eyes:key(o,'scale',(1,.26+.74*blink,.055+.945*blink))
 for s in (1,-1):
  k=str(s);l=0 if s==1 else 1
  j=max(l,l+2*floor((q-l)/2))
  u=cl((q-j)/1.0)
  a=max(0,min(N-1,j-1));z=min(N-1,j+1)
  # Roll over the toes before the knee leads. The heel lands before the sole settles.
  prog=sm(cl((u-.06)/.895))
  fy=y0+(a+(z-a)*prog)*step
  roll=-.39*sm(u/.32)*(1-sm((u-.32)/.39))+.145*sm((u-.57)/.25)*(1-sm((u-.82)/.18))
  lift=.358*max(0,-sin(roll))+.077*max(0,sin(roll))+.086*sin(pi*u)**2
  fy+=.36*(1-cos(min(roll,0)))
  fx=.311-.084*(sm(a/1.35)*sm((N-1-a)/1.35)*(1-prog)+prog*sm(z/1.35)*sm((N-1-z)/1.35))
  target=V((s*(fx+.012*sin(pi*u)**2),fy,.089+lift))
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
  yawfoot=s*(.225+.063*walk)
  pose('Foot'+k,(K.transposed()@H.transposed()@R.transposed()@Euler((roll,0,yawfoot)).to_matrix()).to_euler())
  ext=reach if s==1 else 0
  sw=s*cos(phase-.22)
  # Shoulder and elbow move out of phase.
  upper=(.297*sw-.088)*walk-.033+.015*sin(f*2.2+s)
  elbow=.05+walk*(.135+.116*s*cos(phase-.65))
  pose('Reach'+k,(upper*(1-ext)+1.27*ext,0,-s*(.057*walk+.087*ext+.019)))
  pose('Forearm'+k,(elbow*(1-ext)+.141*ext,0,0))
  key(B('Reach'+k),'location',(.089*ext,0,.014*ext))
 if i<313:
  t=(i-1)/312
  shot(0,(2.69*(1-t)**2+.18,y-4.99-.24*t,.84+.98*sm(t)),(0,y+.59,1.163+.33*t),28.4+3*t)
 elif i<406:
  t=(i-313)/93
  shot(5,(1.21-.23*t,-1.67+.34*t,1.36+.45*t),(.67-.24*t,-.2,1.56+.26*t),56+3*t)
 elif i<498:
  t=(i-406)/92;shot(1,(1.73-.14*t,-1.41+.35*t,1.82-.25*t),(.59,-.39,1.45+.056*t),38+6*t)
 elif i<738:
  t=(i-498)/240
  shot(2,(.79-.9*t,-5.58+5.76*t,1.41+.91*t),(0,y+1.48,1.34+.73*t),29-6*t)
 elif i<981:
  t=(i-738)/243
  shot(3,(-.11+1.51*sin(t*pi*.72),.18+9.5*t,2.32+2.74*sin(t*pi*.56)),(.03-1.65*t,5.71+14.5*t,2.07+3.88*sin(t*pi*.52)),23-2.75*t)
 elif i<1345:
  t=(i-981)/364
  shot(6,(-6.63+7.8*t,11.69+4.73*t,4.13+3.04*t),(-11.1+15.4*t,31.5,7.52+6.62*t),30.5-5.5*t)
 elif i<1609:
  t=(i-1345)/264
  shot(7,(-.63+.68*t,1.59-1.54*t,.76+.65*t),(.15+t*1.68,8.46,2.78+1.15*t),19.5-2.65*t)
 else:
  t=1-(1-cl((i-1609)/215))**2
  shot(4,(-.87*(1-t),7.85-1.14*t,2.55-.29*t),(0,4.42,1.849+.257*t),54+11*t)
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(C/'Walk.blend'))

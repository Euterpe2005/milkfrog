import bpy as b,numpy as np
from mathutils import Euler,Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent
C=D/'cache'
S=b.context.scene; O=b.data.objects
S.frame_set(1)
for a in b.data.actions:
 for l in a.layers:
  for st in l.strips:
   for cb in st.channelbags:
    for fc in cb.fcurves:
     for k in fc.keyframe_points:
      k.co.x=k.co.x*2-1
      k.interpolation='LINEAR'
     fc.update()
S.render.fps=48;S.render.fps_base=1
S.frame_end=S.frame_preview_end=864
S.render.resolution_percentage=100;S.render.resolution_x=3840;S.render.resolution_y=2160
S.render.filepath='//UHD/frames/'
seq=S.sequence_editor_create()
for st in list(seq.strips):seq.strips.remove(st)
st=seq.strips.new_sound('Score and foley',str(D/'River.wav'),1,1);st.sound.pack()
st.sound.filepath='//UHD/River.wav'
root=O['Walk path'];head=O['Expression'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
eyes=[O['Blink'],O['Blink.001']]
for o in (root,head,rig,*eyes):o.animation_data_clear()
for o in [O['Smile'],O['Tongue']]:
 keys=o.data.shape_keys;keys.animation_data_clear()
 keys.key_blocks['Delight'].value=0
 for i,v in [(1,0),(270,0),(330,.53),(460,.88),(676,.97),(780,.78),(864,.81)]:
  k=keys.key_blocks['Awe'];k.value=v;k.keyframe_insert(data_path='value',frame=i)
cams=[]
for m in sorted(S.timeline_markers,key=lambda m:m.frame):
 m.frame=m.frame*2-1;cams.append(m.camera)
cam=O.new('05   Still in wonder',b.data.cameras.new('Portrait'))
cams[0].users_collection[0].objects.link(cam)
S.timeline_markers.new(cam.name,frame=681).camera=cam;cams.append(cam)
for c in cams:
 c.animation_data_clear();c.data.animation_data_clear();c.data.clip_end=520;c.data.clip_start=.045
 c.data.dof.use_dof=True;c.data.dof.aperture_fstop=4.5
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
for i in range(1,865):
 f=(i+1)*.5
 start,end,N,y0,travel=(1,113,13,-8.23,7.14) if f<151 else (151,231,10,-1.09,5.32)
 q=N*cl((f-start)/(end-start));step=travel/(N-1)
 walk=sm(q)*sm(N-q);phase=q*pi
 d=q-.5 if q>=1 and q<=N-1 else .5*q*q if q<1 else N-1-.5*(N-q)**2
 lean=ease(115,136)-ease(149,166);reach=ease(111,135)-ease(151,175)
 push=.115*(ease(134,147)-ease(152,178))
 y=y0+d*step+push+.01*lean
 loc=V((-.056*sin(phase)*walk,y,.002-.031*walk*cos(phase)**2+.0035*sin(f*.124)-.011*lean))
 rot=Euler((-.027*walk-.051*lean,-.013*walk*sin(phase)+.007*sin(f*.09)*(1-walk),-.067*walk*cos(phase)-.044*lean))
 R=rot.to_matrix()
 key(root,'location',loc);key(root,'rotation_euler',rot)
 pitch=interp([(1,.01),(46,.04),(109,.13),(127,-.035),(165,.12),(230,.17),(292,.24),(344,.136),(395,.055),(432,.064)])
 yaw=interp([(1,-.18),(30,.07),(90,0),(129,-.23),(177,0),(231,.23),(310,-.24),(341,.17),(381,.025),(414,0),(432,0)])
 r=Euler((pitch,.01*sin(f*.135),yaw))
 pose('Look',(basis.transposed()@r.to_matrix()@basis).to_euler());key(head,'rotation_euler',r)
 blink=1-max(exp(-((f-t)/1.62)**2) for t in (37,102,140,210,329,371))
 for o in eyes:key(o,'scale',(1,.26+.74*blink,.055+.945*blink))
 for s in (1,-1):
  k=str(s);l=0 if s==1 else 1
  j=max(l,l+2*floor((q-l)/2))
  u=cl((q-j-.04)/.92);h=sin(pi*u)**2
  a=max(0,min(N-1,j-1));z=min(N-1,j+1)
  fy=y0+(a+(z-a)*sm(u))*step
  roll=-.21*sin(tau*u)*sin(pi*u)
  target=V((s*(.33+.016*h),fy,.094+.123*h+.02*abs(sin(tau*u))*sin(pi*u)))
  hip=V((s*.27,0,.75));ankle=V((s*.33,0,.09))
  off=R.transposed()@(target-loc)-hip
  ang=atan2(off.y,-off.z)
  L=Matrix.Rotation(ang,3,'X')
  pose('Step'+k,(ang,0,0))
  shift=off-L@(ankle-hip)
  key(B('Step'+k),'location',(shift.x,-shift.z,shift.y))
  pose('Foot'+k,(L.transposed()@R.transposed()@Matrix.Rotation(roll,3,'X')).to_euler())
  ext=reach if s==1 else 0
  pose('Reach'+k,(s*.32*cos(phase-.32)*walk*(1-ext)+1.36*ext+.023*sin(f*.16),0,-s*(.014*walk+.051*ext)))
  key(B('Reach'+k),'location',(.096*ext,0,0))
 if i<217:
  t=(f-1)/108
  shot(0,(1.63*(1-t),y-5.37+.32*t,1.31+.52*t),(0,y+.66,1.28+.21*t),29+2*t)
 elif i<303:
  t=(f-109)/43;shot(1,(1.73-.14*t,-1.41+.35*t,1.82-.25*t),(.59,-.39,1.45+.056*t),38+6*t)
 elif i<463:
  t=(f-152)/80
  shot(2,(.79-.9*t,-5.58+5.76*t,1.59+.73*t),(0,y+1.48,1.44+.64*t),31-8*t)
 elif i<681:
  t=(f-232)/109;v=t+.26*t*t-.42*t**3
  shot(3,(-.11+1.24*sin(v*pi*.81),.18+9.76*v,2.32+2.08*sin(v*pi*.74)),(.03+1.1*t,5.71+13*t,2.08+2.59*sin(t*pi*.6)),23+2.8*t)
 else:
  t=1-(1-cl((f-341)/91.5))**2
  shot(4,(-.87*(1-t),7.85-1.14*t,2.55-.29*t),(0,4.42,1.849+.257*t),54+11*t)
S.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(C/'Motion.blend'))

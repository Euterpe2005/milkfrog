coll('05   /   Cinematography')
light('Sunset',(-7,10,13),'ffdbac',1.9,.16,(0,0,0),'SUN')
light('Back edge',(-2,-10,5),'ffe5af',650,5,(0,-7,1.5))
light('Cave bounce',(0,-5.5,3.8),'94dfff',114,3,(0,-2.5,1.2))
light('Threshold',(0,-1.8,3.57),'ffd395',77,2,(0,-1,1.3))
light('Open sky',(-1,6.5,3.5),'fff1d6',127,3,(0,4,1.8))
light('Rose',(3,2.3,3.7),'ff9661',240,3,(0,4,1.9))
def shot(name,start,end,fn,aperture):
 cam=obj(name,b.data.cameras.new(name));cam.data.clip_end=290
 if start==1:S.camera=cam
 marker=S.timeline_markers.new(name,frame=start);marker.camera=cam
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=aperture
 prev=None
 for frame in range(start,end+1):
  t=(frame-start)/(end-start);loc,tar,lens,focus=fn(t,frame)
  key(cam,'location',frame,loc);aim(cam,tar)
  if prev:
   r=cam.rotation_euler.copy();r.make_compatible(prev);cam.rotation_euler=r
  prev=cam.rotation_euler.copy();cam.keyframe_insert(data_path='rotation_euler',frame=frame)
  key(cam.data,'lens',frame,lens);key(cam.data.dof,'focus_distance',frame,(V(loc)-V(focus or tar)).length)
def enter(t,f):
 y=-8.23+7.14*(f-1)/112
 return (1.7*(1-t),y-5.15+.75*t,1.34+.69*t),(0,y+1.1,1.48+.44*t),28+4*t,(0,y+.5,1.46)
shot('01   Into the hollow',1,108,enter,4)
shot('02   Touch',109,151,lambda t,f:((1.73-.14*t,-1.41+.35*t,1.82-.25*t),(.59,-.39,1.45+.056*t),38+6*t,(.67,-.2,1.54)),3.8)
def reveal(t,f):
 y=-1.09+5.32*cl((f-151)/80)
 return (.83-.94*t,y-4.05+.59*t,1.57+.94*t),(0,y+1.6,1.65+.63*t),31-8*t,(0,y+1,1.63)
shot('03   First light',152,231,reveal,5.6)
def panorama(t,f):
 loc=(-.11+1.34*sin(t*pi*.71),.77+6.75*t,2.51+1.33*sin(t*pi*.82))
 return loc,(.044+1.25*t,6+11*t,2.28+2.81*t+.39*sin(pi*t)),23+2*t,(0,6+22*t,3)
shot('04   Beyond the clouds',232,340,panorama,7)
def portrait(t,f):
 t=sm(t)
 return (-1.21+1.05*t,7.82-1.32*t,2.52-.19*t),(0,4.28,1.88+.26*t),56+14*t,(0,4.44,2.17)
shot('05   A smile',341,432,portrait,3.4)
S.frame_set(1)

run('wind.py')

coll('01   /   Mallow • character')
root=obj('Walk path')
skin=mat('Saffron velvet',None,.12,0,.54)
profile=[(.665,0,.01,.05,.05),(.69,0,.015,.265,.27),(.78,0,.012,.395,.39),(.91,0,.018,.48,.455),(1.09,0,.025,.521,.506),(1.26,0,.015,.512,.495),(1.45,0,0,.473,.428),(1.62,0,-.005,.406,.351),(1.75,0,0,.316,.286),(1.865,0,.006,.256,.248),(1.97,0,.029,.236,.245),(2.055,0,.055,.233,.263),(2.105,0,.049,.228,.255),(2.19,0,.025,.216,.216),(2.29,0,.01,.183,.181),(2.36,0,.01,.117,.119),(2.394,0,.01,.046,.05),(2.398,0,.01,.008,.009)]
body=sub(loft('Mallow • continuous skin',profile,None))
parts=[body]
for s in (-1,1):
 def limb(name,P):
  o=sub(loft(name,[(z,s*(x+(.064*sm((1.54-z)/.32) if name in ["Arm","Thumb"] else 0)),y,a,d) for z,x,y,a,d in P],None,N=24));parts.append(o)
 limb('Arm',[(.77,.556,.002,.012,.018),(.79,.581,.004,.051,.064),(.87,.595,.005,.062,.076),(.95,.602,.005,.064,.076),(1.13,.594,0,.095,.108),(1.28,.574,0,.11,.119),(1.43,.51,0,.122,.126),(1.57,.444,0,.13,.145),(1.68,.346,0,.123,.128),(1.705,.302,0,.056,.06)])
 limb('Thumb',[(.822,.515,.061,.009,.01),(.85,.525,.057,.026,.027),(.905,.551,.044,.028,.033),(.942,.575,.03,.025,.032)])
 limb('Leg',[(.085,.334,.003,.049,.054),(.17,.332,0,.049,.052),(.26,.322,0,.075,.079),(.49,.285,.005,.116,.119),(.69,.248,.005,.15,.169),(.83,.248,.005,.173,.17),(.93,.256,0,.09,.095)])
 limb('Heel',[(.013,.35,.043,.075,.132),(.035,.35,.056,.1,.151),(.083,.348,.062,.092,.149),(.137,.335,.006,.064,.081),(.156,.33,0,.039,.045)])
 for j in [-1,1]:
  parts.append(ball('Toe',(s*(.379+j*.054),.161,.048),(.061,.142,.042),skin))
for o in parts:
 active(o);b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 if o.modifiers:b.ops.object.modifier_apply(modifier=o.modifiers[0].name)
for o in parts:o.select_set(True)
b.context.view_layer.objects.active=body;b.ops.object.join()
body.data.remesh_voxel_size=.0095
b.ops.object.voxel_remesh()
mod=body.modifiers.new('Soften','SMOOTH');mod.factor=.83;mod.iterations=14
b.ops.object.modifier_apply(modifier=mod.name)
body.data.materials.clear();body.data.materials.append(skin);body.parent=root
for face in body.data.polygons:face.use_smooth=True;face.material_index=0
rig=obj('Mallow | Pose',b.data.armatures.new('Mallow | Rig'),par=root)
active(rig);b.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,pa=None):
 a=rig.data.edit_bones.new(n);a.head=h;a.tail=t
 if pa:a.parent=rig.data.edit_bones[pa]
bone('Body',(0,0,.7),(0,0,1.72))
bone('Look',(0,0,1.78),(0,0,2.4),'Body')
for s in [-1,1]:
 k=str(s);bone('Reach'+k,(s*.437,0,1.55),(s*.437,0,.84),'Body')
 bone('Step'+k,(s*.27,0,.75),(s*.27,0,.09),'Body')
 bone('Foot'+k,(s*.33,0,.09),(s*.33,.24,.09),'Step'+k)
b.ops.object.mode_set(mode='OBJECT')
for a in rig.pose.bones:a.rotation_mode='XYZ';body.vertex_groups.new(name=a.name)
colors=[]
for v in body.data.vertices:
 x,y,z=v.co;k=str(1 if x>0 else -1);x=abs(x)
 arm=sm((x-(.526-.22*max(0,z-1.27)-.048*sm((1.1-z)/.22))-.38*max(0,abs(y)-.1)) / (.026+.125*sm((z-1.25)/.31)))*sm((1.71-z)/.19)*sm((z-.71)/.052)
 leg=sm((.84-z)/.235)*(1-arm)*sm((x+.12*sm((.69-z)/.12))/.19);foot=sm((.216-z)/.108)
 head=sm((z-1.665)/.238)
 weights={'Body':max(0,1-arm-leg-head),'Look':head,'Step'+k:leg*(1-foot),'Foot'+k:leg*foot,'Reach'+k:arm}
 for name,w in weights.items():
  if w>.0001:body.vertex_groups[name].add([v.index],w,'REPLACE')
 col=mix(color('f59608'),color('ffda15'),sm((z-.5)/1.6))
 belly=sm((1.05-(x/.49)**2-((z-1.326)/.357)**2)/.13)*sm((y-.035)/.11)
 col=mix(col,color('fff0c9'),belly)
 col=mix(col,color('523629'),arm*sm((1.01-z)/.15))
 col=mix(col,color('93623c'),sm((.21-z)/.176))
 col=mix(col,color('ff9952'),.51*exp(-((x-.165)/.051)**2-((z-2.077)/.043)**2)*sm(y/.14))
 colors.append(col)
tint(body,colors)
mod=body.modifiers.new('Performance','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
head=obj('Expression',(0,0,1.78),root);face=obj('Eyes and smile',(0,0,-1.78),head)
iris=mat('Leaf green','86c54e',.13,0,.31);dark=mat('Deep pine','254924',.1)
pupil=mat('Obsidian','101522',.04,0,.23);glint=mat('Catchlight','fffbe4',2.7)
eyes=[]
for s in [-1,1]:
 o=obj('Blink',(.137*s,.188,2.211),face);o.rotation_euler.z=-s*.53;eyes.append(o)
 ball('Rim',(0,0,0),(.065,.031,.071),dark,o,40)
 ball('Iris',(0,.007,0),(.061,.033,.066),iris,o,40)
 ball('Pupil',(-s*.006,.033,-.003),(.035,.013,.04),pupil,o,40)
 ball('Glint',(.006-s*.006,.045,.013),(.009,.004,.009),glint,o)
 ball('Glint',(-.016-s*.006,.045,-.013),(.0036,.002,.0036),glint,o)
inside=mat('Smile • inside','391924',.1);pink=mat('Smile • tongue','fa7f75',.21)
def lips(mode,small):
 v=[]
 for j in range(7):
  for i in range(49):
   t=i/24-1;w=[.094,.046,.139][mode];x=t*w
   h=max(0,1-t*t)**.72
   center=[2.092+.004*t*t,2.087,2.055+.061*t*t][mode]
   r=[.006,.038,.038][mode]*h
   z=center+r*(j/3-1)
   if small:z=center-r+.0006+h*([0,.009,.023][mode])*(j/6)*(1-t*t)
   dep=np.interp(z,[1.99,2.025,2.05,2.07,2.09,2.11,2.13,2.15],[.283,.302,.311,.312,.306,.296,.282,.265])
   y=dep-.255*(1-sqrt(1-(x/.227)**2))+.006+(.0014 if small else 0)
   v.append((x,y,z))
 return v
for small in [0,1]:
 o=mesh('Tongue' if small else 'Smile',lips(0,small),[(i,i+49,i+50,i+1) for i in range(294) if i%49!=48],pink if small else inside,face,True)
 o.shape_key_add(name='Rest')
 for j,frames in [(1,[(1,0),(131,0),(161,.7),(344,1),(368,1),(386,0)]),(2,[(1,0),(371,0),(400,1),(415,.88),(432,1)])]:
  a=o.shape_key_add(name=['','Awe','Delight'][j])
  for v,pt in zip(a.data,lips(j,small)):v.co=pt
  for f,w in frames:key(a,'value',f,w)
def pose(n,f,r):key(rig.pose.bones[n],'rotation_euler',f,r)
def interp(f,fr):return sum((b-a)*ease(f,s,t) for (s,a),(t,b) in zip(fr,fr[1:]))+fr[0][1]
for f in range(1,433):
 # Alternating planted feet and short rolling steps
 a=cl((f-1)/112);c=cl((f-151)/80)
 y=-8.23+7.14*a+5.32*c+.164*(ease(f,134,147)-ease(f,152,178))
 phase=pi*((a*14+c*10)-.5)
 walk=min(1,(f-1)/4,(113-f)/5) if f<114 else max(0,min(1,(f-151)/4,(231-f)/5))
 lean=ease(f,115,136)-ease(f,149,166)
 reach=ease(f,111,135)-ease(f,151,175)
 key(root,'location',f,(.046*cos(phase)*walk,y+.01*lean,.003+.042*walk*cos(phase)**2+.005*sin(f*.16)-.013*lean))
 key(root,'rotation_euler',f,(-.025*walk-.051*lean,.037*walk*cos(phase)+.022*sin(f*.13)*(1-walk),-.07*walk*sin(phase)-.044*lean))
 pitch=interp(f,[(1,.01),(46,.04),(109,.16),(127,-.035),(165,.15),(230,.18),(292,.25),(344,.135),(367,.09),(382,.036),(407,.14),(432,.084)])
 yaw=interp(f,[(1,-.18),(30,.07),(90,0),(129,-.23),(177,0),(231,.25),(310,-.24),(341,-.15),(370,.06),(395,.015),(432,-.06)])
 rotation=(pitch,.014*sin(f*.136)+.083*ease(f,385,420),yaw)
 basis=rig.data.bones['Look'].matrix_local.to_3x3()
 pose('Look',f,(basis.transposed()@Euler(rotation).to_matrix()@basis).to_euler());key(head,'rotation_euler',f,rotation)
 blink=1-max(exp(-((f-t)/2.05)**2) for t in [37,102,140,210,334,376,377,409])
 for o in eyes:key(o,'scale',f,(1,1,.055+.945*blink*(1-.17*ease(f,382,401))))
 for s in [-1,1]:
  k=str(s);ph=phase+(pi if s==-1 else 0);leg=.377*sin(ph)*walk
  pose('Step'+k,f,(leg,.012*s,-.014*s))
  pose('Foot'+k,f,(-leg+.16*walk*max(0,cos(ph)),0,0))
  pb=rig.pose.bones['Step'+k]
  key(pb,'location',f,(0,-(.115*max(0,cos(ph))**2-.042)*walk,0))
  ext=reach if s==1 else 0
  pose('Reach'+k,f,(-leg*.83*(1-ext)+1.57*ext+.033*sin(f*.16),0,-s*(-.031+.05*walk+.04*ext+.13*ease(f,385,408))))
hingeAngle=[(1,0),(134,0),(148,-.117),(169,-.79),(199,-1.65),(223,-1.75),(242,-1.71)]

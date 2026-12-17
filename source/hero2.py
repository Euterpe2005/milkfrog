coll('01   /   Mallow • character')
root=obj('Walk path')
skin=mat('Saffron velvet',None,.12,0,.54)
# Silhouette measurements use the supplied 1453 x 1080 turnaround, in pixels.
unit=2.4/825
def Z(py):return (988-py)*unit
def Y(px):return (280-px)*unit
def X(px):return (681-px)*unit
# Height, left outline in front view, front and rear profiles in side view
guide=[(758,652,237,275),(753,595,213,299),(739,562,179,334),(715,545,142,372),(699,539,122,388),(670,523,103,405),(635,512,87,419),(600,507,79,424),(560,507,77,425),(523,512,86,422),(485,525,110,419),(455,535,125,416),(427,540,142,411),(404,543,151,407),(380,523,162,402),(360,540,167,397),(350,550,169,393),(330,569,171,386),(310,581,167,377),(295,588,160,370),(278,594,149,362),(265,597,145,356),(255,599,147,351),(240,602,154,343),(225,604,160,335),(210,609,167,325),(195,616,175,314),(180,630,188,300),(170,646,204,282),(164,663,224,265),(162,679,241,248)]
profile=[]
for h,x,a,bx in guide:
 fullness=exp(-((h-570)/154)**2)
 flank=sm((h-320)/88)*sm((759-h)/62)
 x-=3.7*flank+3.4*exp(-((h-425)/50)**2)
 a-=9.6*fullness;bx+=5*fullness
 profile.append((Z(h),0,Y((a+bx)/2),X(x),(bx-a)*unit/2))
body=sub(loft('Mallow • continuous skin',profile,None, N=72))
parts=[body]
for s in (-1,1):
 def limb(name,P):
  o=sub(loft(name,[(Z(py),s*(X(x)+(.063*sm((py-402)/99) if name in ['Arm','Thumb','Fingertip'] else 0)),Y(y),a*unit,d*unit) for py,x,y,a,d in P],None,N=36));parts.append(o)
 # The wrist hangs forward. The inner arm follows the pear-shaped torso.
 limb('Arm',[(720,491,223,5,7),(716,489,222,13,18),(707,485,222,17,24),(693,481,223,19,25),(671,477,224,19,25),(651,474,228,21,27),(619,474,243,27,33),(582,474,259,32,41),(551,474,270,33,46),(520,480,282,33,50),(485,491,287,34,55),(451,505,288,36,59),(420,520,285,38,63),(395,537,281,36,58),(371,555,281,28,43),(342,588,282,15,22)])
 limb('Thumb',[(701,508,201,2,2),(696,507,202,6,7),(688,503,203,6.5,8),(677,496,206,7,9),(667,489,212,7,9),(652,484,218,5,6)])
 for j in [-1,0,1]:
  limb('Fingertip',[(720-abs(j)*3,493+j*8,223+j*12,3,4),(716-abs(j)*3,492+j*8,223+j*12,7,7),(707,487+j*8,222+j*12,8,9),(695,482+j*8,221+j*12,7,9)])
 limb('Leg',[(964,563,278,17,19),(937,565,279,14,19),(920,570,278,15,20),(898,576,278,20,23),(866,581,276,25,32),(828,585,265,36,43),(789,590,256,45,54),(754,595,251,50,61),(732,599,250,55,68),(709,605,249,61,76),(677,614,247,58,63)])
 # Webbed foot. The pad fans out into two splayed tapered toes.
 limb('Ankle',[(981,557,271,26,25),(977,552,268,43,39),(967,552,264,46,44),(955,557,267,30,35),(943,561,273,20,26),(926,567,278,13,15)])
 for j in [-1,1]:
  pts=[(0,564,278,24,16),(1,552,246,26,16),(2,530,199,21,13),(3,506,156,17,10),(4,497,137,11,7),(5,490,132,2,2)]
  vv=[];ff=[];N=28
  for i,x0,y0,w,h in pts:
   x=x0+j*([0,9,17,20,19,16][i]); y=y0+(-j)*[0,3,5,4,3,2][i]
   for k in range(N):
    a=tau*k/N;vv.append((s*X(x+w*cos(a)),Y(y),(h+2+h*sin(a))*unit))
  for l in range(5):
   for k in range(N):
    a=l*N+k;d=l*N+(k+1)%N;ff.append((a,d,d+N,a+N))
  ff.extend([tuple(reversed(range(N))),tuple(range(5*N,6*N))])
  if s<0:ff=[tuple(reversed(f)) for f in ff]
  parts.append(sub(mesh('Splayed toe',vv,ff,None)))
for o in parts:
 active(o);b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 if o.modifiers:b.ops.object.modifier_apply(modifier=o.modifiers[0].name)
for o in parts:o.select_set(True)
b.context.view_layer.objects.active=body;b.ops.object.join()
body.data.remesh_voxel_size=.0074
b.ops.object.voxel_remesh()
mod=body.modifiers.new('Soften','SMOOTH');mod.factor=.83;mod.iterations=22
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
colors=[]; adjusted=[]
for v in body.data.vertices:
 x,y,z=v.co;k=str(1 if x>0 else -1);x=abs(x)
 py=988-z/unit
 edge=np.interp(py,[348,370,390,420,450,480,500,520,550,580,610,635,650,675,690,720],[538,539,534,529,536,528,520,515,508,507,506,504,504,517,523,530])
 offset=.063*sm((py-402)/99)
 w=.015+.152*sm((510-py)/121)
 arm=sm((x-X(edge)-offset*.41+w*.51-.55*max(0,abs(y-.025)-.13))/w)*sm((py-350)/79)*sm((734-py)/12)
 x-=offset*arm+.004*arm*sm((py-359)/56)*sm((536-py)/81)
 adjusted.append((x if k=='1' else -x,y,z))
 leg=sm((.84-z)/.235)*(1-arm)*sm((x+.12*sm((.69-z)/.12))/.19);foot=sm((.216-z)/.108)
 head=sm((z-1.665)/.238)
 weights={'Body':max(0,1-arm-leg-head),'Look':head,'Step'+k:leg*(1-foot),'Foot'+k:leg*foot,'Reach'+k:arm}
 for name,w in weights.items():
  if w>.0001:body.vertex_groups[name].add([v.index],w,'REPLACE')
 col=mix(color('f7a22a'),color('ffdc2c'),sm((z-.52)/1.11))
 col=mix(col,color('ffb733'),.71*exp(-((z-2.07)/.123)**2)*sm((y-.13)/.21))
 col=mix(col,color('ffea49'),.51*sm((z-2.14)/.22))
 # The cream patch wraps almost to the flanks, with a higher arch on top.
 rim=sm((y-.047)/.048)
 upper=1.698-.953*x*x-1.98*x**4
 lower=1.004+.20*x*x+1.24*x**4
 belly=rim*sm((upper-z+.019)/.038)*sm((z-lower+.019)/.038)*(1-arm)
 col=mix(col,color('fff1d5'),belly)
 col=mix(col,color('483825'),arm*sm((1.016-z)/.157))
 col=mix(col,color('987c53'),sm((.217-z)/.171))
 col=mix(col,color('513620'),.61*sm((.133-z)/.1)*sm((x-.32)/.19))
 colors.append(col)
body.data.vertices.foreach_set("co",np.array(adjusted,dtype=np.float32).ravel());body.data.update()
tint(body,colors)
mod=body.modifiers.new('Performance','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
head=obj('Expression',(0,0,1.78),root);face=obj('Eyes and smile',(0,0,-1.78),head)
from mathutils.bvhtree import BVHTree
surface=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],[tuple(f.vertices) for f in body.data.polygons])
def front(x,z):
 hit=surface.ray_cast(V((x,1,z)),V((0,-1,0)))
 return hit[0].y
iris=mat('Leaf green','80b951',.11,0,.62);dark=mat('Deep pine','659043',.08)
pupil=mat('Obsidian','0e160e',.03,0,.57);glint=mat('Catchlight','fffbe4',.64)
for m in [iris,dark,pupil]:m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.074
eyes=[]
for s in [-1,1]:
 xx=.141*s;zz=Z(221)
 o=obj('Blink',(xx,front(xx,zz),zz),face);eyes.append(o)
 o.rotation_euler=(.259,0,-s*.694)
 o.location.y-=.004
 ball('Rim',(0,0,0),(.068,.026,.066),dark,o,48)
 ball('Iris',(0,.007,0),(.067,.026,.062),iris,o,48)
 ball('Pupil',(-s*.013,.028,-.013),(.033,.008,.035),pupil,o,48)
inside=mat('Smile • inside','391924',.1);pink=mat('Smile • tongue','fa7f75',.21)
def lips(mode,small):
 v=[]
 for j in range(7):
  for i in range(49):
   t=i/24-1;w=[.104,.034,.123][mode];x=t*w
   h=max(0,1-t*t)**.72
   center=[2.101+.012*t*t,2.096,2.081+.048*t*t][mode]
   r=[.005,.022,.021][mode]*h
   z=center+r*(j/3-1)
   if small:z=center-r+.0006+h*([0,.003,.009][mode])*(j/6)*(1-t*t)
   y=front(x,z)+.00175+(.0007 if small else 0)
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
 y=-8.23+7.14*a+5.32*c+.115*(ease(f,134,147)-ease(f,152,178))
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
 for o in eyes:key(o,'scale',f,(1,.26+.74*blink,.055+.945*blink*(1-.17*ease(f,382,401))))
 for s in [-1,1]:
  k=str(s);ph=phase+(pi if s==-1 else 0);leg=.377*sin(ph)*walk
  pose('Step'+k,f,(leg,.012*s,-.014*s))
  pose('Foot'+k,f,(-leg+.16*walk*max(0,cos(ph)),0,0))
  pb=rig.pose.bones['Step'+k]
  key(pb,'location',f,(0,-(.115*max(0,cos(ph))**2-.042)*walk,0))
  ext=reach if s==1 else 0
  pose('Reach'+k,f,(-leg*.83*(1-ext)+1.59*ext+.033*sin(f*.16),0,-s*(0+.019*walk+.051*ext+.13*ease(f,385,408))))
hingeAngle=[(1,0),(134,0),(148,-.117),(169,-.79),(199,-1.65),(223,-1.75),(242,-1.71)]

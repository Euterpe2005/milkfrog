coll('06   /   The breath of spring')
# Migrating cranes with individual wingbeats
bird=mat('Indigo feathers','20213a',.26)
ivory=mat('Porcelain plumage','ffebcc',.38)
for i in range(15):
 n=obj('Crane %02d'%i)
 span=u(.25,.45);n.scale=(span,)*3
 ball('Breast',(0,0,0),(.49,.138,.128),ivory,n,12)
 tube('Neck',[(.16,0,0,1.4),(.47,0,.058,1),(.76,0,.14,.81),(.961,0,.115,.04)],.065,bird,n)
 for s in [-1,1]:
  wing=mesh('Wing',[(.23,0,.01),(-.32,0,.013),(-.53,s*.82,.019),(-.77,s*1.51,-.19),(-.11,s*.91,.1)],[(0,1,2,4),(2,3,4)],ivory,n)
  wing.data.materials.append(bird);wing.data.polygons[1].material_index=1
  for f in range(145,345,2):key(wing,'rotation_euler',f,(s*(.12+.63*cos(i+f*.39)),0,0))
 y=u(12.8,19.2);z=u(2.6,5.35);d=u(-3,3)
 for f in [145,205,258,320,344]:
  key(n,'location',f,(-12+d+(f-145)*.121,y+(f-200)*.013,z+.009*(f-200)+.39*sin(f*.04+i)))
# Windblown blossoms, glints and cave dust
rose=mat('Sakura • petals','ff8294',.58)
mote=mat('Golden motes','ffd16d',6)
for i in range(238):
 dust=i<150
 x=u(-3.4,3.4);y=u(-7.2,8) if dust else u(.4,9.3);z=u(.04,5)
 if dust and y>4.45 and abs(x)<.85:x+=1.55
 r=u(.0028,.012) if dust else u(.014,.048)
 if dust:o=ball('Firefly',(x,y,z),(r,r,r),mote,seg=8)
 else:
  o=mesh('Cherry blossom',[(0,-r,.14*r),(-r*.57,.03*r,0),(-r*.38,r,.25*r),(0,r*.78,.23*r),(.49*r,r,.24*r),(.6*r,.03*r,0),(0,0,-.19*r)],[(j,(j+1)%6,6) for j in range(6)],rose)
 o.visible_shadow=False
 for f in range(0,462,28):
  t=(f-280)/24
  if dust:key(o,'location',f,(x+.17*sin(t+i),y+.26*cos(.58*t+i),z+.34*sin(.71*t+i)))
  else:
   key(o,'location',f,(x+.49*t+.21*sin(2.4*t+i),y+.33*cos(2*t+i),z-.285*t+.17*sin(3*t+i)))
   key(o,'rotation_euler',f,(t*1.38+i,i+t*2.7,t+i*.61))

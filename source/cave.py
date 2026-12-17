coll('03   /   The crossing')
basalt=['213048','3b4360','354055','263149','364962','243548','273349']
g=Group()
for i in range(165):
 a=u(0,tau);r=u(1,5)
 g.rock((r*cos(a),1+r*sin(a),-2.2),(u(.65,1.6),u(.7,1.38),u(1.6,2.17)),pick(basalt),2,.16)
g.make('Cliff')
ground=mat('Wet shale','434555',.11,.15,.38,((2,2,5),.69,.046))
box('Cliff path',(0,-4,-.26),(10,19,.39),ground,w=.12)
for i in range(29):
 y=-11+.568*i
 for j in [-1,0,1]:
  box('Paving',(1.03*j+u(-.032,.032),y,-.086+u(-.012,.006)),(u(.935,1.055),u(.535,.574),.164),ground,w=.03,rot=(u(-.022,.022),u(-.012,.012),u(-.06,.06)))
g=Group();green=Group();flowers=Group()
for s in [-1,1]:
 for i in range(85):
  y=u(-14,5.3);x=s*u(1.72,4);z=u(-.35,-.18)
  green.rock((x,y,z),(u(.28,.79),.69,.34),pick(['366047','205345','387157','568b54']),2)
 for i in range(2500):
  y=u(-12,5.47);x=s*u(1.03,4)
  if -1<y<1 and abs(x)<1.6:continue
  h=u(.04,.37)*(1 if y>0 or y<-6.5 else .45)
  p=V((x,y,-.033));d=V((u(-.5,.5),u(-.49,.49),1))*h
  green.add([p+V((-.033,0,0)),p+V((.032,0,0)),p+d],[(0,1,2)],pick(['528a3e','a2b955','195058','307453','598e50']))
  if i%7==0 and (y>0 or y<-6.5):
   c=pick(['ffeda6','ed4562','ff944a','fff6ed'])
   for a in range(5):
    flowers.rock(p+d+V((.023*cos(a*1.257),.023*sin(a*1.257),0)),(.022,.021,.014),c)
 for i in range(270):
  r=u(.023,.26)
  g.rock((s*u(.86,2.3),u(-10,5.34),-.017),(r,r*.69,r*.51),pick(basalt))
green.make('Meadow',jade);flowers.make('Wildflowers',mat('Petals',None,.71));g.make('Loose slate')
g=Group()
for s in [-1,1]:tree(g,s*4.57,4.37 if s<0 else 3.5,-.31,3.38)
g.make('Blossom trees',jade)
# A cavern with a continuous inner shell, fractured rock ribs and hanging vines
g=Group();moss=Group();vines=Group()
for i in range(17):
 y=-6.4+i*.356
 for k in range(14):
  a=pi*(k+.5)/14;x=3.46*cos(a);z=5.21*sin(a)
  r=u(.58,1.13)
  g.rock((x+u(-.2,.2),y+u(-.26,.26),z),(r,.85,r*1.37),pick(basalt),2,.29)
  if (i<3 or k<2 or k>11) and random.random()<.64:
   moss.rock((x,y-.57,z+.45*r),(r*.95,.62,.62),pick(['214945','2f644b','395746']),2,.25)
  if i<2 and z>3.8:
   for l in range(6):
    xx=x+u(-.4,.4);h=u(.24,1.21);yy=y-.85
    vines.stick((xx,yy,z),(xx+.12,yy,z-h),.028,.008,'345541',5)
    for m in range(7):vines.rock((xx+.12*m/7+(-1)**m*.038,yy,z-h*m/7),(.099,.045,.059),pick(['3a7946','559851']))
for s in [-1,1]:
 for i in range(59):
  x=s*u(3.14,7.3)
  g.rock((x,-5.8,u(.2,7)),(u(.6,1.58),1.4,u(.8,2.23)),pick(basalt),2,.22)
 for i in range(60):
  g.rock((s*u(2.79,4.5),-.08,u(-.3,6.3)),(.94,.63,1.14),pick(basalt),2,.25)
 for i in range(14):
  g.rock((u(-2.2,2.2),-.08,u(4.94,6.5)),(1.32,.85,.96),pick(basalt),2)
g.make('Blue basalt • grotto');moss.make('Velvet moss',jade);vines.make('Tendrils',jade)
glow=mat('Bioluminescence','57faff',3)
g=Group()
for s in [-1,1]:
 for j in range(10):
  x=s*u(1.48,2.06);y=u(-7,-.5)
  for i in range(9):
   h=u(.035,.21);p=(x+u(-.22,.22),y+u(-.17,.17),.015);q=V(p)+V((u(-.06,.06),u(-.05,.05),h))
   g.stick(p,q,.009,.006,'80d7ce',4)
   g.rock(q,(h*.34,h*.32,h*.18),'3bf5fb',2,.08)
  if j%4==0:light('Glowcaps',(x,y,.24),'2cdafa',6,.29)
g.make('Glowcaps',mat('Foxfire',None,2.6),smth=True)
coll('04   /   The last door')
arch=[mat('Old granite '+str(i),h,.1,0,.74,((3,3,3),.62,.046)) for i,h in enumerate(['696775','585666','79757a','62626a'])]
iron=mat('Oxidised iron','34434a',.12,.64,.44,((9,9,9),.86,.025))
gold=mat('Antique brass','d59143',.14,.66,.34,((8,8,8),.69,.016))
line=mat('Gold inlay','ffad3f',1.45,.51)
black=mat('Cracks','271b21',.04)
for s in [-1,1]:
 for i in range(6):
  box('Jamb',(s*1.8,0,.207+i*.418),(.59,.84,.407),pick(arch),w=.043,rot=(0,u(-.016,.016),0))
 for z in [.19,2.41]:box('Capital',(s*1.82,0,z),(.78,1.01,.25),pick(arch),w=.048)
 for z in [2.21,.39]:box('Brass band',(s*1.82,0,z),(.65,.95,.061),gold,w=.015)
for i in range(17):
 a=i*pi/17+.003;aa=(i+1)*pi/17-.003
 v=[(cos(t)*r,y,2.5+r*sin(t)) for y in [-.42,.42] for t,r in [(a,1.49),(aa,1.49),(aa,2.12),(a,2.12)]]
 o=mesh('Voussoir',v,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],pick(arch));bevel(o,.032)
 t=(a+aa)/2
 box('Sigil',(1.82*cos(t),-.426,2.5+1.82*sin(t)),(.119,.031,.119),gold,w=.008,rot=(0,pi/4-t,0))
door=obj('Push • hinge',(-1.5,0,0))
for f in range(1,433):key(door,'rotation_euler',f,(0,0,-interp(f,hingeAngle)))
wood=[mat('Oak '+str(i),h,.102,0,.52,((31,15,1.35),.94,.024)) for i,h in enumerate(['633a30','422920','553322','643921','4d2e26'])]
for i in range(15):
 x=.104+i*.1995;w=.097
 a=x-w;t=x+w
 z1=2.5+sqrt(max(0,1.49**2-(a-1.5)**2))-.018;z2=2.5+sqrt(max(0,1.49**2-(t-1.5)**2))-.018
 vv=[(q,y,z) for y in [-.075,.075] for q,z in [(a,u(.014,.056)),(t,u(.01,.047)),(t,z2),(a,z1)]]
 bevel(mesh('Splintered oak',vv,[(0,1,2,3),(7,6,5,4)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],pick(wood),door),.009)
 for j in range(5):
  q=x+u(-.084,.084);z=u(.03,min(z1,z2));l=u(.048,.41)
  tube('Grain',[(q+u(-.008,.008),-.076,z+l*k/5,1-k*.19) for k in range(6) if z+l*k/5<min(z1,z2)+.02],u(.0015,.0055),black,door,res=0)
for z,w in [(.35,2.91),(1.05,2.92),(2.58,2.89),(3.32,2.4)]:
 box('Forged straps',(1.5,-.096,z),(w,.066,.142),iron,door,.019)
 for j in range(13):
  x=1.5+w*(j/13-.46)
  ball('Stud',(x,-.136,z),(.03,.019,.03),gold,door,12)
for x in [.16,2.84]:
 box('Bracing',(x,-.096,1.44),(.137,.06,2.79),iron,door,.013)
for r,w,m in [(.69,.035,iron),(.623,.013,gold),(.5,.008,line),(.316,.018,gold),(.15,.027,gold)]:
 ring('Celestial lock',(1.5,-.137,1.934),r,w,m,door)
for i in range(24):
 a=tau*i/24
 tube('Sunburst',[(1.5+cos(a+d)*r,-.146,1.934+sin(a+d)*r) for d,r in [(-.097,.324),(0,.594 if i%3==0 else .446),(.097,.324)]],.012,gold,door)
ball('Sunstone',(1.5,-.145,1.934),(.115,.042,.115),line,door)
box('Escutcheon',(2.17,-.103,1.52),(.292,.075,.4),iron,door,.036,(0,.14,0))
ring('Handle mount',(2.17,-.155,1.55),.117,.019,gold,door)
ball('Boss',(2.17,-.164,1.55),(.088,.069,.087),gold,door)
ring('Door pull',(2.17,-.22,1.433),.133,.023,gold,door)
fire=mat('Lantern flame','ffac42',7)
for s in [-1,1]:
 x=s*1.775
 box('Lantern hook',(x,-.52,1.93),(.085,.51,.096),iron,w=.02)
 for z in [1.48,1.87]:box('Lantern rim',(x,-.72,z),(.29,.28,.065),gold,w=.018)
 box('Amber lamp',(x,-.72,1.68),(.192,.192,.351),fire,w=.025)
 for a in [-.108,.108]:
  for y in [-.83,-.61]:box('Lantern frame',(x+a,y,1.68),(.029,.029,.35),iron)
 light('Lantern pool',(x,-.98,1.72),'ff9b49',92,.46)

# Weathering along the crown and foot of the door
g=Group()
for i in range(135):
 x=u(.02,2.94)
 z=2.48+sqrt(max(0,1.49**2-(x-1.5)**2))
 if i%3:z=u(.036,.125)
 else:z-=u(.032,.11)
 g.rock((x,-.084,z),(u(.03,.102),.031,u(.025,.107)),pick(['2e4126','394425','4b5124','52602c']),1,.42)
g.make('Lichen',jade,door)
for j in range(21):
 x=u(.09,2.88);z=u(.052,2.9)
 tube('Season crack',[(x+.007*sin(i*2)+.002*i,-.078,z+.034*i,1-.085*i) for i in range(11)],.008,black,door,res=0)
g=Group()
for j in range(70):
 x=u(-10,10);z=u(-.2,9)
 g.rock((x,-16,z),(u(.82,2),2,u(1.32,3.72)),pick(basalt),2)
g.make('Outer ravine')

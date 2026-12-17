"""Render the five additional sequences with separate shadows and water reflections."""
from render import *
from voyage import takes,sets,motion
from cut import cuts
edits=set(dict(cuts()))
from concurrent.futures import ThreadPoolExecutor
route0=np.load(C/'voyage.npy')
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
buffers=[]
def load(name,cast=True):
 a=np.load(C/(name+'.npz'))
 from forest import smooth_rock
 v=smooth_rock(a['v']);faces=a['idx']
 if name=='gardenlake':
  from garden import refine
  refine(v)
  from koi import remove_plain_lights
  faces=remove_plain_lights(v,faces)
 vb=ctx.buffer(v.tobytes());ib=ctx.buffer(faces.tobytes())
 buffers.extend([vb,ib])
 bindings=[(vb,'3f 3f 3f 1f','pos','nrm','col','id')]
 set_light(bindings,name,vb.size//40)
 if 'rigs' in a:
  pivots=np.zeros((vb.size//40,3),'f4')
  for i1,i2,j1,j2,x,y,z in a['rigs']:
   pivots[int(i1):int(i2)]=pivots[int(j1):int(j2)]=[x,y,z]
  rig=ctx.buffer(pivots.tobytes());buffers.append(rig)
  bindings.append((rig,'3f','pivot'))
 objs[name]=ctx.vertex_array(P,bindings,ib)
 if cast:
  sfb.use();ctx.enable(gl.DEPTH_TEST)
  ctx.vertex_array(shadow,[(vb,'3f 28x','pos')],ib).render()
def place(obj,A):
 mat(P,'T',A)
 objs[obj].render()
def world(j):
 sfb.use();sfb.clear(depth=1)
 for shader in [vol,P,sky]:shader['season']=j
 load(sets[j]);load('green-'+sets[j]);load('canal',False)
 if j==1:load('armillary',False)
 if j==3:
  global lagoon,life
  load('koi',False);load('petalraft',False)
  life=clamp(ctx.texture((W,H),4,dtype='f2'))
  life.filter=(gl.LINEAR,gl.LINEAR)
  lagoon=ctx.framebuffer([life],ctx.depth_renderbuffer((W,H)))
 if j==4:load('silverspray',False);load_spray(True)
def leviathan(t,k):
 from voyage import migration
 swim(P,t-155.,k)
 place('whale',migration(t,k))
def shoot(frame,j,sample=None):
 M,camera,sub,tag,m,count=setup_lens(frame,j,route0,(frame-2401)%len(route0),sample)
 post['grade']=j
 post['bank']=1. if j==5 else 0.
 t=(frame-1+sub)/48.
 if j==5:
  from ocean import migration,posed,cycle_phase
  pod=migration(t,0)
  vol['matriarch']=tuple(pod[:3,3])
  vol['calf']=tuple(migration(t,1)[:3,3]);vol['outrider']=tuple(migration(t,2)[:3,3])
  snout=posed(np.array([[3.592,.0,1.309]]),cycle_phase(t-155.)*np.pi/8.)[0]
  vol['breathPos']=tuple((pod@np.r_[snout,1.])[:3])
  vol['breathUp']=tuple(unit(pod[:3,2]))
 fb.use();fb.clear(depth=1);ctx.disable(gl.DEPTH_TEST)
 mat(sky,'inv',np.linalg.inv(M));sky['eye']=camera;sky['weather']=t
 quad.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 P['tm']=19.;P['clockTime']=t-50.;P['guide']=(0.,0.,0.)
 P['vista']=0.
 if j==3:
  from koi import shoal
  mat(P,'M',M);P['eye']=camera
  mirror.use(11)
  lagoon.use();lagoon.clear(0.,0.,0.,0.,depth=1.)
  for fish in range(3):
   P['koiVariant']=float(fish)
   place('koi',shoal(t,fish))
  life.use(11)
 def scene():
  place(sets[j],np.eye(4))
  place('green-'+sets[j],np.eye(4))
  if j==1:place('armillary',motion(j,t))
  if j==3:place('petalraft',np.eye(4))
  if j==4:place('silverspray',np.eye(4))
  if j==5:
   for k in range(3):leviathan(t,k)
  if j in [1,4,5]:
   flock=motion(2,t)
   if j!=1:flock[:3,3]=[12.-1.25*(t-(127 if j==4 else 155)),32.,22. if j==4 else 15.]
   place('flock',flock)
 if j<=3:
  reflect.use();reflect.clear(.043,.10,.149,1.,depth=1)
  rev=np.diag([1.,1.,-1.,1.]);rev[2,3]=5.90
  mat(P,'M',M@rev);P['eye']=(camera[0],camera[1],5.9-camera[2])
  scene()
  mirror.build_mipmaps(max_level=4);mirror.use(9)
 fb.use();mat(P,'M',M);P['eye']=camera
 scene()
 if j==4:veil_spray()
 if j<=3:
  sheet=np.eye(4);sheet[1,3]=-54.
  place('canal',sheet)
 ctx.disable(gl.DEPTH_TEST)
 if samples:ctx.copy_framebuffer(resolved,fb)
 depth.use(5)
 vf.use();vol['tm']=t-50.;vol['eye']=camera;mat(vol,'inv',np.linalg.inv(M));vpass.render(vertices=3)
 mist.use(6)
 color.build_mipmaps(max_level=5);color.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);color.use(4);depth.use(5)
 post['source']=(0.,0.,0.)
 post['tm']=19.
 return expose(m,count)
def record(j):
 first=min(f for f,n,*_ in takes if n==j)
 end=min([f for f,n,*_ in takes if n>j]+[8445])
 if len(sys.argv)==6:first,end=map(int,sys.argv[4:6])
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','48','-i','pipe:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-maxrate','125M','-bufsize','200M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an',str(C/f'pick{first}.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 pool=ThreadPoolExecutor(1);job=None
 start=time.perf_counter()
 for f in range(first,end):
  raw=shoot(f,j)
  if job:job.result()
  job=pool.submit(proc.stdin.write,raw)
  if f%48==0 or f==end-1:
   with (D/'check'/f'{sets[j]}.log').open('a') as log:print(f,round(time.perf_counter()-start,1),file=log)
  if f%240==0 or f==first:still(raw,f)
 job.result();pool.shutdown()
 proc.stdin.close();assert proc.wait()==0
 print(sets[j],first,end,round(time.perf_counter()-start,1),flush=True)
j=int(sys.argv[2])
world(j)
if sys.argv[3]=='release':
 from release import film,bounds
 film(j,lambda f,s:shoot(f,j,s),route0,W,H)
elif sys.argv[3]=='bench':
 from encoding import test
 test(shoot,route0,W,H,j,int(sys.argv[4]),int(sys.argv[5]))
elif sys.argv[3]=='film':record(j)
else:
 for f in map(int,sys.argv[3:]):still(shoot(f,j),f)

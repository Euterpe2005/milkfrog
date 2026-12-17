import sys,time,subprocess,os
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'UHD'/'tools'))
sys.path.insert(0,str(D))
from flight import matrix
import moderngl as gl
C=D/'cache';H0=D.parent/'Horizon'/'cache';U=D.parent/'UHD'/'cache'
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],flush=True)
def src(name):return (D/(name+'.glsl')).read_text(encoding='utf-8-sig')
def screen(name):
 pr=ctx.program(vertex_shader=src('screen'),fragment_shader=src(name))
 return pr,ctx.vertex_array(pr,[])
def clamp(t):
 t.repeat_x=t.repeat_y=False;return t
def mat(pr,k,a):pr[k].write(np.ascontiguousarray(a.T,'f4').tobytes())
def setup():
 v=ctx.texture3d((128,128,128),1,(U/'vapor.bin').read_bytes())
 t=clamp(ctx.texture((4096,2688),4,dtype='f2'))
 file=C/'skywide.bin'
 if file.exists():t.write(file.read_bytes())
 else:
  s,vs=screen('sky');f=ctx.framebuffer([t]);f.use();v.use(0);s['vapor']=0
  for y in range(0,2688,128):
   ctx.scissor=(0,y,4096,128);vs.render(vertices=3);ctx.finish()
  ctx.scissor=None;file.write_bytes(t.read())
 return t
P=ctx.program(vertex_shader=src('vertex'),fragment_shader=src('fragment'))
sky,quad=screen('back')
post,finish=screen('post')
vol,vpass=screen('mist');vol['zbuf']=5;vol['vapor']=7;vapor=ctx.texture3d((128,128,128),1,(U/'vapor.bin').read_bytes());vapor.use(7)
cloud=setup();cloud.use(1);sky['clouds']=1
tx=ctx.texture((1024,1024),4,(U/'noise.bin').read_bytes());tx.build_mipmaps();tx.use(2);P['tex']=2
shadow=ctx.program(vertex_shader='#version 430\nin vec3 pos;uniform mat4 L;void main(){gl_Position=L*vec4(pos,1.);}',fragment_shader='#version 430\nvoid main(){}')
smap=clamp(ctx.depth_texture((4096,4096)))
sfb=ctx.framebuffer(depth_attachment=smap);sfb.use();sfb.clear(depth=1)
def unit(v):return v/np.linalg.norm(v)
z=unit(np.array([-.207,1.,.168]));x=unit(np.cross(z,[0,0,1]));y=np.cross(x,z)
L=np.eye(4);L[:3,:3]=np.array([x/39,y/32,-z/135]);L[:3,3]=-L[:3,:3]@np.array([0,36,4])
mat(shadow,'L',L);mat(P,'L',L)
ctx.enable(gl.DEPTH_TEST)
objs={}
for k in ['harbour','canal','dust','horizon','flock','garden','ridge','meridian','ring','wild','cave','gate','door','festival','wing0','wing1','whale','carving','inlay','palace','cascades','maples']:
 a=np.load((U if k in ('cave','gate','door') else C if k in ('wild','harbour','canal','dust','horizon','flock','garden','ridge','palace','meridian','ring','cascades') else H0)/(k+'.npz'))
 vv=a['v'];ii=a['idx']
 if k=='cave':ii=ii[vv[ii[:,0],9]!=17]
 if k=='whale':
  ii=ii[~((vv[ii[:,0],9]==31)&(vv[ii[:,0],6]>.08))]
 if k=='wild':
  ii=ii[~((vv[ii[:,0],9]==11)&(vv[ii[:,0],1]<7))]
 if k=='door':
  ii=ii[~np.any((ii>=12904)&(ii<13672),axis=1)];vv[11814:12904,2]+=.213
 if k=='inlay':vv[8776:9856,2]+=.213
 if k=='wild':ii=ii[vv[ii[:,0],9]!=12]
 vb=ctx.buffer(vv.tobytes());ib=ctx.buffer(ii.tobytes())
 objs[k]=ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')],ib)
 if k=='whale':
  sea=vb;W0=a['v'];cycle=np.load(H0/'swim.npy')
 if k in ('palace','wild','meridian','ridge'):ctx.vertex_array(shadow,[(vb,'3f 28x','pos')],ib).render()
mat(vol,'L',L);vol['shadow']=3;smap.use(3);P['depthSun']=3
a=np.load(C/'actor.npz');col=a['col'];nv=len(col)
buf=ctx.buffer(reserve=nv*24,dynamic=True)
hero=ctx.vertex_array(P,[(buf,'3f 3f','pos','nrm'),(ctx.buffer(col.tobytes()),'3f 1f','col','id')],ctx.buffer(a['idx'].tobytes()))
draft=not (C/'camera.npy').exists()
cut=np.load((D.parent/'Opal/cache' if draft else C)/'camera.npy')
from optics import shots
cut=shots(cut)
from drone import FIRST,LAST,EXTRA,route
course=route(cut)
timeline=np.vstack([cut[:FIRST-1,:19],course,cut[LAST-EXTRA:,:19]])
np.save(C/'shots.npy',timeline)
if draft:print('DRAFT CAMERA',flush=True)
if sys.argv[2]=='film':assert not draft and (C/'grip.bin').exists()
from touch import tilted
if (C/'grip.npz').exists():
 grip=np.load(C/'grip.npz')
 contact=ctx.buffer(reserve=len(grip['col'])*24,dynamic=True)
 held=ctx.vertex_array(P,[(contact,'3f 3f','pos','nrm'),(ctx.buffer(grip['col'].tobytes()),'3f 1f','col','id')],ctx.buffer(grip['idx'].tobytes()))
 gripPos=np.memmap(C/'grip.bin',mode='r',dtype='f4',shape=(92,len(grip['col']),6))
pose=np.memmap(C/'actor.bin',mode='r',dtype='f4',shape=(1824,nv,6))
W=int(sys.argv[1]);H=W*9//16
color=clamp(ctx.texture((W,H),4,dtype='f2'));depth=clamp(ctx.depth_texture((W,H)));depth.compare_func=''
depth.filter=(gl.NEAREST,gl.NEAREST)
resolved=ctx.framebuffer([color],depth);samples=int(os.getenv('AA','4'));fb=ctx.framebuffer([ctx.renderbuffer((W,H),4,samples=samples,dtype='f2')],ctx.depth_renderbuffer((W,H),samples=samples)) if samples else resolved;final=ctx.simple_framebuffer((W,H),components=4,dtype='f1')
post['img']=4;post['zbuf']=5;post['mist']=6
mist=clamp(ctx.texture((W//4,H//4),4,dtype='f2'));vf=ctx.framebuffer([mist])
mirror=clamp(ctx.texture((W//2,H//2),4,dtype='f2'))
reflect=ctx.framebuffer([mirror],ctx.depth_renderbuffer((W//2,H//2)))
reflect.use();reflect.clear();mirror.build_mipmaps(max_level=4);mirror.use(9);P['mirror']=9
def draw(frame):
 fly=FIRST<=frame<=LAST
 i=(828+int((frame-FIRST)*152/(LAST-FIRST))) if fly else frame-EXTRA if frame>LAST else frame
 for j in range(1000):
  if cut[i-1,15]!=0 or np.any(cut[i-1,:15]):break
  time.sleep(.5)
 else:raise RuntimeError('Missing camera at '+str(i))
 info=cut[i-1];M=info[:16].reshape(4,4);camera=tuple(info[16:19]);T=info[19:35].reshape(4,4);tm=(i-1)/48
 if fly:
  tm=(827.+(frame-FIRST)*152./(LAST-FIRST))/48
  flight=course[frame-FIRST];M=flight[:16].reshape(4,4);camera=tuple(flight[16:19])
 fb.use();fb.clear(depth=1)
 ctx.disable(gl.DEPTH_TEST)
 mat(sky,'inv',np.linalg.inv(M));sky['eye']=camera
 quad.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 mat(P,'M',M);mat(P,'T',np.eye(4));P['eye']=camera;P['tm']=tm
 for j,k in enumerate(['root','footA','footB']):P[k]=tuple(info[35+j*3:38+j*3])
 P['clockTime']=(frame-1)/48.
 P['guide']=tuple(matrix(tm,'wing0')[:3,3])
 if fly and camera[1]>31:
  reflect.use();reflect.clear(.073,.194,.25,1,depth=1)
  rev=np.diag([1.,1.,-1.,1.]);rev[2,3]=5.90
  mat(P,'M',M@rev);P['eye']=(camera[0],camera[1],5.9-camera[2])
  objs['harbour'].render()
  fb.use();mat(P,'M',M);P['eye']=camera
  mirror.build_mipmaps(max_level=4);mirror.use(9)
 if i<313 or 498<=i<=740:
  reflect.use();reflect.clear(depth=1)
  mat(P,'M',M@np.diag([1,1,-1,1]));P['eye']=(camera[0],camera[1],-camera[2])
  if not draft or np.any(pose[i-1,0]):buf.write(pose[i-1]);hero.render()
  objs['gate'].render();objs['carving'].render()
  mat(P,'T',T);objs['door'].render();objs['inlay'].render()
  fb.use();mat(P,'T',np.eye(4));mat(P,'M',M);P['eye']=camera
  mirror.build_mipmaps(max_level=4);mirror.use(9)
 if 406<=i<=497 and 'gripPos' in globals():
  contact.write(gripPos[i-406]);held.render()
 elif (i<=864 and not fly) or i>=1345:
  if draft and not np.any(pose[i-1,0]):
   vv=np.load(D.parent/'Pearl/frame1.npy');vv[:,1]+=info[36];buf.write(vv.astype('f4'))
  else:buf.write(pose[i-1])
  hero.render()
 if (i<885 and not fly) or i>=1345:
  objs['gate'].render();objs['cave'].render();objs['carving'].render();objs['garden'].render()
  if i<313 or i>=498:objs['dust'].render()
  mat(P,'T',T);objs['door'].render();objs['inlay'].render();mat(P,'T',T@tilted(i));objs['ring'].render();mat(P,'T',np.eye(4))
 if i<313 or (497<i<1609 and not fly):objs['maples'].render()
 if 455<i<1609:
  if camera[1]<53:
   objs['palace'].render();objs['meridian'].render();objs['cascades'].render();objs['ridge'].render();objs['flock'].render()
  objs['wild'].render();objs['horizon'].render()
  if 498<=i<1609:
   objs['harbour'].render()
   if camera[1]>31:objs['canal'].render()
  mat(P,'T',matrix(tm,'festival'));objs['festival'].render()
  if i>=687 and (not fly or camera[1]<16):
   phase=tm*48/15;j=int(phase)%16;t=phase%1
   W0[:,:6]=cycle[j]*(1-t)+cycle[(j+1)%16]*t
   sea.write(W0);mat(P,'T',matrix(tm,'whale'));objs['whale'].render()
 pos=matrix(tm,'wing0')[:,3]
 if (i<930 and not fly) or i>=1609:
  for name in ['wing0','wing1']:
   mat(P,'T',matrix(tm,name));objs[name].render()
 spot=M@pos;pt=spot[:2]/max(.001,spot[3])*.5+.5
 power=.39 if (i<930 and not fly) or i>=1609 else 0.
 if i>400 and i<478:power=.06
 post['source']=(float(pt[0]),float(pt[1]),power if spot[3]>0 else 0.)
 ctx.disable(gl.DEPTH_TEST)
 if samples:ctx.copy_framebuffer(resolved,fb)
 depth.use(5)
 if 497<i<1609:
  vf.use();vol['tm']=(frame-1)/48.;vol['eye']=camera;mat(vol,'inv',np.linalg.inv(M));vpass.render(vertices=3)
 mist.use(6)
 color.build_mipmaps(max_level=5);color.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);color.use(4);depth.use(5)
 final.use();post['tm']=tm;finish.render(vertices=3)
 return final.read(components=4)
def still(raw,i):
 im=Image.frombytes('RGBA',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
 im.save(D/'check'/('%d-%d.jpg'%(W,i)),quality=96,subsampling=0)
now=time.perf_counter()
if sys.argv[2] in ('film','pickup'):
 ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','48','-i','pipe:0','-i',str(D/'River.wav'),'-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-maxrate','125M','-bufsize','200M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(D.parent/'Tide-4K.mp4')]
 start,end=1,2689
 if sys.argv[2]=='pickup':
  start,end=map(int,sys.argv[3:5]);cmd[-1]=str(C/('pick%d.mp4'%start))
  cmd=cmd[:cmd.index('pipe:0')+1]+cmd[cmd.index('-vf'):cmd.index('-c:a')]+['-an',cmd[-1]]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(start,end):
  raw=draw(i);proc.stdin.write(raw)
  if i in (109,344,437,458,490,562,743,823,947,1120,1233,1375,1521,1640,1818,2004,2360,2586):still(raw,i)
  if i%48==0:print(i,round(time.perf_counter()-now,1),flush=True)
 proc.stdin.close();assert proc.wait()==0
else:
 for i in map(int,sys.argv[2:]):
  raw=draw(i);still(raw,i);print(i,time.perf_counter()-now,flush=True)

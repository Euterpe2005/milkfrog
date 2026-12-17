import sys,time,subprocess,os
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'UHD'/'tools'))
from flight import matrix
import moderngl as gl
C=D/'cache';U=D.parent/'UHD'/'cache'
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
 file=C/'sky.bin'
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
for k in ['wild','cave','gate','door','festival','wing0','wing1','whale','carving','inlay','palace']:
 a=np.load((U if k in ('wild','cave','gate','door') else C)/(k+'.npz'));vb=ctx.buffer(a['v'].tobytes());ib=ctx.buffer(a['idx'].tobytes())
 objs[k]=ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')],ib)
 if k=='whale':
  sea=vb;W0=a['v'];cycle=np.load(C/'swim.npy')
 if k in ('palace','wild'):ctx.vertex_array(shadow,[(vb,'3f 28x','pos')],ib).render()
smap.use(3);P['depthSun']=3
a=np.load(C/'actor.npz');col=a['col'];nv=len(col)
buf=ctx.buffer(reserve=nv*24,dynamic=True)
hero=ctx.vertex_array(P,[(buf,'3f 3f','pos','nrm'),(ctx.buffer(col.tobytes()),'3f 1f','col','id')],ctx.buffer(a['idx'].tobytes()))
cut=np.zeros((1824,44))
def shot(id,loc,tar,lens):
 z=unit(np.array(loc)-np.array(tar));x=unit(np.cross([0,0,1],z));y=np.cross(z,x);M=np.eye(4)
 M[:3,:3]=np.array([x,y,z]);M[:3,3]=-M[:3,:3]@loc
 F=lens/18
 proj=np.array([[F,0,0,0],[0,F*16/9,0,0],[0,0,-1.000173,-.090008],[0,0,-1,0]])
 cut[i-1]=np.load(C/'sample741.npy')
 cut[i-1,:16]=(proj@M).ravel();cut[i-1,16:19]=loc
from math import sin,pi
for i in map(int,sys.argv[2:]):
 if (C/f'sample{i}.npy').exists():cut[i-1]=np.load(C/f'sample{i}.npy')
 elif i<406:
  t=(i-313)/93;shot(5,(1.21-.23*t,-1.67+.34*t,1.36+.45*t),(.67-.24*t,-.2,1.56+.26*t),56+3*t);cut[i-1,19:35]=np.eye(4).ravel()
 elif i<981:
  t=(i-738)/243;shot(3,(-.11+1.51*sin(t*pi*.72),.18+9.5*t,2.32+2.74*sin(t*pi*.56)),(.03-1.65*t,5.71+14.5*t,2.07+3.88*sin(t*pi*.52)),23-2.75*t)
 elif i<1345:
  t=(i-981)/364;shot(6,(-6.63+7.8*t,11.69+4.73*t,4.13+3.04*t),(-11.1+15.4*t,31.5,7.52+6.62*t),30.5-5.5*t)
 else:
  t=(i-1345)/264;shot(7,(-.63+.68*t,1.59-1.54*t,.76+.65*t),(.15+t*1.68,8.46,2.78+1.15*t),19.5-2.65*t)
pose=np.memmap(C/'actor.bin',mode='r',dtype='f4',shape=(max(map(int,sys.argv[2:])),nv,6))
W=int(sys.argv[1]);H=W*9//16
color=clamp(ctx.texture((W,H),4,dtype='f2'));depth=clamp(ctx.depth_texture((W,H)));depth.compare_func=''
depth.filter=(gl.NEAREST,gl.NEAREST)
fb=ctx.framebuffer([color],depth);final=ctx.simple_framebuffer((W,H),components=4,dtype='f1')
post['img']=4;post['zbuf']=5;post['mist']=6
mist=clamp(ctx.texture((W//4,H//4),4,dtype='f2'));vf=ctx.framebuffer([mist])
def draw(i):
 info=cut[i-1];M=info[:16].reshape(4,4);camera=tuple(info[16:19]);T=info[19:35].reshape(4,4);tm=(i-1)/48
 fb.use();fb.clear(depth=1)
 ctx.disable(gl.DEPTH_TEST)
 mat(sky,'inv',np.linalg.inv(M));sky['eye']=camera
 quad.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 mat(P,'M',M);mat(P,'T',np.eye(4));P['eye']=camera;P['tm']=tm
 for j,k in enumerate(['root','footA','footB']):P[k]=tuple(info[35+j*3:38+j*3])
 if i<=980 or i>=1345:
  buf.write(pose[i-1]);hero.render()
 if i<885 or i>=1345:
  objs['gate'].render();objs['cave'].render();objs['carving'].render()
  mat(P,'T',T);objs['door'].render();objs['inlay'].render();mat(P,'T',np.eye(4))
 if 455<i<1609:
  objs['palace'].render();objs['wild'].render()
  mat(P,'T',matrix(tm,'festival'));objs['festival'].render()
  if i>=687:
   phase=(i-1)/15;j=int(phase)%16;t=phase%1
   W0[:,:6]=cycle[j]*(1-t)+cycle[(j+1)%16]*t
   sea.write(W0);mat(P,'T',matrix(tm,'whale'));objs['whale'].render()
 pos=matrix(tm,'wing0')[:,3]
 if i<930 or i>=1609:
  for name in ['wing0','wing1']:
   mat(P,'T',matrix(tm,name));objs[name].render()
 spot=M@pos;pt=spot[:2]/max(.001,spot[3])*.5+.5
 power=.39 if i<930 or i>=1609 else 0.
 if i>400 and i<478:power=.06
 post['source']=(float(pt[0]),float(pt[1]),power if spot[3]>0 else 0.)
 ctx.disable(gl.DEPTH_TEST)
 depth.use(5)
 if 497<i<1609:
  vf.use();vol['tm']=tm;vol['eye']=camera;mat(vol,'inv',np.linalg.inv(M));vpass.render(vertices=3)
 mist.use(6)
 color.build_mipmaps(max_level=5);color.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);color.use(4);depth.use(5)
 final.use();post['tm']=tm;finish.render(vertices=3)
 return final.read(components=4)
def still(raw,i):
 im=Image.frombytes('RGBA',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
 im.save(D/'check'/('%d-%d.jpg'%(W,i)),quality=96,subsampling=0)
now=time.perf_counter()
if sys.argv[2]=='film':
 ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','48','-i','pipe:0','-i',str(D/'Sky.wav'),'-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-maxrate','125M','-bufsize','200M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(D.parent/'Horizon-4K.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(1,1825):
  raw=draw(i);proc.stdin.write(raw)
  if i in (58,221,344,471,577,713,876,967,1173,1248,1491,1694,1781):still(raw,i)
  if i%24==0:print(i,round(time.perf_counter()-now,1),flush=True)
 proc.stdin.close();assert proc.wait()==0
else:
 for i in map(int,sys.argv[2:]):
  raw=draw(i);still(raw,i);print(i,time.perf_counter()-now,flush=True)

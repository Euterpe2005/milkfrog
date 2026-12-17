import sys,time,subprocess,os
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'UHD'/'tools'))
import moderngl as gl
C=D.parent/'UHD'/'cache';Q=D/'cache'
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],flush=True)
def src(name):return (D.parent/'UHD'/(name+'.glsl')).read_text(encoding='utf-8-sig')
def screen(name):
 pr=ctx.program(vertex_shader=src('screen'),fragment_shader=src(name))
 return pr,ctx.vertex_array(pr,[])
def clamp(t):
 t.repeat_x=t.repeat_y=False;return t
def mat(pr,k,a):pr[k].write(np.ascontiguousarray(a.T,'f4').tobytes())
def setup():
 v=ctx.texture3d((128,128,128),1,(C/'vapor.bin').read_bytes())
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
cloud=setup();cloud.use(1);sky['clouds']=1
tx=ctx.texture((1024,1024),4,(C/'noise.bin').read_bytes());tx.build_mipmaps();tx.use(2);P['tex']=2
shadow=ctx.program(vertex_shader='#version 430\nin vec3 pos;uniform mat4 L;void main(){gl_Position=L*vec4(pos,1.);}',fragment_shader='#version 430\nvoid main(){}')
smap=clamp(ctx.depth_texture((4096,4096)))
sfb=ctx.framebuffer(depth_attachment=smap);sfb.use();sfb.clear(depth=1)
def unit(v):return v/np.linalg.norm(v)
z=unit(np.array([-.207,1.,.168]));x=unit(np.cross(z,[0,0,1]));y=np.cross(x,z)
L=np.eye(4);L[:3,:3]=np.array([x/39,y/32,-z/135]);L[:3,3]=-L[:3,:3]@np.array([0,36,4])
mat(shadow,'L',L);mat(P,'L',L)
ctx.enable(gl.DEPTH_TEST)
objs={}
for k in ['wild','cave','gate','door']:
 a=np.load(C/(k+'.npz'));vb=ctx.buffer(a['v'].tobytes());ib=ctx.buffer(a['idx'].tobytes())
 objs[k]=ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')],ib)
 if k=='wild':ctx.vertex_array(shadow,[(vb,'3f 28x','pos')],ib).render()
smap.use(3);P['depthSun']=3
a=np.load(Q/'actor.npz');col=a['col'];nv=len(col)
buf=ctx.buffer(reserve=nv*24,dynamic=True)
hero=ctx.vertex_array(P,[(buf,'3f 3f','pos','nrm'),(ctx.buffer(col.tobytes()),'3f 1f','col','id')],ctx.buffer(a['idx'].tobytes()))
cut=np.zeros((1824,44))
for f in map(int,sys.argv[2:]):cut[f-1]=np.load(Q/f'sample{f}.npy')
pose=np.memmap(Q/'actor.bin',mode='r',dtype='f4',shape=(max(map(int,sys.argv[2:])),nv,6))
W=int(sys.argv[1]);H=W*9//16
color=clamp(ctx.texture((W,H),4,dtype='f2'));depth=clamp(ctx.depth_texture((W,H)));depth.compare_func=''
depth.filter=(gl.NEAREST,gl.NEAREST)
fb=ctx.framebuffer([color],depth);final=ctx.simple_framebuffer((W,H),components=4,dtype='f1')
post['img']=4;post['zbuf']=5
def draw(i):
 info=cut[i-1];M=info[:16].reshape(4,4);camera=tuple(info[16:19]);T=info[19:35].reshape(4,4);tm=(i-1)/48
 fb.use();fb.clear(depth=1)
 ctx.disable(gl.DEPTH_TEST)
 mat(sky,'inv',np.linalg.inv(M));sky['eye']=camera
 quad.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 mat(P,'M',M);mat(P,'T',np.eye(4));P['eye']=camera;P['tm']=tm
 for j,k in enumerate(['root','footA','footB']):P[k]=tuple(info[35+j*3:38+j*3])
 buf.write(pose[i-1]);hero.render()
 if i<580 or i>680:
  objs['gate'].render();objs['cave'].render()
  mat(P,'T',T);objs['door'].render();mat(P,'T',np.eye(4))
 if 258<i<681:objs['wild'].render()
 ctx.disable(gl.DEPTH_TEST)
 color.build_mipmaps(max_level=5);color.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);color.use(4);depth.use(5)
 final.use();post['tm']=tm;finish.render(vertices=3)
 return final.read(components=4)
def still(raw,i):
 im=Image.frombytes('RGBA',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
 im.save(D/'check'/('%d-%d.jpg'%(W,i)),quality=96,subsampling=0)
now=time.perf_counter()
if sys.argv[2]=='film':
 ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','48','-i','pipe:0','-i',str(D/'River.wav'),'-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','15','-b:v','0','-maxrate','125M','-bufsize','200M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(D.parent/'RiverOfLight-4K.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(1,865):
  raw=draw(i);proc.stdin.write(raw)
  if i in (51,183,273,352,449,551,662,717,864):still(raw,i)
  if i%24==0:print(i,round(time.perf_counter()-now,1),flush=True)
 proc.stdin.close();assert proc.wait()==0
else:
 for i in map(int,sys.argv[2:]):
  raw=draw(i);still(raw,i);print(i,time.perf_counter()-now,flush=True)

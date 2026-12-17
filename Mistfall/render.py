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
 size=(8192,2816)
 t=clamp(ctx.texture(size,4,dtype='f2'))
 t.repeat_x=True
 file=C/'firmament.bin'
 if file.exists() and file.stat().st_size==size[0]*size[1]*8 and file.stat().st_mtime>=(D/'sky.glsl').stat().st_mtime:t.write(file.read_bytes())
 else:
  s,vs=screen('sky');f=ctx.framebuffer([t]);f.use();v.use(0);s['vapor']=0
  for y in range(0,size[1],128):
   ctx.scissor=(0,y,size[0],128);vs.render(vertices=3);ctx.finish()
  ctx.scissor=None;temp=C/('firmament-'+str(os.getpid())+'.bin');temp.write_bytes(t.read());os.replace(temp,file)
 return t
P=ctx.program(vertex_shader=src('vertex'),fragment_shader=src('fragment'))
sky,quad=screen('back')
post,finish=screen('post')
vol,vpass=screen('mist');vol['zbuf']=5;vol['vapor']=7;vapor=ctx.texture3d((128,128,128),1,(U/'vapor.bin').read_bytes());vapor.use(7);P["vapor"]=7;vapor.build_mipmaps()
banks=ctx.texture3d((128,128,128),4,(C/'billow.bin').read_bytes())
banks.use(10);vol['billowTex']=10;P['billowTex']=10
cloud=setup();cloud.use(1);sky['clouds']=1;sky['vapor']=7
from tiling import tile
tx=ctx.texture((1024,1024),4,tile(U/'noise.bin').tobytes());tx.build_mipmaps();tx.use(2);P['tex']=2
bounce=ctx.texture3d((384,512,160),1,(C/'bounce.bin').read_bytes())
bounce.repeat_x=bounce.repeat_y=bounce.repeat_z=False
bounce.use(8);P['bounce']=8
shadow=ctx.program(vertex_shader='#version 430\nin vec3 pos;uniform mat4 L;void main(){gl_Position=L*vec4(pos,1.);}',fragment_shader='#version 430\nvoid main(){}')
smap=clamp(ctx.depth_texture((6144,6144)))
sfb=ctx.framebuffer(depth_attachment=smap);sfb.use();sfb.clear(depth=1)
def unit(v):return v/np.linalg.norm(v)
z=unit(np.array([-.207,1.,.168]));x=unit(np.cross(z,[0,0,1]));y=np.cross(x,z)
L=np.eye(4);L[:3,:3]=np.array([x/69,y/45,-z/174]);L[:3,3]=-L[:3,:3]@np.array([-9,68,8])
mat(shadow,'L',L);mat(P,'L',L)
ctx.enable(gl.DEPTH_TEST)
def set_light(bindings,name,nv):
 cache=C/('light-'+name+'.npz')
 if os.environ.get('NO_INDIRECT') or not cache.is_file():return
 with np.load(cache) as data:
  baked=data['light']
 assert baked.shape==(nv,4),(name,baked.shape,nv)
 bindings.append((ctx.buffer(baked.tobytes()),'4f1','illum'))
objs={}
def load_spray(high):
 from spindrift import particles
 vb=ctx.buffer(particles(high).tobytes())
 objs['drizzle']=ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')])
if __name__=='__main__':load_spray(False)
for k in (['flock','whale'] if __name__!='__main__' else ['green-soundings','soundings','quays','harbour','canal','dust','horizon','flock','bower','ridge','meridian','ring','wild','cave','gate','door','festival','aurelia','wing0','wing1','whale','carving','inlay','palace','cascades','acer']):
 key='cranes' if k=='flock' else k
 a=np.load((U if k in ('cave','gate','door') else C if k in ('wild','green-soundings','soundings','quays','harbour','canal','dust','horizon','flock','bower','ridge','palace','meridian','ring','cascades','whale','wing0','wing1','aurelia','acer') else H0)/(key+'.npz'))
 vv=a['v'];ii=a['idx']
 if k=='soundings':
  from forest import smooth_rock
  smooth_rock(vv)
 if k=='cave':ii=ii[~np.isin(vv[ii[:,0],9],[11,15,17])]
 if k=='wild':
  ii=ii[~((vv[ii[:,0],9]==11)&(vv[ii[:,0],1]<7))]
 if k=='door':
  ii=ii[~np.any((ii>=12904)&(ii<13672),axis=1)];vv[11814:12904,2]+=.213
 if k=='inlay':vv[8776:9856,2]+=.213
 if k=='wild':ii=ii[vv[ii[:,0],9]!=12]
 vb=ctx.buffer(vv.tobytes());ib=ctx.buffer(ii.tobytes())
 bindings=[(vb,'3f 3f 3f 1f','pos','nrm','col','id')]
 set_light(bindings,k,len(vv))
 if 'flight' in a:bindings.append((ctx.buffer(a['flight'].tobytes()),'3f','pivot'))
 if 'leafuv' in a:bindings.append((ctx.buffer((a['leafuv'].astype('f4')/127.).tobytes()),'3f','pivot'))
 if 'rigs' in a:
  pivots=np.zeros((len(vv),3),'f4')
  for i1,i2,j1,j2,x,y,z in a['rigs']:
   pivots[int(i1):int(i2)]=pivots[int(j1):int(j2)]=[x,y,z]
  bindings.append((ctx.buffer(pivots.tobytes()),'3f','pivot'))
 objs[k]=ctx.vertex_array(P,bindings,ib)
 if k in ('palace','wild','meridian','ridge','harbour','quays','acer'):ctx.vertex_array(shadow,[(vb,'3f 28x','pos')],ib).render()
mat(vol,'L',L);vol['shadow']=3;smap.use(3);P['depthSun']=3
a=np.load(C/'actor.npz');col=a['col'];nv=len(col)
buf=ctx.buffer(reserve=nv*24,dynamic=True)
def character(vertices,col,ids,cache):
 anchors=np.asarray(np.memmap(cache,mode='r',dtype='f4',shape=(len(col),6))[:,:3]).copy()
 return ctx.vertex_array(P,[(vertices,'3f 3f','pos','nrm'),(ctx.buffer(col.tobytes()),'3f 1f','col','id'),(ctx.buffer(anchors.tobytes()),'3f','pivot')],ctx.buffer(ids.tobytes()))
if __name__=='__main__' and (D.parent/'Tide/cache/actor.bin').exists():
 hero=character(buf,col,a['idx'],D.parent/'Tide/cache/actor.bin')
draft=not (C/'camera.npy').exists()
cut=np.load((D.parent/'Opal/cache' if draft else C)/'camera.npy')
from ocean import valley,swim
from optics import shots
cut=shots(cut)
from drone import FIRST,LAST,EXTRA,route,stabilize,SUMMIT
course=stabilize(cut,route(cut))
timeline=np.vstack([cut[:FIRST-1,:19],course,cut[LAST-EXTRA:,:19]])
from cut import refine
timeline=refine(timeline)
if __name__=='__main__':np.save(C/'shots.npy',timeline)
if draft:print('DRAFT CAMERA',flush=True)
if sys.argv[2]=='film':raise SystemExit('For the 9288-frame cut use release.py after rendering all segments. See README.md.')
from touch import tilted
if __name__=='__main__' and (C/'grip.npz').exists() and (C/'grip.bin').exists():
 grip=np.load(C/'grip.npz')
 contact=ctx.buffer(reserve=len(grip['col'])*24,dynamic=True)
 held=character(contact,grip['col'],grip['idx'],C/'grip.bin')
 gripPos=np.memmap(C/'grip.bin',mode='r',dtype='f4',shape=(92,len(grip['col']),6))
pose=np.memmap(D.parent/'Tide/cache/actor.bin',mode='r',dtype='f4',shape=(1824,nv,6)) if __name__=='__main__' and (D.parent/'Tide/cache/actor.bin').exists() else None
W=int(sys.argv[1]);H=W*9//16
color=clamp(ctx.texture((W,H),4,dtype='f2'));depth=clamp(ctx.depth_texture((W,H)));depth.compare_func=''
depth.filter=(gl.NEAREST,gl.NEAREST)
resolved=ctx.framebuffer([color],depth);samples=int(os.getenv('AA','4'));fb=ctx.framebuffer([ctx.renderbuffer((W,H),4,samples=samples,dtype='f2')],ctx.depth_renderbuffer((W,H),samples=samples)) if samples else resolved;final=ctx.framebuffer([ctx.texture((W,H),4,dtype='f2')])
post['img']=4;post['zbuf']=5;post['mist']=6
fogScale=2 if (__name__!='__main__' and sys.argv[2]=='5') else 3
mist=clamp(ctx.texture((W//fogScale,H//fogScale),4,dtype='f2'));vf=ctx.framebuffer([mist])
mirror=clamp(ctx.texture((W//2,H//2),4,dtype='f2'))
reflect=ctx.framebuffer([mirror],ctx.depth_renderbuffer((W//2,H//2)))
reflect.use();reflect.clear();mirror.build_mipmaps(max_level=4);mirror.use(9);P['mirror']=9;P['pondLife']=11;mirror.use(11)
from release import ease,focus
def setup_lens(frame,sequence,table,idx,sample):
 if sample is None:
  row=table[idx];drift=row-table[max(0,idx-1)]
  tag=frame;sub=0.;m=0;count=1
  length,aperture=focus(frame,sequence)
 else:
  row,drift,tag,sub,length,aperture,m,count=sample
  if sequence==6:tag-=6044
 pos=row[16:19]
 M=row[:16].reshape(4,4).copy()
 if tag!=frame:
  # Rebuild the extrinsic transform. A linear combination of two view
  # matrices would skew the image in a long transition.
  z=-unit(M[3,:3]);x=unit(np.cross([0.,0.,1.],z));y=np.cross(z,x)
  lens=np.linalg.norm(M[0,:3])
  M[:,:3]=np.array([x*lens,y*lens*16./9.,-1.00017309*z,-z])
  M[:,3]=-M[:,:3]@pos
  M[2,3]-=.09000779
 if count>1:
  jx,jy=([(-.18,-.22),(.18,.22)] if count==2 else [(-.24,-.13),(.19,-.11),(.05,.24)])[m%min(count,3)]
  M[0]+=M[3]*(2*jx/W);M[1]+=M[3]*(2*jy/H)
 post['weight']=1./count
 post['focusAt']=float(length);post['iris']=float(aperture)
 post['shutter']=(.30/count if tag==frame else 0.)
 if frame in (1,313,406,498,9073,3029) or (sample is None and frame in (2401,3745,4897,5281,6097,6349,6577,6949,7441)):post['shutter']=0.
 mat(post,'reproject',(M-drift[:16].reshape(4,4))@np.linalg.inv(M))
 return M,tuple(pos),sub,tag,m,count
def veil_spray():
 # Only opaque matter occludes the atmosphere. Translucent particles
 # depth-test against the waterfall without punching holes in its fog.
 mat(P,'T',np.eye(4))
 fb.depth_mask=False
 ctx.enable(gl.BLEND)
 ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
 objs['drizzle'].render()
 ctx.disable(gl.BLEND)
 fb.depth_mask=True
def expose(m,count):
 final.use()
 if not m:final.clear()
 if count>1:
  ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE)
 finish.render(vertices=3)
 if count>1:ctx.disable(gl.BLEND)
 if m==count-1:return final.read(components=4,dtype='f1')
def draw(frame,sample=None):
 fly=FIRST<=frame<=LAST
 i=(828+int((frame-FIRST)*152/(LAST-FIRST))) if fly else frame-EXTRA if frame>LAST else frame
 for j in range(1000):
  if cut[i-1,15]!=0 or np.any(cut[i-1,:15]):break
  time.sleep(.5)
 else:raise RuntimeError('Missing camera at '+str(i))
 info=cut[i-1];T=info[19:35].reshape(4,4)
 M,camera,sub,tag,m,count=setup_lens(frame,0 if frame<=2400 else 6,timeline,frame-1,sample)
 if tag<313 or (498<=tag<780):
  center=info[35:38]+np.array([0.,0.,1.31])
  distance=float(np.dot(center-np.asarray(camera),M[3,:3]))
  approach=ease((tag-565.)/153.) if tag>=498 else 0.
  post['focusAt']=float(max(1.38,distance)+approach**3*10.)
  post['iris']=float(.68*(1.-ease((tag-565.)/158.))) if tag>=498 else .78
 take=i if tag==frame else tag if tag<=2400 else tag-EXTRA
 tm=(i-1+sub)/48
 now=(frame-1+sub)/48
 if 453<=i<=764:
  T=T+abs(sub)*(cut[i-1+int(np.sign(sub)),19:35].reshape(4,4)-T)
 def actor_pose(data,id,lo,hi):
  if not sub or id<=lo or id>=hi or id in (863,1344):return data[id]
  side=1 if sub>0 else -1
  return data[id]+abs(sub)*(data[id+side]-data[id])
 if fly:
  tm=(827.+(frame+sub-FIRST)*152./(LAST-FIRST))/48
 # Shared world time, shot-specific lens and light. The replayed camera
 # starts behind the cut, fully lit, while the outgoing camera keeps moving.
 look=tm
 if take<313:look=min(tm,6.47)
 elif take<=405:look=max(6.51,min(8.419,tm))
 elif take<=497:look=max(8.441,min(10.338,tm))
 elif take<1609:look=max(10.36,min(33.47,tm))
 else:look=max(33.51,tm)
 fb.use();fb.clear(depth=1)
 ctx.disable(gl.DEPTH_TEST)
 mat(sky,'inv',np.linalg.inv(M));sky['eye']=camera;sky['weather']=now+(6044./48. if frame>2400 else 0.)
 quad.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 mat(P,'M',M);mat(P,'T',np.eye(4));P['eye']=camera;P['tm']=look
 for j,k in enumerate(['root','footA','footB']):P[k]=tuple(info[35+j*3:38+j*3])
 P['vista']=ease((frame-1675.)/279.) if fly else 0.
 P['clockTime']=now
 P['guide']=tuple(matrix(tm,'wing0')[:3,3])
 if fly and camera[1]>31:
  reflect.use();reflect.clear(.073,.194,.25,1,depth=1)
  rev=np.diag([1.,1.,-1.,1.]);rev[2,3]=5.90
  mat(P,'M',M@rev);P['eye']=(camera[0],camera[1],5.9-camera[2])
  objs['harbour'].render();objs['quays'].render()
  if 1300<frame<=LAST:objs['soundings'].render();objs['green-soundings'].render()
  fb.use();mat(P,'M',M);P['eye']=camera
  mirror.build_mipmaps(max_level=4);mirror.use(9)
 if take<313 or 498<=take<=757:
  reflect.use();reflect.clear(depth=1)
  mat(P,'M',M@np.diag([1,1,-1,1]));P['eye']=(camera[0],camera[1],-camera[2])
  if not draft or np.any(pose[i-1,0]):buf.write(actor_pose(pose,i-1,0,1823));hero.render()
  objs['gate'].render();objs['carving'].render();objs['bower'].render()
  mat(P,'T',T);objs['door'].render();objs['inlay'].render()
  fb.use();mat(P,'T',np.eye(4));mat(P,'M',M);P['eye']=camera
  mirror.build_mipmaps(max_level=4);mirror.use(9)
 if 406<=take<=497 and i>=406 and 'gripPos' in globals():
  contact.write(actor_pose(gripPos,i-406,0,91));held.render()
 elif (i<=864 and not fly) or i>=1345:
  if draft and not np.any(pose[i-1,0]):
   vv=np.load(D.parent/'Pearl/frame1.npy');vv[:,1]+=info[36];buf.write(vv.astype('f4'))
  else:buf.write(actor_pose(pose,i-1,0,1823))
  hero.render()
 if (i<885 and not fly) or i>=1345:
  objs['gate'].render();objs['cave'].render();objs['carving'].render();objs['bower'].render()
  if take<313 or take>=498:objs['dust'].render()
  mat(P,'T',T);objs['door'].render();objs['inlay'].render();mat(P,'T',T@tilted(i));objs['ring'].render();mat(P,'T',np.eye(4))
 if take<313 or (497<take<1609 and not fly):objs['acer'].render()
 if 455<i and take<1609:
  if camera[1]<53 or fly:
   objs['palace'].render();objs['meridian'].render();objs['cascades'].render();objs['ridge'].render();objs['flock'].render()
  if not fly or frame<1468:objs['wild'].render()
  if not fly or frame<1468:objs['horizon'].render()
  else:
   V=np.eye(4);V[:3,:3]*=1.02;V[:3,3]=[12.-(frame+sub-SUMMIT)*.05,53.,9.]
   mat(P,'T',V);objs['flock'].render();mat(P,'T',np.eye(4))
  if 498<=i<1609:
   objs['harbour'].render();objs['quays'].render()
   if 1300<frame<=LAST:objs['soundings'].render();objs['green-soundings'].render()
   if camera[1]>31:objs['canal'].render()
  mat(P,'T',matrix(tm,'festival'));objs['festival'].render()
  if (601<=frame<1300 or frame>=2401):
   swim(P,((frame-1397 if frame>=2401 else frame-1)+sub)/48)
   mat(P,'T',valley(frame+sub));objs['whale'].render()
 if 497<take<1609 and camera[1]<41.:veil_spray()
 pos=matrix(tm,'wing0')[:,3]
 if (i<930 and not fly) or take>=1609:
  for name in ['wing0','wing1','aurelia']:
   mat(P,'T',matrix(tm,name));objs[name].render()
 spot=M@pos;pt=spot[:2]/max(.001,spot[3])*.5+.5
 power=.31*(1.-ease((i-744.)/76.)) if i<930 and not fly else .31 if take>=1609 else 0.
 power*=1.-.8*ease((i-379.)/22.)*(1.-ease((i-468.)/19.))
 post['source']=(float(pt[0]),float(pt[1]),power if spot[3]>0 else 0.)
 ctx.disable(gl.DEPTH_TEST)
 if samples:ctx.copy_framebuffer(resolved,fb)
 depth.use(5)
 if 497<take<1609:
  vf.use();vol['tm']=now;vol['eye']=camera;mat(vol,'inv',np.linalg.inv(M));vpass.render(vertices=3)
 mist.use(6)
 color.build_mipmaps(max_level=5);color.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);color.use(4);depth.use(5)
 post['tm']=look
 return expose(m,count)
def still(raw,i):
 im=Image.frombytes('RGBA',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
 im.save(D/'check'/('%d-%d.jpg'%(W,i)),quality=96,subsampling=0)
now=time.perf_counter()
if __name__!='__main__':pass
elif sys.argv[2]=='release':
 from release import film
 j=int(sys.argv[3]);assert j in (0,6)
 if pose is None or 'gripPos' not in globals():raise RuntimeError('Rebuild actor via rebake.py and touch.py first.')
 film(j,lambda f,s:draw(f-6044 if j else f,s),timeline,W,H)
elif sys.argv[2]=='pickup':
 ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','48','-i','pipe:0','-i',str(D/'River.wav'),'-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-maxrate','125M','-bufsize','200M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(D.parent/'Mistfall-4K.mp4')]
 start,end=1,3245
 if sys.argv[2]=='pickup':
  start,end=map(int,sys.argv[3:5]);cmd[-1]=str(C/('pick%d.mp4'%start))
  cmd=cmd[:cmd.index('pipe:0')+1]+cmd[cmd.index('-vf'):cmd.index('-c:a')]+['-an',cmd[-1]]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(start,end):
  raw=draw(i);proc.stdin.write(raw)
  if i in (109,344,437,458,490,562,743,823,947,989,1120,1233,1375,1521,1640,1818,1845,1980,2060,2132,2292,2648,2874):still(raw,i)
  if i%24==0:
   print(i,round(time.perf_counter()-now,1),flush=True)
   with (D/'check'/'progress.txt').open('a') as log:print(i,round(time.perf_counter()-now,1),file=log)
 proc.stdin.close();assert proc.wait()==0
else:
 for i in map(int,sys.argv[2:]):
  raw=draw(i);still(raw,i);print(i,time.perf_counter()-now,flush=True)

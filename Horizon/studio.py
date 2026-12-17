from pathlib import Path
import sys,time,subprocess,math
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent;C=D/'cache';U=D.parent/'UHD'/'cache'
sys.path.insert(0,str(D.parent/'UHD'/'tools'))
import moderngl as gl
ctx=gl.create_standalone_context(require=430)
vert=(D/'vertex.glsl').read_text(encoding='utf-8-sig')
base=(D/'screen.glsl').read_text(encoding='utf-8-sig')
P=ctx.program(vertex_shader=vert,fragment_shader="""#version 430
in vec3 p,n,c;
flat in int k;
out vec4 frag;
uniform vec3 camera,spot;
uniform float blend;
void main(){
 vec3 V=normalize(camera-p),N=normalize(n);if(dot(N,V)<0.)N=-N;
 vec3 L=normalize(vec3(.64,-.62,.92));
 float rim=pow(1.-max(0.,dot(N,V)),2.75);
 float key=clamp(.39+dot(N,L)*.61,0.,1.);
 vec3 al=c;
 if(k==4)discard;
 if(k==19||k==9||k==21)al=vec3(2.3,.71,.123);
 if(k==33)al=c*3.1;
 if(k==1)al*=vec3(1.,.82,.68);
 if(k==18||k==20||k==19||k==8||k==7||k==9||k==21)al=mix(vec3(.53,.423,.31),al,blend);
 vec3 light=vec3(1.11,.984,.82)*key*key+vec3(.149,.212,.298)*(.94+N.z*.67)+vec3(.59,.27,.098)*pow(max(0.,dot(N,normalize(vec3(-.21,.75,.43)))),2.);
 float h=pow(max(0.,dot(N,normalize(L+V))),58.);
 vec3 rgb=al*light+vec3(.22,.51,.78)*rim*.65+vec3(1.,.71,.31)*h*(k==8||k==18?.86:.108);
 if(k==33||k==19)rgb+=al*.47;
 if(k<=3)rgb*=.58+.42*smoothstep(0.,.37,p.z);
 frag=vec4(rgb,1.);
}""")
post=ctx.program(vertex_shader=base,fragment_shader="""#version 430
in vec2 uv;
uniform sampler2D picture,dist;
uniform vec2 ground,A,B;
uniform vec2 force;
uniform float fade;
out vec4 color;
void main(){
 vec2 f=(uv-.5)*vec2(1.77,1.);
 vec3 bg=mix(vec3(.006,.009,.017),vec3(.137,.189,.251),.73*exp(-2.64*dot(f,f)));
 vec2 g=(uv-ground)*vec2(1.777,7.);
 bg*=1.-.82*exp(-19.*dot(g,g));
 vec2 ga=(uv-A)*vec2(1.777,8.),gb=(uv-B)*vec2(1.777,8.);
 bg*=1.-.88*max(force.x*exp(-194.*dot(ga,ga)),force.y*exp(-194.*dot(gb,gb)));
 vec4 c=textureLod(picture,uv,0.);
 vec3 p=mix(bg,c.rgb,c.a);
 float z=texture(dist,uv).r;float ao=0.;
 vec2 a=vec2(.553,.833);
 for(int i=1;i<=18;i++){
  float d=z-texture(dist,uv+vec2(.00088,.00156)*a*float(i)).r;
  ao+=smoothstep(.00026,.0018,d)*(1.-smoothstep(.014,.039,d));
  a=mat2(-.737,.676,-.676,-.737)*a;
 }
 p*=1.-ao*.052*c.a;
 p+=.126*max(textureLod(picture,uv,4.).rgb-.36,0.);
 p=(p*(2.51*p+.03))/(p*(2.43*p+.59)+.14);
 color=vec4(fade*pow(p,vec3(.455)),1.);
}""")
finish=ctx.vertex_array(post,[])
assets={}
def add(name,a,pattern=None):
 v=a['v'];idx=a['idx']
 assets[name]=(ctx.buffer(v.tobytes(),dynamic=True),ctx.buffer(idx.tobytes()))
 vb,ib=assets[name];assets[name]=vb,ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')],ib)
for k in ['whale','tower','door','inlay']:
 add(k,np.load((U if k=='door' else C)/(k+'.npz')))
cycle=np.load(C/'swim.npy');w=np.load(C/'whale.npz')['v']
a=np.load(C/'actor.npz');v=np.zeros((len(a['col']),10),'f4');v[:,6:]=a['col']
add('body',dict(v=v,idx=a['idx']))
actor=np.memmap(C/'actor.bin',mode='r',dtype='f4',shape=(1824,len(v),6));cut=np.load(C/'camera.npy')
def unit(x):return x/np.linalg.norm(x)
def draw(i):
 f=i/48
 eyeZ=.22
 if i<240:
  group=['body'];q=i/240;frame=i+32
  v[:,:6]=actor[frame]
  # Restore the muzzle projection for the side views in the turntable
  mouth=v[201610:202296,:3]
  from scipy.spatial import cKDTree
  relative=v[:194974,:3]-np.array([0,cut[frame,36],2.1],np.float32)
  patch=v[:194974][(abs(relative[:,0])<.36)&(relative[:,1]>.15)&(abs(relative[:,2])<.262)]
  dist,ix=cKDTree(patch[:,:3]).query(mouth,k=10)
  positions=patch[ix,:3];norm=patch[ix,3:6].mean(1)
  norm/=np.linalg.norm(norm,axis=1)[:,None]
  move=((positions.mean(1)-mouth)*norm).sum(1)
  mouth+=norm*(move[:,None]+.0017)
  assets['body'][0].write(v)
  focus=np.array([0,cut[frame,36],1.196]);width=5.27;ang=-.29-2.61*q;eyeZ=.085+.093*math.sin(q*math.pi)
 elif i<384:
  group=['door','inlay'];q=(i-240)/144
  focus=np.array([.12,-.08,1.921]);ang=-.64+.86*q;width=8.66-6.01*q;eyeZ=.07-.14*q
 elif i<576:
  group=['tower'];q=(i-384)/192;focus=np.array([0,0,1.49]);ang=-1.54+2.3*q;width=8.02-.41*q;eyeZ=.35-.3*q
 else:
  group=['whale'];q=(i-576)/240;focus=np.array([-.25,0.,0]);ang=-.87+1.54*q;width=18.05-.46*math.sin(q*math.pi);eyeZ=-.38+.68*q
  j=int((i-576)/15)%16;t=(i-576)%15/15
  w[:,:6]=cycle[j]*(1-t)+cycle[(j+1)%16]*t;assets['whale'][0].write(w)
 direction=unit(np.array([math.sin(ang),-math.cos(ang),eyeZ]));camera=focus+direction*width*2
 X=unit(np.cross([0,0,1],direction));Y=np.cross(direction,X)
 view=np.eye(4);view[:3,:3]=[X,Y,direction];view[:3,3]=-view[:3,:3]@camera
 proj=np.array([[4.,0,0,0],[0,4.*16/9,0,0],[0,0,-1.5,-2.5*width],[0,0,-1,0]])
 M=proj@view
 P['M'].write(np.array(M.T,'f4').tobytes());P['camera']=tuple(camera)
 P['T'].write(np.eye(4,dtype='f4').tobytes())
 P['blend']=max(0.,min(1.,(q-.14)*2.6))
 target.use();target.clear(0,0,0,0,depth=1.);ctx.enable(gl.DEPTH_TEST)
 for name in group:assets[name][1].render()
 point=M@np.array([focus[0],focus[1],0,1]);uv=(point[:2]/point[-1]*.5+.5)
 post['ground']=tuple(uv) if i<240 or 384<=i<576 else (3.,3.)
 if i<240:
  for j,key in [(38,'A'),(41,'B')]:
   point=M@np.array([cut[frame,j],cut[frame,j+1]+.096,.008,1])
   post[key]=tuple(point[:2]/point[3]*.5+.5)
  post['force']=tuple(np.clip((.187-cut[frame,[40,43]])*10.,0,1))
 else:post['force']=(0,0)
 post['fade']=min(1.,i/12,(816-i)/16)
 ctx.disable(gl.DEPTH_TEST);img.build_mipmaps(max_level=5);img.use(0);z.use(1)
 out.use();finish.render(vertices=3);return out.read(components=4)
post['picture']=0;post['dist']=1
def init(w):
 global target,img,z,out,W,H
 W=w;H=W*9//16;img=ctx.texture((W,H),4,dtype='f2')
 z=ctx.depth_texture((W,H));z.compare_func='';target=ctx.framebuffer([img],z);out=ctx.simple_framebuffer((W,H),components=4)
def preview():
 init(960)
 for i in [39,113,222,281,373,461,532,677]:
  Image.frombytes('RGBA',(W,H),draw(i)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB').save(D/'check'/('model%d.jpg'%i),quality=94)
if sys.argv[-1]=='preview':preview();sys.exit()
init(1920)
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
pr=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','48','-i','pipe:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p4','-cq','15','-b:v','0','-movflags','+faststart',str(D.parent/'Horizon-Models.mp4')],stdin=subprocess.PIPE)
for i in range(816):
 pr.stdin.write(draw(i))
 if i%120==0:print('studio',i,flush=True)
pr.stdin.close();assert pr.wait()==0

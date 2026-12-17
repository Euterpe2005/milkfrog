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
 vec3 L=normalize(vec3(.58,.48,1.38)+V*.61);
 float rim=pow(1.-max(0.,dot(N,V)),2.75);
 float key=clamp(.39+dot(N,L)*.61,0.,1.);
 vec3 al=c;
 if(k==4)discard;
 if(k==19||k==9||k==21)al=vec3(2.3,.71,.123);
 if(k==33)al=c*3.1;
 if(k==1)al*=vec3(1.,.92,.76);
 if(k==18||k==20||k==19||k==8||k==7||k==9||k==21)al=mix(vec3(.53,.423,.31),al,blend);
 vec3 light=vec3(1.11,.984,.82)*key*key+vec3(.357,.304,.26)*(.94+N.z*.67)+vec3(.59,.27,.098)*pow(max(0.,dot(N,normalize(vec3(-.21,.75,.43)))),2.);
 float h=pow(max(0.,dot(N,normalize(L+V))),58.);
 vec3 rgb=al*light+vec3(.22,.51,.78)*rim*.09+vec3(1.,.71,.31)*h*(k==8||k==18?.86:.108);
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
 vec3 bg=mix(vec3(4.),vec3(3.),.73*exp(-2.64*dot(f,f)));
 vec2 g=(uv-ground)*vec2(.5923,7.);
 bg*=1.-.82*exp(-19.*dot(g,g));
 vec2 ga=(uv-A)*vec2(1.777,8.),gb=(uv-B)*vec2(1.777,8.);
 bg*=1.-.88*max(force.x*exp(-194.*dot(ga,ga)),force.y*exp(-194.*dot(gb,gb)));
 vec4 c=textureLod(picture,uv,0.);
 vec3 p=mix(bg,c.rgb,c.a);
 float z=texture(dist,uv).r;float ao=0.;
 vec2 a=vec2(.553,.833);
 for(int i=1;i<=18;i++){
  float d=z-texture(dist,uv+vec2(.00264,.00156)*a*float(i)).r;
  ao+=smoothstep(.00026,.0018,d)*(1.-smoothstep(.014,.039,d));
  a=mat2(-.737,.676,-.676,-.737)*a;
 }
 p*=1.-ao*.052*c.a;
 p+=.009*max(textureLod(picture,uv,4.).rgb-.36,0.);
 p=(p*(2.51*p+.03))/(p*(2.43*p+.59)+.14);
 color=vec4(fade*pow(p,vec3(.455)),1.);
}""")
finish=ctx.vertex_array(post,[])
assets={}
def add(name,a,pattern=None):
 v=a['v'];idx=a['idx']
 assets[name]=(ctx.buffer(v.tobytes(),dynamic=True),ctx.buffer(idx.tobytes()))
 vb,ib=assets[name];assets[name]=vb,ctx.vertex_array(P,[(vb,'3f 3f 3f 1f','pos','nrm','col','id')],ib)

a=np.load(C/'actor.npz');v=np.zeros((len(a['col']),10),'f4');v[:,6:]=a['col']
add('body',dict(v=v,idx=a['idx']))
actor=np.memmap(C/'actor.bin',mode='r',dtype='f4',shape=(1824,len(v),6));cut=np.load(C/'camera.npy')
def unit(x):return x/np.linalg.norm(x)

def draw(frame,ang):
 assets['body'][0].write(v)
 focus=np.array([0,cut[frame,36]+.062,1.208]);width=4.96
 direction=unit(np.array([math.sin(ang),-math.cos(ang),0.]));camera=focus+direction*width*2
 X=unit(np.cross([0,0,1],direction));Y=np.cross(direction,X)
 view=np.eye(4);view[:3,:3]=[X,Y,direction];view[:3,3]=-view[:3,:3]@camera
 proj=np.diag([2./width*3.,2.*16/9/width,-1./18,1.])
 group=['body'];q=0.;i=52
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
 W=w;H=W*27//16;img=ctx.texture((W,H),4,dtype='f2')
 z=ctx.depth_texture((W,H));z.compare_func='';target=ctx.framebuffer([img],z);out=ctx.simple_framebuffer((W,H),components=4)


def update(frame):
 v[:,:6]=actor[frame]
 mask=v[:,9]==3;mouth=v[mask,:3]
 from scipy.spatial import cKDTree
 relative=v[:,:3]-np.array([0,cut[frame,36],2.1],np.float32)
 patch=v[(v[:,9]==1)&(abs(relative[:,0])<.36)&(relative[:,1]>.10)&(abs(relative[:,2])<.262)]
 dist,ix=cKDTree(patch[:,:3]).query(mouth,k=10)
 positions=patch[ix,:3];norm=patch[ix,3:6].mean(1)
 norm/=np.linalg.norm(norm,axis=1)[:,None]
 move=((positions.mean(1)-mouth)*norm).sum(1)
 v[mask,:3]=mouth+norm*(move[:,None]+.0017)
init(640)
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','48','-i','pipe:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(D.parent/'Opal-Walk.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for frame in range(312):
 update(frame)
 img3=np.hstack([np.frombuffer(draw(frame,ang),'u1').reshape(H,W,4) for ang in [-math.pi*.5,math.pi,0.]])
 if frame in (77,130,217,291):Image.fromarray(img3[::-1]).convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save(D/'check'/('pose%d.jpg'%frame),quality=93)
 if frame in (0,311): 
  for j in range(12):proc.stdin.write(img3.tobytes())
 proc.stdin.write(img3.tobytes())
proc.stdin.close();assert proc.wait()==0
print('Walk reel ready')

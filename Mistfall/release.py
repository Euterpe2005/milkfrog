"""Film two moving cameras independently during a transition.

Each camera owns its focus, projection, lighting and shutter history, even
before its in point. No inserted stills, speed ramps or duplicated frames.
"""
import subprocess,time,os
import numpy as np
from PIL import Image
from finish import C,D,ff,flags,run
from concurrent.futures import ThreadPoolExecutor
from cut import changes,crossings
from director import cloud_track
bounds=[1,2401,3745,4897,6097,7441,8445,9289]
def ease(x):
 x=max(0.,min(1.,x))
 return x*x*(3.-2.*x)
def dissolve(a,b,size,u):
 return Image.blend(Image.frombytes('RGBA',size,a),Image.frombytes('RGBA',size,b),ease(u)).tobytes()
def focus(f,scene):
 # Lens pulls belong to a distinct exposure. Start at the current camera, not
 # several frames before an insert. Use a separately interpolated aperture.
 tracks={
  0:[(1010,1130,1180,1256,8.8),(1460,1528,1567,1622,8.65)],
  1:[(2518,2646,2740,2865,9.7),(3025,3153,3276,3435,13.)],
  2:[(4305,4450,4540,4690,5.7)],
  3:[(4960,5065,5281,5300,2.91),(5353,5461,5570,5665,10.8),(5665,5694,5815,5857,2.07)],
  4:[(6308,6349,6576,6620,6.92)],
  5:[],6:[]}
 for a,b,c,d,length in tracks[scene]:
  if a<=f<d:
   return length,ease((f-a)/(b-a))*(1.-ease((f-c)/(d-c)))
 return 0.,0.
def sample_path(table,i,anchor,phase,lo,hi):
 # Extend the tangent only outside this take. Never interpolate across a splice.
 if i<anchor:
  drift=(table[anchor+4]-table[anchor])/4.
  return table[anchor]+(i-anchor+phase)*drift,drift
 if i>=hi-1:drift=table[i]-table[i-1]
 elif i<=lo:drift=table[i+1]-table[i]
 else:drift=.5*(table[i+1]-table[i-1])
 return table[i]+phase*drift,drift
def film(j,shoot,table,w,h):
 start,end=bounds[j:j+2]
 offset=2401 if 1<=j<=5 else (6045 if j==6 else 1)
 size=(w,h)
 count=int(os.environ.get('SUBFRAMES',3 if w>=2560 else 1))
 mark=[start]+[c for c in changes if start<c<end]+[end]
 over=None
 if j==5:
  over=cloud_track(np.arange(end-2,end+crossings[end]+2))
 def expose(f,c):
  k=mark.index(c)
  limit=mark[k+1]
  tag=max(c,min(f,limit-1))
  # Hold the *lens schedule* at the incoming edge and keep everything moving.
  focal,aperture=focus(tag,j)
  if c in (5281,5857,6577):focal,aperture=0.,0.
  samples=count
  if count==2 and (294<=f<=504 or 955<=f<=1053 or 1180<=f<=1310 or 1544<=f<=1710 or 4435<=f<=4690 or 6350<=f<=6580):
   samples+=1
  for m in range(samples):
   sub=((m+.5)/samples-.5)*.49
   if f>=end and j==5:
    i=f-end+2;row,drift=sample_path(over,i,0,sub,0,len(over))
   else:
    row,drift=sample_path(table,f-offset,c-offset,sub,c-offset,limit-offset)
   sample=(row,drift,tag,sub,focal,aperture,m,samples)
   raw=shoot(f,sample)
  return raw
 def bridge(f):
  return C/f'handle-{w}-{f}.png'
 def export(f,c):
  raw=expose(f,c)
  Image.frombytes('RGBA',size,raw).save(bridge(f),compress_level=1)
 if 1<=j<=5:
  for f in range(start-crossings[start],start):export(f,start)
 if j==5:
  for f in range(end,end+crossings[end]):export(f,start)
 dst=C/f'chapter-{w}-{j}.mp4'
 # A single prediction direction keeps the fog and skies from alternating
 # between slightly different colour offsets on successive frame types.
 enc=['-c:v','libx264','-threads','8','-profile:v','high','-crf','18','-maxrate','37M','-bufsize','37M','-g','96','-preset','fast','-bf','0'] if w>=2560 else ['-c:v','h264_nvenc','-preset','p6','-profile:v','high','-rc','vbr','-cq','17','-b:v','0','-maxrate','10M','-bufsize','20M','-rc-lookahead','16','-spatial-aq','1','-aq-strength','6','-g','96']
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','48','-i','pipe:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',*enc,*flags,'-video_track_timescale','12288','-an',str(dst)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 pool=ThreadPoolExecutor(1);job=None
 t=time.perf_counter()
 for c,next_cam in zip(mark,mark[1:]):
  for f in range(c,next_cam):
   raw=expose(f,c)
   if next_cam<end and f>=next_cam-changes[next_cam]:
    n=changes[next_cam]
    raw=dissolve(raw,expose(f,next_cam),size,(f-next_cam+n+1)/(n+1))
   if j<5 and f>=end-crossings[end]:
    n=crossings[end]
    with Image.open(bridge(f)) as img:
     raw=dissolve(raw,img.tobytes(),size,(f-end+n+1)/(n+1))
   if j==6 and f<start+crossings[start]:
    with Image.open(bridge(f)) as img:
     raw=dissolve(img.tobytes(),raw,size,(f-start+1)/(crossings[start]+1))
   if job:job.result()
   job=pool.submit(proc.stdin.write,raw)
   if f%96==0 or f==end-1:
    print(j,f,round(time.perf_counter()-t,1),flush=True)
 job.result();pool.shutdown()
 proc.stdin.close();assert proc.wait()==0
def join(width=3840,candidate=False):
 lst=C/f'release-{width}.ffconcat'
 lst.write_text('ffconcat version 1.0\n'+''.join(f'file chapter-{width}-{j}.mp4\nduration {(b-a)/48:.9f}\n' for j,(a,b) in enumerate(zip(bounds,bounds[1:]))))
 out=D.parent/'Mistfall-Cinema.mp4' if width==3840 else D/'check'/f'proof-{width}.mp4'
 if candidate and width==3840:out=D/'check'/out.name
 run('-f','concat','-safe',0,'-i',lst,'-i',D/'River.wav','-f','ffmetadata','-i',C/'chapters.ffmeta','-map','0:v:0','-map','1:a:0','-map_chapters',2,'-c:v','copy','-video_track_timescale',12288,'-c:a','aac','-b:a','224k','-movflags','+faststart',out)
if __name__=='__main__':
 import sys
 join(int(sys.argv[1]) if len(sys.argv)>1 else 3840,'--candidate' in sys.argv)

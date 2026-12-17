"""Measure chromatic jumps, flashes and unexpected pauses in a decoded cut."""
from pathlib import Path
import numpy as np,sys,subprocess as sp
from scipy.ndimage import median_filter
from finish import D,C,ff
def scan(video):
 w,h=256,144
 p=sp.Popen([ff,'-loglevel','error','-xerror',*([] if 'proof' in video.name else ['-hwaccel','cuda','-hwaccel_output_format','cuda']),'-i',str(video),'-an','-vf',(f'scale={w}:{h}:flags=bilinear' if 'proof' in video.name else f'scale_cuda={w}:{h}:format=nv12,hwdownload,format=nv12'),'-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
 cols=[];diff=[];bounce=[];local=[];pauses=[]
 a=b=None
 while True:
  data=p.stdout.read(w*h*3)
  if not data:break
  v=np.frombuffer(data,'u1').reshape(h,w,3).astype('f4')
  coarse=v.reshape(h//16,16,w//16,16,3).mean((1,3))
  cols.append(coarse.mean((0,1)))
  if a is not None:
   d=abs(v-a).mean(2)
   diff.append([d.mean(),(d>18).mean(),(d>45).mean()])
  if b is not None:
   err=(abs(v-a)+abs(a-b)-abs(v-b))*.5
   bounce.append([err.mean(),(err.mean(2)>12).mean(),(err.mean(2)>38).mean()])
   e=(abs(coarse-A)+abs(A-B)-abs(coarse-B))*.5
   local.append([e.mean(),e.max()])
  b=a;a=v
  if len(cols)>1:B=A
  A=coarse
  if len(cols)%1440==0:print('analysed',len(cols),flush=True)
 assert p.wait()==0
 m=np.array(cols);d=np.vstack([[0,0,0],diff]);q=np.vstack([[0,0,0],bounce,[0,0,0]])
 l=np.vstack([[0,0],local,[0,0]])
 assert len(m)==9288
 return dict(color=m,delta=d,flash=q,block=l)
def report(data):
 c=data['color'];d=data['delta'];f=data['flash'];l=data['block']
 steps=np.diff(c,axis=0,prepend=c[:1]);curve=np.abs(steps).max(1)
 impulse=(np.abs(steps)+np.abs(np.roll(steps,-1,0))-np.abs(steps+np.roll(steps,-1,0))).max(1)*.5
 def peaks(tag,x,n=25):
  v=x.copy();a=[]
  for _ in range(n):
   j=np.argmax(v)
   if v[j]<=0:break
   a.append((int(j)+1,round(float(v[j]),2)))
   v[max(0,j-5):j+6]=0
  print(tag,a)
 peaks('step',curve,35);peaks('reversed',impulse);peaks('local',l[:,0]);peaks('pix',f[:,0]);peaks('unusual delta',d[:,0]-median_filter(d[:,0],13));peaks('repeated',median_filter(d[:,0],13)/np.maximum(.1,d[:,0]),12)
 print('color',np.percentile(curve,[50,90,95,98,99,99.5,99.9]),'reversals',np.percentile(impulse,[50,90,95,98,99,99.5,99.9]))
if __name__=='__main__':
 fn=D/'check'/f'{sys.argv[1]}.npz'
 if len(sys.argv)>2:np.savez(fn,**scan(Path(sys.argv[2])))
 report(np.load(fn))

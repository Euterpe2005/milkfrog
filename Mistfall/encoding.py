"""Compare decoded colour stability and compression error against a moving source."""
from pathlib import Path
import subprocess as sp,time,sys,math
from finish import D,C,ff,flags
import numpy as np
from release import sample_path,focus
from PIL import Image
def test(shoot,table,w,h,j,first,count):
 root=D/'check'
 size=(w,h)
 frames=[];baseline=[]
 n=2
 t=time.perf_counter()
 for f in range(first,first+count):
  for sub in range(n):
   frac=((sub+.5)/n-.5)*.49
   row,drift=sample_path(table,f-2401,0,frac,0,len(table))
   raw=shoot(f,j,(row,drift,f,frac,*focus(f,j),sub,n))
  frames.append(raw)
  a=np.frombuffer(raw,'u1').reshape(h,w,4)[::-1,::,:3]
  baseline.append(a[::3,::3].copy())
 original=np.array(baseline)
 print('source',w,len(frames),'frames',round(time.perf_counter()-t,1),'seconds',flush=True)
 opts=[('standard',[]),('no_B',['-bf','0']),('P_weight',['-bf','0','-weighted_pred','1','-multipass','fullres','-temporal-aq','1']),('B_ref',['-bf','3','-b_ref_mode','middle','-temporal-aq','1','-multipass','fullres']),('P_full',['-bf','0','-multipass','fullres'])]
 if w>=2560:opts=opts[:1]+[opts[2],('P_detail',['-bf','0','-weighted_pred','1','-multipass','fullres','-preset','p7','-spatial-aq','0','-temporal-aq','1'])]
 if '--cpu' in sys.argv:
  opts=[('x264_fast',['-preset','fast']),('x264_fine',['-preset','medium','-x264-params','aq-mode=3:aq-strength=0.81:rc-lookahead=27:ref=3:bframes=3:weightp=2']),('x264_P',['-preset','fast','-bf','0'])]
 for tag,extra in opts:
  dst=root/f'test-{tag}.mp4'
  speed=time.perf_counter()
  flow=['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','48','-i','pipe:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p']
  bitrate=f'{max(4,int(37*(w/3840)**1.56))}M'
  enc=['-c:v','h264_nvenc','-preset','p6','-profile:v','high','-rc','vbr','-cq','19','-b:v','0','-maxrate',bitrate,'-bufsize',bitrate,'-rc-lookahead','16','-spatial-aq','1','-aq-strength','6','-g','96']
  if tag.startswith('x264'):
   enc=['-c:v','libx264','-threads','8','-profile:v','high','-crf','18','-maxrate',bitrate,'-bufsize',bitrate,'-g','96']
  p=sp.Popen([ff,*flow,*enc,*extra,*flags,'-an',str(dst)],stdin=sp.PIPE)
  try:
   for a in frames:p.stdin.write(a)
  except BrokenPipeError:continue
  p.stdin.close()
  if p.wait():continue
  elapsed=time.perf_counter()-speed
  dec=sp.Popen([ff,'-v','error','-i',str(dst),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
  decoded=[]
  for f in frames:
   raw=dec.stdout.read(w*h*3)
   decoded.append(np.frombuffer(raw,'u1').reshape(h,w,3)[::3,::3].copy())
  assert dec.wait()==0
  d=np.asarray(decoded,dtype='f4')-original
  delta=d.mean((1,2))
  bright=d@np.array([.2126,.7152,.0722],dtype='f4')
  detail=10*np.log10(255.**2/(bright**2).mean())
  q=delta[3:-2]
  print(tag,'time',round(elapsed,2),'mbps',round(dst.stat().st_size*8*48/count/1e6,2),'PSNR_Y',round(float(detail),3),'err_sigma',q.std(0).round(3),'max_jump',round(float(abs(np.diff(q,axis=0)).max()),4),'rms',round(float((np.diff(q,axis=0)**2).mean()**.5),4),'key',np.round(np.diff(delta,axis=0)[95:96],3),flush=True)

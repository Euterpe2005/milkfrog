"""Decode every frame and audio packet. Detect freezes, gaps and unexpected cuts."""
from pathlib import Path
import subprocess as sp, numpy as np,sys,re,wave
from PIL import Image
from gallery import PICKS, sheet
from finish import ff,D,C,master,preview,run
def check(movie,count,wide=True):
 hdr=sp.run([ff,'-hide_banner','-i',str(movie)],capture_output=True).stderr.decode(errors='replace')
 assert ('3840x2160' in hdr if wide else '1920x1080' in hdr) and '48 fps' in hdr and 'Audio: aac' in hdr,hdr
 path=D/'check'/(movie.stem+'.log')
 picks=PICKS
 selected=[f for f in picks if f<=count]
 out=Image.new('RGB',(4*400,225*((len(selected)+3)//4)))
 hand=Image.new('RGB',(5*320,5*180))
 reel=Image.new('RGB',(4*400,4*225))
 handframes=list(range(406,506,4))
 samples=[2390,2395,2399,2401,4886,4891,4895,4897,7430,7435,7439,7441,8445,8461,8477,8493]
 f=0;prev=None;deltas=[];lum=[]
 with open(path,'wb') as log:
  gpu='--gpu' in sys.argv
  decoder=['-hwaccel','cuda','-hwaccel_output_format','cuda'] if gpu else ['-threads','5']
  vf=('scale_cuda=400:226:format=nv12,hwdownload,format=nv12,crop=400:225:0:0:exact=1' if gpu else 'scale=400:225:flags=fast_bilinear')+',showinfo=checksum=0'
  p=sp.Popen([ff,'-hide_banner','-xerror',*decoder,'-i',str(movie),'-an','-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE,stderr=log)
  while True:
   data=p.stdout.read(400*225*3)
   if not data:break
   f+=1
   current=np.frombuffer(data,'u1').astype('f4')
   if prev is not None:deltas.append(float(np.abs(current-prev).mean()))
   lum.append(float(current.mean()))
   prev=current
   if f in selected or f in handframes or f in samples:
    im=Image.frombytes('RGB',(400,225),data)
    for group,target in [(selected,out),(samples,reel)]:
     if f in group:
      j=group.index(f)
      target.paste(im,(j%4*400,j//4*225))
    if f in handframes:
     j=handframes.index(f)
     hand.paste(im.resize((320,180)),(j%5*320,j//5*180))
   if f%480==0:print(movie.name,'decoded',f,flush=True)
  assert p.wait()==0
 print('Frames',f,'required',count,flush=True)
 assert f==count
 lines=path.read_text(encoding='utf-8',errors='ignore')
 pts=np.array([int(x) for x in re.findall(r'\bn:\s*\d+\s+pts:\s*(-?\d+)',lines)])
 print('Timestamps',len(pts),np.unique(np.diff(pts),return_counts=True),flush=True)
 assert len(pts)==count and pts[0]==0 and np.max(abs(pts-np.arange(count)*256))<=1
 delta=np.array(deltas)
 print('largest visual cuts',[(int(k+2),round(float(delta[k]),2)) for k in np.argsort(-delta)[:22]],'repeats',np.where(delta==0)[0]+2,'brightness',min(lum),max(lum),flush=True)
 assert np.min(lum[36:-46])>8 and np.all(delta[36:-46]>0)
 if count>=3744 and wide:
  sheet(out, selected, (D/'check' if '--candidate' in sys.argv else preview)/(movie.stem+'-Contact.jpg'), count)
  hand.save(D/'check'/'hand_decoded.jpg',quality=94)
  reel.save(D/'check'/'skyline_decoded.jpg',quality=94)
 pcm=sp.check_output([ff,'-v','error','-xerror','-i',str(movie),'-vn','-ar','48000','-ac','2','-f','s16le','-'])
 a=np.frombuffer(pcm,'<i2').reshape(-1,2).astype('f4')/32768
 print('audio',len(a)/48000,'stereo RMS',np.sqrt(np.mean(a*a,axis=0)),'peak',np.max(np.abs(a)),flush=True)
 assert abs(len(a)-count*1000)<1024 and np.min(np.std(a,axis=0))>.005
 if count>=3744:
  with wave.open(str(D/'River.wav'),'rb') as wav:
   for i in [0,count//2,count-100]:
    wav.setpos(i*1000)
    ref=np.frombuffer(wav.readframes(96000),'<i2').astype('f4')
    sample=a[i*1000:i*1000+96000].ravel()
    corr=np.corrcoef(ref,sample)[0,1]
    print('mix correlation',i,round(corr,4),flush=True)
    assert corr>.94
if __name__=='__main__':
 if '--candidate' in sys.argv:master=D/'check'/master.name
 check(master,9288)

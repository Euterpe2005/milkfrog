"""Decode the delivered file, verify timings and visual continuity."""
from pathlib import Path
from PIL import Image
import numpy as np,sys,re,subprocess
D=Path(__file__).resolve().parent
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
movie=D/'cache'/'checked.mp4'
a=subprocess.run([ff,'-hide_banner','-i',str(movie)],capture_output=True)
hdr=a.stderr.decode(errors='replace')
print(hdr,flush=True)
assert '3840x2160' in hdr and '48 fps' in hdr and 'Audio: aac' in hdr
p=subprocess.Popen([ff,'-v','error','-xerror','-i',str(movie),'-vf','scale=480:270:flags=fast_bilinear','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
f=0;prior=None;errs=[];brightness=[]
sheet=Image.new('RGB',(4*480,5*270));feet=Image.new('RGB',(8*176,4*100))
frames=[42,117,225,299,334,398,461,542,617,743,846,954,1017,1142,1229,1343,1463,1562,1687,1778]
while True:
 data=p.stdout.read(480*270*3)
 if not data:break
 f+=1
 x=np.frombuffer(data,'u1').reshape(270,480,3).astype('f4')
 if prior is not None:
  errs.append(np.abs(x-prior).mean())
 prior=x;brightness.append(x.mean())
 if f in frames:
  j=frames.index(f)
  sheet.paste(Image.frombytes('RGB',(480,270),data),(j%4*480,j//4*270))
 if f in range(53,117,2):
  j=(f-53)//2
  feet.paste(Image.frombytes('RGB',(480,270),data).crop((152,157,328,257)),(j%8*176,j//8*100))
assert p.wait()==0 and f==1824
e=np.array(errs)
print('Frame count',f,'brightness range',min(brightness),max(brightness),'largest changes',[(i+2,round(float(e[i]),3)) for i in np.argsort(-e)[:9]],'repeats',np.where(e==0)[0][:30])
print("splice",e[745:754])
assert abs(e[749]-.5*(e[748]+e[750])) < .12*np.median(e[745:754]) and np.min(brightness[90:-93])>5
sheet.save(D.parent/'preview'/'Horizon-Contact.jpg',quality=95)
feet.save(D/'check'/'steps.jpg',quality=94)
for f in [278,743]:
 subprocess.run([ff,'-loglevel','error','-y','-ss',str((f-1)/48),'-i',str(movie),'-frames:v','1','-q:v','2',str(D.parent/'preview'/('Horizon-%d.jpg'%f))],check=True)
print('Checked',movie.stat().st_size,flush=True)

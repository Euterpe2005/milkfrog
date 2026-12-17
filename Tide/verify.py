"""Decode the delivered file, verify timings and visual continuity."""
from pathlib import Path
from PIL import Image
import numpy as np,sys,re,subprocess
D=Path(__file__).resolve().parent
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
movie=D.parent/'Tide-4K.mp4'
a=subprocess.run([ff,'-hide_banner','-i',str(movie)],capture_output=True)
hdr=a.stderr.decode(errors='replace')
print(hdr,flush=True)
assert '3840x2160' in hdr and '48 fps' in hdr and 'Audio: aac' in hdr
p=subprocess.Popen([ff,'-v','error','-xerror','-i',str(movie),'-vf','scale=480:270:flags=fast_bilinear','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
f=0;prior=None;errs=[];brightness=[]
sheet=Image.new('RGB',(4*480,6*270));feet=Image.new('RGB',(8*176,4*100))
frames=[65,204,347,437,458,490,550,695,743,822,937,1118,1240,1323,1432,1531,1623,1819,1893,2004,2159,2314,2448,2586]
review=[731,737,738,745,994,1040,1094,1132,1250,1310,1337,1360,1568,1601,1622,1638,1672,1700,1755,1821]
passage=Image.new('RGB',(4*480,5*270))
hand=Image.new('RGB',(4*320,5*180))
while True:
 data=p.stdout.read(480*270*3)
 if not data:break
 f+=1
 x=np.frombuffer(data,'u1').reshape(270,480,3).astype('f4')
 if prior is not None:
  errs.append(np.abs(x-prior).mean())
 prior=x;brightness.append(x.mean())
 if f in review:
  j=review.index(f)
  passage.paste(Image.frombytes('RGB',(480,270),data),(j%4*480,j//4*270))
 if f in range(410,490,4):
  j=(f-410)//4
  hand.paste(Image.frombytes('RGB',(480,270),data).crop((35,52,355,232)),(j%4*320,j//4*180))
 if f in frames:
  j=frames.index(f)
  sheet.paste(Image.frombytes('RGB',(480,270),data),(j%4*480,j//4*270))
 if f in range(53,117,2):
  j=(f-53)//2
  feet.paste(Image.frombytes('RGB',(480,270),data).crop((152,157,328,257)),(j%8*176,j//8*100))
assert p.wait()==0 and f==2688
passage.save(D/'check'/'passes.jpg',quality=94)
hand.save(D/'check'/'release.jpg',quality=94)
e=np.array(errs)
print('Frame count',f,'brightness range',min(brightness),max(brightness),'largest changes',[(i+2,round(float(e[i]),3)) for i in np.argsort(-e)[:9]],'repeats',np.where(e==0)[0][:30])
sheet.save(D.parent/'preview'/'Tide-Contact.jpg',quality=95)
feet.save(D/'check'/'newSteps.jpg',quality=94)
for f in [109,437,458,490,743,823,943,1233,1375,1521,1640,1818,2004,2360,2586]:
 subprocess.run([ff,'-loglevel','error','-y','-ss',str((f-1)/48),'-i',str(movie),'-frames:v','1','-q:v','2',str(D.parent/'preview'/('Tide-%d.jpg'%f))],check=True)
print('Checked',movie.stat().st_size,flush=True)
for film,seconds in [(movie,56),(D.parent/'Tide-Aerial-4K.mp4',1017/48)]:
 pcm=subprocess.check_output([ff,'-v','error','-xerror','-i',str(film),'-vn','-f','s16le','-ac','2','-ar','48000','-'])
 audio=np.frombuffer(pcm,dtype='<i2').reshape(-1,2).astype(float)/32768.
 print('Stereo',film.name,len(audio)/48000,'peak',abs(audio).max(),'rms',np.sqrt(np.mean(audio**2,axis=0)))
 assert abs(len(audio)-seconds*48000)<1024 and np.min(np.std(audio,axis=0))>.005
clip=D.parent/'Tide-Aerial-4K.mp4'
p=subprocess.run([ff,'-hide_banner','-xerror','-i',str(clip),'-progress','pipe:1','-nostats','-f','null','-'],capture_output=True)
stats=p.stdout.decode(errors='ignore')
assert p.returncode==0 and 'frame=1017' in stats and b'3840x2160' in p.stderr and b'Audio: aac' in p.stderr
print('Flight',stats.split('progress=continue')[-1],flush=True)

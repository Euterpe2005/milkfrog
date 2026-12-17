from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import os,subprocess,sys
D=Path(__file__).resolve().parent.parent
os.chdir(D)
ffmpeg=os.environ.get('FFMPEG',r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe')
if not Path(ffmpeg).is_file():ffmpeg='ffmpeg'
if 'early' in sys.argv:
 seq=[3,6,9,12,15,18,21,24,27,30,33,36,110,119,124,128,133,138,144,150,152,158,164,170,174,178,182,186,190,205,216,223]
 tile=Image.new('RGB',(1280,1440))
 for i,f in enumerate(seq):
  im=Image.open(D/'frames'/('%04d.png'%f));im.thumbnail((320,180))
  tile.paste(im,(i%4*320,i//4*180))
 tile.save(D/'preview'/'Motion.jpg',quality=92)
 sys.exit()
result=subprocess.run([ffmpeg,'-nostdin','-hide_banner','-i','CloudDoor.mp4','-map','0:v','-map','0:a','-f','null','-'],stderr=subprocess.PIPE,check=True)
print(result.stderr.decode('utf8','replace'))
raw=subprocess.check_output([ffmpeg,'-v','error','-i','CloudDoor.mp4','-an','-vf','scale=160:90','-pix_fmt','gray','-f','rawvideo','pipe:1'])
a=np.frombuffer(raw,np.uint8).reshape(-1,90,160).astype('float32')
assert len(a)==462
diff=np.mean(abs(np.diff(a,axis=0)),axis=(1,2))
print('Frames',len(a),'Lowest mean',np.min(np.mean(a,axis=(1,2))),'Lowest deviation',np.min(np.std(a,axis=(1,2))))
print('Largest changes at',np.argsort(diff)[-12:]+2,'peak',diff.max(),'identical',np.where(diff==0)[0])
print('Audio and image verification passed')

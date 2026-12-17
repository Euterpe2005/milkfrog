"""Finish the rendered frames and mux a stereo H.264 master."""
from PIL import Image,ImageFilter,ImageEnhance,ImageOps,ImageChops,ImageDraw
from pathlib import Path
import numpy as np,os,subprocess,time,sys
D=Path(__file__).resolve().parent.parent
os.chdir(D)
ffmpeg=os.environ.get('FFMPEG',r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe')
if not Path(ffmpeg).is_file():ffmpeg='ffmpeg'
w,h=1920,1080
yy,xx=np.mgrid[-1:1:270j,-1:1:480j]
vig=Image.fromarray(np.uint8(255*(1-.065*(xx*xx+yy*yy)**1.7))).resize((w,h),Image.Resampling.BICUBIC)
vig=vig.convert('RGB')
def grade(im,f):
 if im.size!=(w,h):im=im.resize((w,h),Image.Resampling.LANCZOS)
 im=im.convert('RGB')
 im=ImageEnhance.Color(im).enhance(1.065 if f<341 else 1.13)
 im=im.point([round(min(255,max(0,(i-108)*1.047+110+add))) for add in (0,0,3) for i in range(256)])
 micro=im.resize((384,216),Image.Resampling.BILINEAR)
 cutoff=micro.convert('L').point([round(min(255,max(0,(i-151)*2.3))) for i in range(256)])
 br=ImageChops.multiply(micro,cutoff.convert('RGB'))
 gl=Image.blend(br.filter(ImageFilter.GaussianBlur(3)),br.filter(ImageFilter.GaussianBlur(14)),.52)
 gl=gl.point(lambda p:p*(.22 if f<157 else .32 if f<341 else .135)).resize((w,h),Image.Resampling.BILINEAR)
 im=ImageChops.screen(im,gl)
 if f<180:im=ImageEnhance.Brightness(im).enhance(.925+.075*max(0,(f-157)/23))
 if 157<=f<200:
  a=np.exp(-((f-177)/10)**2)
  im=ImageChops.screen(im,Image.new('RGB',im.size,(round(61*a),round(43*a),round(23*a))))
 im=ImageChops.multiply(im,vig)
 if f<10:im=ImageEnhance.Brightness(im).enhance(.45+.55*f/10)
 if f>=315:im=ImageEnhance.Brightness(im).enhance(.5+.5*np.cos(np.pi*(f-315)/25))
 return im
if 'preview' in sys.argv:
 for f in (23,135,190,229,289,318,396,432):
  inp=D/'final_frames'/('%04d.png'%f)
  if not inp.exists():inp=D/'preview'/(str(f)+'.png')
  im=grade(Image.open(inp),f);im.thumbnail((960,540));im.save(D/'preview'/('g%d.jpg'%f),quality=94)
 sys.exit()
from scipy.io.wavfile import read,write
sr,bed=read(D/'Beyond.wav')
bed=bed[:340*2000].astype(float)
fade=round(1.58*sr)
bed[-fade:]*=(.5+.5*np.cos(np.linspace(0,np.pi,fade)))[:,None]
write(D/'CloudSea.wav',sr,bed.astype('int16'))
cmd=[ffmpeg,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','pipe:0','-i','CloudSea.wav','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','5','-crf','16','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=Beyond the Door','CloudSea.mp4']
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
sheet=Image.new('RGB',(1280,6*180))
for f in range(1,341):
 src=D/'final_frames'/('%04d.png'%f)
 deadline=time.time()+600
 while not src.is_file() or time.time()-src.stat().st_mtime<.34:
  if time.time()>deadline:raise TimeoutError(str(src))
  time.sleep(.55)
 im=grade(Image.open(src),f)
 if f in [1,51,135,182,219,229,244,279,300,338,353,371,399,435,462]:
  im.save(D/'preview'/('CloudSea-%03d.jpg'%f),quality=96,subsampling=0)
 if f%15==1:
  i=(f-1)//15;sheet.paste(im.resize((320,180)),(i%4*320,i//4*180))
 if f%24==0:print('Encoded',f,'of 340',flush=True)
 proc.stdin.write(im.tobytes())
proc.stdin.close()
if proc.wait():raise RuntimeError('FFmpeg failed')
sheet.paste(im.resize((320,180)),(960,900));sheet.save(D/'preview'/'CloudSea-Contact.jpg',quality=92)
print('Master complete',flush=True)

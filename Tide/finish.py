from pathlib import Path
import subprocess,sys
D=Path(__file__).resolve().parent
C=D/'cache'
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
def export(args,filename):
 out=D.parent/filename
 cmd=[ff,'-loglevel','warning','-y','-xerror',*args,'-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','14','-b:v','0','-maxrate','154M','-bufsize','250M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',str(out)]
 print('Encoding',filename,flush=True)
 subprocess.run(cmd,check=True)
 print('Complete',out.stat().st_size,flush=True)
if 'pickup' in sys.argv:
 # One mastering pass. All cuts use integer frame numbers. Audio remains uncut PCM.
 master=C/'first.mp4'
 args=[]
 segments=[(master,0,312),(C/'pick313.mp4',0,425),(master,737,1107),(C/'pick1845.mp4',0,628),(master,2472,216)]
 chain=''
 for j,(file,start,n) in enumerate(segments):
  args+=['-threads','3','-ss',f'{start/48:.9f}','-i',str(file)]
  chain+=f'[{j}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{j}];'
 chain+='[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0,setsar=1,setpts=N/(48*TB)[movie]'
 args+=['-i',str(D/'River.wav'),'-filter_complex',chain,'-map','[movie]','-map','5:a','-r','48']
 export(args,'Tide-4K.mp4')
source=C/'first.mp4' if (C/'first.mp4').exists() else D.parent/'Tide-4K.mp4'
export(['-ss',f'{827/48:.9f}','-i',str(source),'-ss',f'{827/48:.9f}','-i',str(D/'River.wav'),'-map','0:v','-map','1:a','-vf','trim=end_frame=1017,setpts=PTS-STARTPTS','-af','atrim=end_sample=1017000,asetpts=PTS-STARTPTS,afade=t=in:d=0.46,afade=t=out:st=20.15:d=1.0375'],'Tide-Aerial-4K.mp4')

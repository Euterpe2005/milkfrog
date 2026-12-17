"""Silent half-speed review of the complete contact shot at 24 fps."""
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parent.parent
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
out=root/'preview'/'Mistfall-Grip-Slow.mp4'
subprocess.run([ff,'-v','error','-xerror','-y','-ss','8.4375','-i',str(root/'Mistfall-Cinema.mp4'),
                '-an','-vf','trim=end_frame=92,scale=1920:1080:flags=lanczos,setpts=2*(PTS-STARTPTS)',
                '-r','24','-frames:v','92','-c:v','h264_nvenc','-preset','p5','-cq','14',
                '-b:v','0','-movflags','+faststart',str(out)],check=True)
log=subprocess.check_output([ff,'-v','error','-xerror','-i',str(out),'-progress','pipe:1',
                             '-nostats','-f','null','-'])
assert b'frame=92' in log
print(out,out.stat().st_size)

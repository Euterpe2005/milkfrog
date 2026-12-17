"""Frame-exact assembly of the 193.5 second master. Video segments use 48 fps."""
from pathlib import Path
import sys,subprocess as sp
D=Path(__file__).resolve().parent
C=D/'cache'
preview=D.parent/'preview'
ff=r'D:\软件\SubtitleEdit-Whisper\Purfview-Whisper-Faster\ffmpeg.exe'
master=D.parent/'Mistfall-Cinema.mp4'
flags=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
def run(*args):
 sp.run([ff,'-v','error','-xerror','-y',*map(str,args)],check=True)

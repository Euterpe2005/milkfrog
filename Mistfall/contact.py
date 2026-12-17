"""Extract timed contact strips from decoded movie frames or chapter encodes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp,sys
from finish import D,ff
def bitmap(src,frames,width=400,cols=4,offset=0,full=False):
 frames=sorted(set(frames))
 assert width%16==0
 h=width*9//16
 expr="select="+'+'.join(f'eq(n\\,{i-1-offset})' for i in frames)
 vf=expr+f',scale={width}:{h}:flags=lanczos'
 cmd=[ff,'-v','error','-xerror','-threads','3','-i',str(src),'-vf',vf,'-an','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
 p=sp.Popen(cmd,stdout=sp.PIPE)
 out=Image.new('RGB',(width*cols,h*((len(frames)+cols-1)//cols)))
 try:
  for j,f in enumerate(frames):
   data=p.stdout.read(width*h*3)
   if not data:raise ValueError((src,f))
   im=Image.frombytes('RGB',(width,h),data)
   if not full:ImageDraw.Draw(im).text((5,4),str(f),fill='white',stroke_width=1,stroke_fill='black')
   out.paste(im,((j%cols)*width,(j//cols)*h))
  assert p.wait()==0
  return out
 finally:
  if p.poll() is None:p.kill();p.wait()
if __name__=='__main__':
 src,name,offset,width,cols=sys.argv[1:6]
 bitmap(src,list(map(int,sys.argv[6:])),int(width),int(cols),int(offset)).save(D/'check'/(name+'.jpg'),quality=95,subsampling=0)

"""Recover only the deformed vertices; camera blocking and the rig are preserved."""
import sys
from pathlib import Path
import bpy as b
import numpy as np
D=Path(__file__).resolve().parent
C=D.parent/'Tide/cache'
assert Path(b.data.filepath).resolve()==(C/'Pose.blend').resolve()
S=b.context.scene
skin=b.data.objects['Mallow \u2022 continuous skin']
src=(D.parent/'Pearl/contact.py').read_text(encoding='utf-8-sig')
exec(src[src.index('parts=[skin]'):src.index('assert len(np.load')])
actor=np.load(D/'cache/actor.npz')
assert off==len(actor['col']) and np.array_equal(np.vstack(idx),actor['idx'])
exhaustive='--compare-all' in sys.argv
verify='--compare' in sys.argv or exhaustive
dest=C/'actor.bin'
if not verify and dest.exists():raise FileExistsError(dest)
buf=np.memmap(dest,dtype='f4',mode='r' if verify else 'w+',shape=(1824,off,6))
frames=[1,103,312,406,458,479,497,566,740,827,1345,1678,1824] if verify and not exhaustive else range(1,1825)
count=0;peak=np.zeros(2)
for i in frames:
 if 865<=i<1345:continue
 S.frame_set(i)
 v=np.vstack([vert(o) for o in parts])
 if verify:
  err=abs(buf[i-1]-v)
  peak=np.maximum(peak,[err[:,:3].max(),err[:,3:].max()]);count+=1
  if not exhaustive or count%144==0:print('vertex check',i,'max errors so far',peak,flush=True)
  assert peak[0]<.0001 and peak[1]<.005
 else:buf[i-1]=v
if exhaustive:
 assert count==1344
 print('Compared all',count,'active poses, max position / normal error',peak,flush=True)
buf.flush()
print('Validated' if verify else 'Baked',off,'vertices',flush=True)

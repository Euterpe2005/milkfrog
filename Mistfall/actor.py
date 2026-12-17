from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
src0=(base/'Pearl/contact.py').read_text(encoding='utf-8-sig')
pre=src0[:src0.index('frames=[')]
move=src0[src0.index('for i in frames:'):src0.index('\nS.frame_set(1)\nb.context.preferences')]
shots=(base/'Opal/performance.py').read_text(encoding='utf-8-sig')
shots=shots[shots.index(' if i<313:\n  t='):shots.index('\nS.frame_set(1)\nb.context.preferences')]
shots=shots.replace('1.69-.107*t','1.854+.12*t').replace('.614,-.376,1.354+.103*t),38+4*t','.64,-.367,1.445+.116*t),41+8*t')
# Keep the arm raised until it releases the moving ring
move=move.replace('10.015,10.96','10.043,10.98')
exec(pre.replace('//Pearl/', '//Mistfall/')+'frames=range(1,1825)\n'+move+shots)
S.frame_set(1)
C=D/'cache'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(C/'Pose.blend'))
exec(src0[src0.index('parts=[skin]'):src0.index('assert len(np.load')])
col=np.vstack(allc).astype('f4');ix=np.vstack(idx)
np.savez(C/'actor.npz',col=col,idx=ix)
cut=np.load(D.parent/'Opal/cache/camera.npy')
buf=np.memmap(C/'actor.bin',dtype='f4',mode='w+',shape=(1824,off,6))
wr=np.zeros((1824,4,4),'f4')
now=time.time()
for i in frames:
 if 865<=i<1345:continue
 S.frame_set(i)
 buf[i-1]=np.vstack([vert(o) for o in parts])
 wr[i-1]=np.array(rig.matrix_world@B('Wrist1').matrix)
 if i<=312 or 406<=i<738:
  cam=S.camera
  M=cam.calc_matrix_camera(dep,x=3840,y=2160)@cam.matrix_world.inverted()
  cut[i-1,:19]=[*np.array(M).ravel(),*cam.location]
 feet=[list(rig.matrix_world@B('Foot'+s).head) for s in ['1','-1']]
 cut[i-1,35:]=[*root.location,*feet[0],*feet[1]]
 if i%80==0 or i==458:print(i,S.camera.name,wr[i-1,:3,3],round(time.time()-now,2),flush=True)
buf.flush()
np.save(C/'camera.npy',cut);np.save(C/'wrist.npy',wr)
print('Baked',off,len(ix))

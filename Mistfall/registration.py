"""Measure 4K screen-space continuity across the cloud-to-valley handoff."""
from pathlib import Path
import numpy as np
from director import cloud_track
from ocean import migration, valley, posed, cycle_phase, to_highland
from cut import crossings
from release import sample_path

C=Path(__file__).resolve().parent/'cache'
shots=np.load(C/'shots.npy')
outer=np.load(C/'voyage.npy')
start=8445
count=crossings[start]
assert count==49
path=cloud_track(np.arange(start-2,start+count+2))
assert np.allclose(path[:2],outer[-2:],atol=2e-5)
body=np.load(C/'whale.npz')['v'][:,:3].astype('f8')
# Include the extrema of the actual skin, as well as points sampled over the body.
points=np.concatenate([body[::31],body[body.argmax(0)],body[body.argmin(0)]])
def pixels(view,pose,xyz):
 a=view[:16].reshape(4,4)@pose
 out=xyz@a[:,:3].T+a[:,3]
 return out[:,:2]/out[:,3,None]*[1920.,1080.]
errors=[]
for f in range(start,start+count):
 for sub in [-.49/3.,0.,.49/3.]:
  high=sample_path(path,f-start+2,0,sub,0,len(path))[0]
  low=sample_path(shots,f-6045,2400,sub,2400,3028)[0]
  t=(f-1+sub)/48
  ma=migration(t,0)
  mb=valley(f-6044+sub)
  va=posed(points,cycle_phase(t-155)*np.pi/8.)
  vb=posed(points,cycle_phase((f-6044-1397+sub)/48)*np.pi/8.)
  errors.append(np.linalg.norm(pixels(high,ma,va)-pixels(low,mb,vb),axis=1).max())
print('Handoff',count,'frames,',len(points),'vertices x 3 shutter positions, max offset in UHD pixels',max(errors))
assert max(errors)<.03
def describe(label,m,cams):
 speed=np.linalg.norm(np.diff(m[:,:3,3],axis=0),axis=1)*48
 print(label,'whale world speed range',round(speed.min(),4),round(speed.max(),4),'minimum movement/frame',round(speed.min()/48,6))
 assert np.all(speed>.1)
 origins=np.array([pixels(view,pose,np.zeros((1,3)))[0] for view,pose in zip(cams,m)])
 speed2=np.linalg.norm(np.diff(origins,axis=0),axis=1)
 print(label,'centre screen displacement (px/frame), percentiles 0/10/50/90/100',np.round(np.percentile(speed2,[0,10,50,90,100]),4))
 assert np.all(np.isfinite(origins))
first=np.arange(740,1016)
describe('Daybreak',np.array([valley(f) for f in first]),shots[first-1])
last=np.arange(7441,9073)
describe('Returning',np.array([migration((f-1)/48.,0) for f in last]),cloud_track(last))
# One clock for the fluke travelling wave and the flipper sweep.
for ts in [(first-1)/48.,(last-7441)/48.]:
 d=np.diff([cycle_phase(t) for t in ts])
 print('Stroke phase advance, rad/s',round(d.min()*np.pi*6,4),round(d.max()*np.pi*6,4))
 assert d.min()>0

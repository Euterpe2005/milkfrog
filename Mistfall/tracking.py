"""Local motion estimates from decoded luma, without relying on the camera curves.
Use to locate suspicious frames, not as a quality score. Gradients under-report
fast motion and low-contrast or heavily blurred regions are ignored.
"""
from pathlib import Path
import numpy as np
import subprocess as sp
from scipy.ndimage import gaussian_filter, median_filter
from finish import ff, D
import sys

def frames(video):
    size=256*144
    proc=sp.Popen([ff,'-v','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda',
                   '-i',str(video),'-an','-vf','scale_cuda=256:144:format=nv12,hwdownload,format=nv12',
                   '-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
    while True:
        raw=proc.stdout.read(size*3//2)
        if not raw:break
        assert len(raw)==size*3//2
        mono=np.frombuffer(raw,'u1',count=size).reshape(144,256).astype('f4')
        yield gaussian_filter(mono,1.33,mode='nearest',truncate=2.75)
    assert proc.wait()==0

def flow(a,b):
    mid=(a+b)*.5
    y,x=np.gradient(mid)
    t=a-b
    def integrate(z):
        return z.reshape(9,16,16,16).mean((1,3))
    xx,xy,yy,xt,yt=[integrate(z) for z in (x*x,x*y,y*y,x*t,y*t)]
    det=xx*yy-xy*xy
    confidence=det/(xx+yy+.002)
    # Small diagonal ridge stabilises ill-conditioned windows.
    xx+=.032;yy+=.032
    inv=1./(xx*yy-xy*xy)
    vx=(xt*yy-yt*xy)*inv
    vy=(yt*xx-xt*xy)*inv
    return np.stack((vx,vy,confidence),axis=-1).reshape(-1,3)

def estimate(path):
    seq=frames(path)
    a=next(seq); values=[]
    for b in seq:
        values.append(flow(a,b));a=b
    return np.array(values)

def inspect(name,field,first):
    active=field[:,:,2]>.25
    shared=active[:-1]&active[1:]
    d=np.linalg.norm(np.diff(field[:,:,:2],axis=0),axis=2)
    speed=np.linalg.norm(field[:,:,:2],axis=2)
    # The median screens out local edge crossings and individual animated objects.
    def med(a,ok):
        count=ok.sum(1)
        return np.where(count>=10,np.sort(np.where(ok,a,np.inf),axis=1)[np.arange(len(a)),count//2],np.nan)
    bend=med(d,shared);rate=med(speed,active)
    clean=np.flatnonzero(np.isfinite(bend))
    if not len(clean):return
    idx=clean[np.argmax(bend[clean])]
    print('%-23s %04d-%04d     %4d   %6.3f    %6.3f    %6.3f    %6.3f at %04d'%
          (name,first,first+len(field),len(clean),np.nanmedian(rate),
           np.nanmedian(bend),np.nanpercentile(bend,99),bend[idx],idx+first+1))
    return bend,rate

def report(field,start=1):
    print('MISTFALL     /    tracking audit from decoded 256 x 144 luma')
    print('Motion uses spatial gradients on a 16 x 9 grid, excluding low-contrast windows.')
    print('Speed is typical motion per frame. Change is the median local vector change.')
    print('Values are relative diagnostics in analysis pixels, not true optical velocities.\n')
    print('Section                  Frames        Valid   Speed    Change   P99       Peak')
    for name,a,b in [('Cave',49,293),('Door and reveal',279,742),('Whale over falls',742,1044),
                     ('City flight',1044,2369),('Lake',2401,3707),('Town',3745,4863),
                     ('Moon garden',4897,6059),('Mountain',6097,7397),('Whale in clouds',7441,8444),
                     ('Matched transfer',8433,8505),('Return',8494,9042),('Look back',9043,9240)]:
        if a>=start and b<=start+len(field):
            inspect(name,field[a-start:b-start],a)
    print('Frames analysed',len(field)+1)
if __name__=='__main__':
    movie=Path(sys.argv[1])
    start=int(sys.argv[2]) if len(sys.argv)>2 else 1
    field=estimate(movie)
    if start==1:assert len(field)==9287
    report(field,start)

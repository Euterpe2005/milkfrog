"""Look for a synchronised brightness or tint change hidden by a busy shot.
Measure the number of image tiles whose mean brightness or chroma overshoots
both neighbours in the same direction. Report hot frames for human review.
"""
from pathlib import Path
import sys
import subprocess as sp
import numpy as np
from finish import ff,master

def sample(video):
    w,h = 512,288
    vf = f'scale_cuda={w}:{h}:format=nv12,hwdownload,format=nv12'
    cmd = [ff,'-v','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda',
           '-i',str(video),'-an','-vf',vf,'-fps_mode','passthrough','-f','rawvideo','-']
    # Each sample represents a 60 x 60 pixel tile in the original UHD frame.
    block = w*h*3//2
    rows = []
    with sp.Popen(cmd,stdout=sp.PIPE) as reader:
        while True:
            data=reader.stdout.read(block)
            if not data:break
            a=np.frombuffer(data,dtype='u1')
            y=a[:w*h].reshape(36,8,64,8).mean((1,3),dtype=np.float32)
            c=a[w*h:].reshape(36,4,64,4,2).mean((1,3),dtype=np.float32)
            rows.append(np.dstack((y,c)).reshape(-1,3))
        assert reader.wait()==0
    return np.asarray(rows)

def evaluate(grid,step):
    # Compare to matched neighbours on either side. For example, a blue
    # cast only counts when it departs and then returns in the same tiles.
    n=len(grid)
    cover=np.zeros((n,3,2),'f4')
    common=np.zeros((n,3,2),'f4')
    for i in range(step,n-step,128):
        j=min(n-step,i+128)
        c=grid[i:j]
        backward=c-grid[i-step:j-step]
        forward=c-grid[i+step:j+step]
        for k,sign in enumerate((1.,-1.)):
            pulse=np.minimum(sign*backward,sign*forward)
            cover[i:j,:,k]=(pulse>np.array([6.,3.,3.],dtype='f4')).mean(axis=1)
            common[i:j,:,k]=np.median(pulse,axis=1)
    return cover,common

def review(movie):
    grid=sample(movie)
    assert len(grid)==9288
    print('Decoded 9288 frames, 2304 tiles per frame, limited-range 8-bit Y, Cb and Cr.')
    print('Coverage measures tiles overshooting both neighbours by >6 luma or >3 chroma values, in one direction.')
    print('Median gives the peak shared shift. Negative or zero values indicate no shared pulse.')
    for gap in (1,2):
        cover,common=evaluate(grid,gap)
        print('Neighbour distance',gap,'frame(s)')
        for group,lo,hi in [('Film',49,9240),('Push',313,600),('First whale',742,1044),
            ('Pod',7441,9042),('Match',8443,8496)]:
            print(' ',group,lo,hi)
            for i,label in enumerate(('Y','Cb','Cr')):
                fraction=cover[lo-1:hi,i,:]
                strength=common[lo-1:hi,i,:]
                f,s=np.unravel_index(fraction.argmax(),fraction.shape)
                print('    %-2s  %6.3f%% at %04d %s   maximum median %+6.3f' %
                     (label,100*fraction[f,s],f+lo,'+-'[s],strength.max()))
        hot=np.flatnonzero(cover[48:9240].max(axis=(1,2))>.10)+49
        print('  Frames above 10 percent of tiles', len(hot))
        if len(hot):print('  Review frames',','.join(str(int(k)) for k in hot[:50]))
    print('Tile review complete')

if __name__=='__main__':
    review(Path(sys.argv[1]) if len(sys.argv)>1 else master)

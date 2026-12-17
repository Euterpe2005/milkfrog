"""Decoded-picture checks, independent of the 3D motion rig. No video is modified."""
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter
import sys
from cut import changes, crossings
from finish import D

folder = D/'check'

def measure(data):
    rgb = data['color'].astype(float)
    assert rgb.shape == (9288,3) and np.isfinite(rgb).all()
    velocity = np.diff(rgb,axis=0,prepend=rgb[:1])
    next_step = np.roll(velocity,-1,axis=0)
    # A one-frame excursion is the portion of a change immediately reversed.
    flash = .5*(abs(velocity)+abs(next_step)-abs(velocity+next_step))
    delta = data['delta'][:,0]
    med = median_filter(delta,13)
    return dict(step=abs(velocity).max(1), reverse=flash.max(1),
                local=data['block'][:,0], delta=delta, ratio=delta/np.maximum(med,.01))

def range_values(data,lo,hi):
    return {k:v[lo-1:hi] for k,v in data.items()}

def describe(m,lo,hi):
    a = range_values(m,lo,hi)
    def fmt(name):
        ar = a[name]
        return f'{ar.max():6.3f} @ {ar.argmax()+lo:04d}'
    return ('mean RGB step '+fmt('step')+'   reversal '+fmt('reverse')+
            '   tile reversal '+fmt('local')+'   MAD/median %.3f to %.3f'%
            (a['ratio'].min(),a['ratio'].max()))

def inspect(name,metrics):
    print(name)
    for label,lo,hi in [('Picture',49,9240),('Door',278,637),('Daybreak whale',742,1044),
                       ('Whale migration',7441,9042),('Valley match',8445,8494)]:
        print(f'  {label:17} {lo:04}..{hi:04}    '+describe(metrics,lo,hi))
    print('  Peak mean RGB step including head and tail fades %.4f'%metrics['step'].max())
    print('  Unchanged adjacent frames in active picture',np.count_nonzero(metrics['delta'][48:9240]==0))

def review(version):
    before = folder/'before.npz'
    with np.load(folder/(version+'.npz')) as a:
        after = measure(a)
    print('MISTFALL    /    3840 x 2160    /    48 fps    /    decoded colour and motion')
    print('Frames numbered from 1. Picture statistics sampled from each decoded frame at 256 x 144.')
    print('RGB step is the greatest change of a frame-mean channel on a scale of 0-255.')
    print('Reversal measures the part of this change undone on the next frame.')
    print('Tile reversal averages the same measurement on 16 x 16 tiles and all three channels.')
    print('MAD/median = mean absolute adjacent pixel difference / 13-frame rolling median.')
    print('Ratio excludes one second at each end of the film to avoid the fades.\n')
    if before.exists():
        with np.load(before) as b:inspect('Earlier export',measure(b))
    inspect('Review cut '+version,after)
    print('\nMoving camera overlaps, including two guard frames on either side')
    print('Start  End    Length   Peak RGB step   Peak reversal   MAD/median range')
    for f,n in sorted({**changes,**crossings}.items()):
        lo = f if f==8445 else f-n
        hi = lo+n-1
        part = range_values(after,lo-2,hi+2)
        print('%04d   %04d     %2d        %7.3f         %7.3f       %6.3f to %6.3f'%
              (lo,hi,n,part['step'].max(),part['reverse'].max(),
               part['ratio'].min(),part['ratio'].max()))
    # These are project-specific alarms for a second look, not perceptual scores.
    hot=(after['ratio']>1.60)|(after['ratio']<.55)|(after['step']>5)|(after['reverse']>1.25)
    flagged=np.flatnonzero(hot[48:9240])+49
    print('\nReview flags (ratio outside 0.55..1.60, step > 5 or reversal > 1.25)',len(flagged))
    if len(flagged):print('First 30 frames',flagged[:30])
    assert np.all(after['delta'][48:9240]>0.)
    print('All active video frames show a decoded change.')
if __name__=='__main__':
    review(sys.argv[1] if len(sys.argv)>1 else 'after')

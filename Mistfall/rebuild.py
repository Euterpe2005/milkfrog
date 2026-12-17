"""Rebuild the local 4K edition without replacing either delivered file."""
import argparse
import importlib.util
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from finish import D, C, ff
from container_check import inspect

ROOT = D.parent
CHECK = D / 'check'
POSE = ROOT / 'Tide/cache/Pose.blend'
ACTOR = POSE.with_name('actor.bin')
BLENDER = Path(r'D:\App\Blender\blender.exe')
MOVIE = CHECK / 'Mistfall-Cinema.mp4'
SCENE = ROOT / 'Mistfall-Edit.blend'
PY = [sys.executable, '-B', '-u']
BASE = [BLENDER, '--factory-startup', '-noaudio', '-t', '1', '-b']


def run(*command, report=None):
    if report is None:
        subprocess.run(command, cwd=ROOT, check=True)
        return
    with (CHECK / report).open('wb') as stream:
        subprocess.run(command, cwd=ROOT, check=True, stdout=stream, stderr=subprocess.STDOUT)
    print('Saved', report, flush=True)


def blend(file, name, *args, report=None):
    head = BASE if file is None else [*BASE,file]
    tail = ['--',*args] if args else []
    run(*head, '--python-exit-code', '1', '-P', D/name, *tail, report=report)


def check():
    if sys.version_info[:2] != (3,13):
        raise RuntimeError('The local GPU loader expects Python 3.13.')
    for module in ('numpy','PIL','scipy'):
        if importlib.util.find_spec(module) is None:
            raise ModuleNotFoundError(module)
    for path in (POSE, BLENDER, Path(ff), ROOT/'Pearl/contact.py', ROOT/'Pearl/frame1.npy',
                 ROOT/'Tide/cache/song.wav', D/'River.wav', C/'chapters.ffmeta',
                 ROOT/'Horizon/cache/carving.npz', ROOT/'Horizon/cache/inlay.npz',
                 ROOT/'UHD/cache/door.npz', ROOT/'UHD/cache/noise.bin',
                 ROOT/'UHD/cache/vapor.bin', C/'actor.npz', C/'closed.npz',
                 C/'whale.npz', C/'grip.npz', C/'billow.bin', C/'bounce.bin'):
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(path)
    if not (ROOT/'UHD/tools').is_dir():
        raise FileNotFoundError('UHD/tools')
    for name, n in [('shots',3244), ('voyage',6044), ('longshots',9288)]:
        a = np.load(C/(name+'.npy'))
        if a.shape != (n,19) or not np.isfinite(a).all():
            raise ValueError(name)
    with wave.open(str(D/'River.wav'), 'rb') as s:
        assert (s.getnframes(),s.getframerate(),s.getnchannels()) == (9288000,48000,2)
    print('Inputs ready. Missing transient files will be regenerated for a build.',flush=True)


def pose_cache():
    if not ACTOR.is_file():
        blend(POSE,'rebake.py')
    with np.load(C/'actor.npz') as actor:
        expected = 1824 * len(actor['col']) * 6 * 4
    if ACTOR.stat().st_size != expected:
        raise ValueError('Incomplete Tide/cache/actor.bin')
    blend(POSE,'rebake.py','--compare')
    run(*PY,D/'touch.py')
    run(*PY,D/'cut.py')


def film():
    # Adjacent cameras consume overlapping frames from the following sequence.
    os.environ['SUBFRAMES']='3'
    os.environ['AA']='4'
    os.environ.pop('NO_INDIRECT',None)
    for j in (5,6,4,3,2,1,0):
        print('Rendering segment', j, flush=True)
        args = ('render','3840','release',str(j)) if j in (0,6) else ('outer','3840',str(j),'release')
        blend(None,'gpu.py',*args)
    run(*PY,D/'release.py','3840','--candidate')
    run(*PY,D/'container_check.py',MOVIE,report='container.txt')
    run(*PY,D/'verify.py','--gpu','--candidate',report='filmtest.txt')
    run(*PY,D/'temporal.py','after',MOVIE,report='after.txt')
    run(*PY,D/'continuity.py','after',report='continuity.txt')
    run(*PY,D/'tracking.py',MOVIE,report='tracking.txt')
    run(*PY,D/'flicker.py',MOVIE,report='tiles.txt')
    print('Review the film and the continuity report in Mistfall/check.', flush=True)


def project():
    blend(POSE,'final.py','--candidate')
    blend(SCENE,'validate.py',report='validation.txt')
    print('Validated',SCENE,flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',nargs='?',default='check',choices=('check','film','project','all'))
    mode = parser.parse_args().mode
    check()
    if mode == 'check':
        inspect(ROOT/'Mistfall-Cinema.mp4')
    else:
        CHECK.mkdir(exist_ok=True)
        pose_cache()
        if mode in ('film','all'):
            film()
        if mode in ('project','all'):
            project()

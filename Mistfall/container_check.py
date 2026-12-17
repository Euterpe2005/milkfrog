"""Read-only checks for the delivered MP4, the master mix and all chapter cues."""
from fractions import Fraction
from pathlib import Path
import hashlib
import subprocess
import sys
import wave
from finish import D, C, master, ff

def read_chapters(text):
    for item in text.split('[CHAPTER]')[1:]:
        head = dict(line.split('=', 1) for line in item.splitlines() if '=' in line)
        unit = Fraction(head['TIMEBASE'])
        yield int(head['START'])*unit, int(head['END'])*unit, head['title']

def inspect(path):
    path = Path(path)
    with path.open('rb') as f:
        # moov before mdat allows playback without waiting for the entire file.
        top = []
        n = path.stat().st_size
        while f.tell() < n:
            start = f.tell()
            size = int.from_bytes(f.read(4), 'big')
            ident = f.read(4)
            if size == 1:
                size = int.from_bytes(f.read(8), 'big')
            if size == 0:
                size = n - start
            assert 8 <= size <= n-start, (start, size)
            top.append(ident)
            f.seek(start + size)
        assert top.index(b'moov') < top.index(b'mdat')
        f.seek(0)
        print(path.name, n, 'bytes, fast start')
        print('SHA256', hashlib.file_digest(f, 'sha256').hexdigest())
    cmd = [ff, '-hide_banner', '-i', str(path), '-map_metadata', '0',
           '-map_chapters', '0', '-f', 'ffmetadata', '-']
    res = subprocess.run(cmd, check=True, capture_output=True)
    description = res.stderr.decode('utf-8', errors='replace')
    for tag in ('3840x2160', '48 fps', '12288 tbn', 'h264 (High)', 'yuv420p(tv, bt709, progressive)',
                'Audio: aac (LC)', '48000 Hz, stereo'):
        assert tag in description, tag
    for line in description.splitlines():
        if 'Stream #' in line and ('Video:' in line or 'Audio:' in line):
            print(line.strip())
    actual = list(read_chapters(res.stdout.decode('utf-8-sig')))
    wanted = list(read_chapters((C/'chapters.ffmeta').read_text(encoding='utf-8-sig')))
    assert len(actual) == len(wanted) == 11
    previous = 0
    for (a,b,title),(p,q,name) in zip(actual,wanted):
        assert title == name and a == previous and b > a
        assert max(abs(a-p),abs(b-q)) <= Fraction(1,2000)
        previous = b
    assert previous == Fraction(9288,48)
    print(len(actual), 'chapter names and boundaries verified, max tolerance 0.5 ms, duration', float(previous))
    for wav, frames in [(D.parent/'Tide/cache/song.wav', 9287680), (D/'River.wav', 9288000)]:
        with wave.open(str(wav),'rb') as s:
            assert (s.getnframes(),s.getframerate(),s.getnchannels()) == (frames,48000,2)
            print(wav.name, frames, 'stereo frames at 48 kHz')
    print('Container checks complete')

if __name__ == '__main__':
    inspect(sys.argv[1] if len(sys.argv)>1 else master)

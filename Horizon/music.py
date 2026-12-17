from pathlib import Path
D=Path(__file__).resolve().parent.parent
src=(D/'UHD'/'score.py').read_text(encoding='utf-8-sig')
p=src.split('# A pentatonic')[0].replace("n=sr*18","n=sr*38").replace('sec(18)','sec(38)').replace('t-6.35','t-10.53').replace('(112*(i+.96)/13)/24 if i<13 else (150+8*(i-13+.96))/24','(312*(i+.954)/13)/48 if i<13 else (492+24.4*(i-13+.954))/48').replace('(.11 if i<13 else .075)','(.081 if i<13 else .058)')
for k in ['5.46','5.54','5.48','5.87','8.41','5.58','5.71']:p=p.replace(k,str(float(k)+4.05))
exec(p)
for t0,h,d,pan in [(18.15,141,3.1,-.4),(22.7,85,4.8,.29),(28.54,135,3.3,.18)]:
 t=sec(d)
 ph=np.cumsum(h*(.94+.14*np.sin(t*1.4)+.024*np.sin(t*7)-.15*t/d))*2*pi/sr
 panadd(t0,np.sin(np.pi*t/d)**2*.058*(np.sin(ph)+.29*np.sin(ph*2)+.17*np.sin(ph*3)),pan,.73)
for t0 in [1.6,5.6,7.77,8.24,30.18]:
 resonant(t0,1319,.011,.73,.28,True)
exec(src.split('# Stereo impulse tails')[1].split('master*=edge')[0])
from scipy.io.wavfile import read
sr0,m=read(D/'Horizon'/'cache'/'music.wav')
m=m[151200:151200+n].astype(float)/32768
master=master*.61+m*.89
master*=edge(sec(38),.64,1.47)[:,None]
master=.947*master/np.abs(master).max()
write(D/'Horizon'/'Sky.wav',sr,(master*32766).astype('int16'))
print('Audio ready',len(master)/sr)

from pathlib import Path
D=Path(__file__).resolve().parent.parent
src=(D/'UHD'/'score.py').read_text(encoding='utf-8-sig')
p=src.split('# A pentatonic')[0].replace("n=sr*18","n=sr*56").replace('sec(18)','sec(56)').replace('t-6.35','t-10.53').replace('(112*(i+.96)/13)/24 if i<13 else (150+8*(i-13+.96))/24','(312*(i+.954)/13)/48 if i<13 else (492+24.4*(i-13+.954))/48').replace('(.11 if i<13 else .075)','(.081 if i<13 else .058)')
for k in ['5.46','5.54','5.48','5.87','8.41','5.58','5.71']:p=p.replace(k,str(float(k)+4.05))
p=p.replace('range(23)','range(25)').replace('312*(i+.954)/13','312*(i+.954)/15').replace('if i<13','if i<15').replace('i-13+.954','i-15+.954')
exec(p)
for t0,h,d,pan in [(35.85,141,3.1,-.4),(40.7,85,4.8,.29),(46.54,135,3.3,.18)]:
 t=sec(d)
 ph=np.cumsum(h*(.94+.14*np.sin(t*1.4)+.024*np.sin(t*7)-.15*t/d))*2*pi/sr
 panadd(t0,np.sin(np.pi*t/d)**2*.058*(np.sin(ph)+.29*np.sin(ph*2)+.17*np.sin(ph*3)),pan,.73)
for at,pan,d,level in [(18.67,-.7,4.56,.042),(22.66,.51,3.86,.026),(27.63,.1,4,.023),(32.14,-.19,3.72,.024)]:
 t=sec(d)
 env=np.sin(np.pi*t/d)**3
 panadd(at,(noise(t,60,581)+.35*noise(t,821,3670))*level*env,pan,.29)
for at,pan in [(24.41,.58),(28.65,-.72),(29.18,.68),(33.73,-.6)]:
 resonant(at,783,.013,1.86,pan,True)
for t0 in [1.6,5.6,7.77,8.24,48.18]:
 resonant(t0,1319,.011,.73,.28,True)
exec(src.split('# Stereo impulse tails')[1].split('master*=edge')[0])
from scipy.io.wavfile import read
sr0,m=read(D/'Tide'/'cache'/'song.wav')
m=m[1927200:1927200+n].astype(float)/32768
master=master*.61+m*.89
master*=edge(sec(56),.64,1.47)[:,None]
master=.947*master/np.abs(master).max()
write(D/'Tide'/'River.wav',sr,(master*32766).astype('int16'))
print('Audio ready',len(master)/sr)


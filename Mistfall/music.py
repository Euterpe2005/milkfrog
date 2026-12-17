from pathlib import Path
D=Path(__file__).resolve().parent.parent
src=(D/'UHD'/'score.py').read_text(encoding='utf-8-sig')
p=src.split('# A pentatonic')[0].replace("n=sr*18","n=9288000").replace('sec(18)','sec(193.5)').replace('t-6.35','t-10.53').replace('(112*(i+.96)/13)/24 if i<13 else (150+8*(i-13+.96))/24','(312*(i+.954)/13)/48 if i<13 else (492+24.4*(i-13+.954))/48').replace('(.11 if i<13 else .075)','(.081 if i<13 else .058)')
for k in ['5.46','5.54','5.48','5.87','8.41','5.58','5.71']:p=p.replace(k,str(float(k)+4.05))
p=p.replace('range(23)','range(25)').replace('312*(i+.954)/13','312*(i+.954)/15').replace('if i<13','if i<15').replace('i-13+.954','i-15+.954')
exec(p)
for t0,h,d,pan in [(155.85,141,3.1,-.4),(175.97,85,4.8,.29),(182.21,135,3.3,.18)]:
 t=sec(d)
 ph=np.cumsum(h*(.94+.14*np.sin(t*1.4)+.024*np.sin(t*7)-.15*t/d))*2*pi/sr
 panadd(t0,np.sin(np.pi*t/d)**2*.058*(np.sin(ph)+.29*np.sin(ph*2)+.17*np.sin(ph*3)),pan,.73)
for at,pan,d,level in [(18.67,-.7,4.62,.042),(22.66,.51,3.86,.026),(27.63,.1,4,.023),(32.14,-.19,3.72,.024)]:
 t=sec(d)
 env=np.sin(np.pi*t/d)**3
 panadd(at,(noise(t,60,581)+.35*noise(t,821,3670))*level*env,pan,.29)
for pan in [-.74,.74]:
 t=sec(9.7)
 swell=np.sin(pi*t/9.7)**2
 panadd(15.45,(noise(t,40,189)*.036+noise(t,269,900)*.021+noise(t,1800,7200)*.008)*swell*(1-.29*pan),pan,.12)
 t=sec(7.8)
 panadd(36.65,noise(t,52,295)*.018*np.sin(pi*t/7.8)**2,pan,.35)
resonant(38.47,196,.045,5.37,.11,True)
for at,pan in [(24.41,.58),(28.65,-.72),(29.18,.68),(33.73,-.6)]:
 resonant(at,783,.013,1.86,pan,True)
for t0 in [1.6,5.6,7.77,8.24,188.94]:
 resonant(t0,1319,.011,.73,.28,True)
# Stereo wash and resonances follow the exposed water, the stair flumes and the closing wingbeat.
for start,dur,level,low,high,pan in [
 (49.,15.,.017,87,464,-.7),(52.,19.,.011,223,1620,.59),(65.,12.,.014,48,183,.22),
 (77.,19.,.014,147,713,.41),(80.,17.,.012,310,1130,-.51),(101.,23.,.01,305,1700,-.29),
 (105.,21.,.012,110,485,.68),(126.,17.,.037,67,866,-.69),(134.,17.,.035,77,1310,.64),
 (150.,16.,.022,47,328,-.33),(161.,17.,.019,57,413,.12),(177.,16.,.014,118,1153,-.36),
 (184.,9.5,.009,319,2288,.53)]:
 t=sec(dur);swell=np.sin(t*pi/dur)**1.5
 panadd(start,noise(t,low,high)*level*swell*(.96+.17*np.sin(t*1.77)),pan,.22)
for a,h,p0 in [(51.2,262,-.37),(60.4,394,.28),(67.95,196,-.18),(78.12,1046,.52),(92.61,783,-.59),
 (101.89,784,-.32),(110.21,1320,.54),(119.54,1046,-.49),(127.,196,.07),(137.,392,-.59),
 (144.75,196,.13),(155.,261,-.41),(168.,174,.14),(187.5,786,.37)]:
 resonant(a,h,.019 if h>500 else .032,2.6 if h>500 else 4.85,p0,True)
# Soft, directional breath synchronised with the vapour escaping the blowholes.
t=sec(3.41)
air=noise(t,127,953)*.024+noise(t,1260,5350)*.011
swell=edge(t,.184,2.74)*(.89+.071*np.sin(t*6.53)+.031*np.sin(21.4*t))
panadd(158.41,air*swell,-.16,.48)
# A close pair of papery downstrokes on the two passes by the lens.
for at,pan,level in [(7.52,-.22,.009),(189.85,.43,.008)]:
 t=sec(1.94)
 breath=(.49+.51*np.cos(2*pi*5.43*t+.39*np.sin(7.3*t)))**2
 panadd(at,noise(t,491,4032)*breath*level*edge(t,.59,1.08),pan,.24)
exec(src.split('# Stereo impulse tails')[1].split('master*=edge')[0])
from scipy.io.wavfile import read
sr0,m=read(D/'Tide'/'cache'/'song.wav')
assert sr0==sr and 0<=n-len(m)<1000
m=np.pad(m.astype(float)/32768,((0,n-len(m)),(0,0)))
# The full track includes its own head and release. Keep the musical transient at sample zero.
master=master*.61+m*.884
master*=edge(sec(193.5),.012,1.47)[:,None]
master=.947*master/np.abs(master).max()
write(D/'Mistfall'/'River.wav',sr,(master*32766).astype('int16'))
print('Audio ready',len(master)/sr)


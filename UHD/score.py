"""Original score and Foley for Beyond. Run with Python, NumPy and SciPy."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
D=Path(__file__).resolve().parent.parent
sr=48000
n=sr*18
rng=np.random.default_rng(305)
pi=np.pi
master=np.zeros((n,2))
room=master.copy()
def sec(d):return np.arange(round(sr*d))/sr
def freq(k):return 440*2**((k-69)/12)
def norm(a):return a/(np.sqrt(np.mean(a*a))+1e-8)
def noise(t,lo,hi):
 return norm(signal.sosfilt(signal.butter(3,[lo,hi],btype='band',fs=sr,output='sos'),rng.normal(size=len(t))))
def panadd(at,y,pan=0,wet=.27):
 i=round(at*sr);k=min(len(y),n-i)
 if k<=0:return
 xy=y[:k,None]*np.array([np.sqrt(.5-pan/2),np.sqrt(.5+pan/2)])
 master[i:i+k]+=xy;room[i:i+k]+=xy*wet
def edge(t,att,rel):
 return np.minimum(1,t/att)**1.3*np.minimum(1,(t[-1]-t)/rel)**1.5
def resonant(at,hz,amp,d=3,pan=0,metal=False):
 t=sec(d);y=t*0
 for i,(ratio,vol) in enumerate([(1,1),(2.003,.36),(3.013,.16),(4.04,.07),(5.1,.038)] if not metal else [(1,1),(2.72,.44),(4.67,.25),(6.5,.082)]):
  y+=vol*np.sin(2*pi*hz*ratio*t)*np.exp(-(3+i*.95)*t/d)
 y+=.28*np.sin(2*pi*hz*1.002*t)*np.exp(-4.2*t/d)
 panadd(at,amp*y*edge(t,.008,.28),pan,.52)
def chord(at,keys,d,amp,attack):
 t=sec(d)
 env=(.5-.5*np.cos(np.minimum(1,t/attack)*pi))*(.5-.5*np.cos(np.minimum(1,(t[-1]-t)/(d*.47))*pi))
 for i,k in enumerate(keys):
  hz=freq(k)
  for j,pan in enumerate([-.62,.65]):
   phase=2*pi*hz*t*(1+(j-.5)*.004)+rng.random()*pi+.065*np.sin(2*pi*(4.7+.18*i)*t)
   y=sum(np.sin(phase*m+rng.uniform(-.4,.4))*w for m,w in enumerate([0,1,.39,.21,.113,.067,.036,.019]))
   y+=.07*noise(t,1.05*hz,hz*3)
   panadd(at,amp*(.83 if i>1 else 1.13)*y*env*(.82+.18*np.sin(i+2*t)),pan,.45)
# Cool air, distant water and damp stone footsteps
t=sec(18)
for pan in [-.83,.83]:
 air=noise(t,100,460)*.011+noise(t,710,1800)*.003
 panadd(0,air*(.7+.27*np.sin(1.88*t+pan))*edge(t,.45,1.4),pan,.07)
 mist=.008*noise(t,150,710)+.005*noise(t,910,4400)
 panadd(0,mist*edge(t,.2,1.8)*np.clip((t-6.35)/2.3,0,1),pan,.03)
for i in range(23):
 at=(112*(i+.96)/13)/24 if i<13 else (150+8*(i-13+.96))/24
 amp=(.11 if i<13 else .075)*rng.uniform(.78,1.08)
 t=sec(.39)
 y=.62*np.sin(2*pi*(88*t+.79*(1-np.exp(-t*65))))*np.exp(-27*t)
 y+=noise(t,118,450)*.42*np.exp(-30*t)+.19*noise(t,870,3700)*np.exp(-40*t)
 y+=noise(t,600,5200)*.052*np.exp(-((t-.066)/.04)**2)
 panadd(at,y*amp*edge(t,.004,.02),.18*(-1)**i,.54)
for at,hz,p in [(.42,1470,-.33),(2.22,983,.51),(3.92,1174,-.66)]:
 t=sec(.55)
 panadd(at,np.sin(2*pi*hz*(t-.018*(1-np.exp(-44*t))))*.025*np.exp(-t*16)*edge(t,.009,.1),p,.75)
# Ring, hinge and wood strain
resonant(5.46,531,.066,1.42,.25,True)
resonant(5.54,808,.028,1.23,.34,True)
for at,a in [(5.48,.23),(5.87,.17),(8.41,.078)]:
 t=sec(1)
 panadd(at,a*(.8*np.sin(2*pi*(55*t+.68*(1-np.exp(-43*t))))*np.exp(-11*t)+.34*noise(t,98,440)*np.exp(-21*t)+.13*noise(t,520,2200)*np.exp(-60*t))*edge(t,.004,.15),-.08,.49)
t=sec(2.69)
hz=125+23*np.sin(t*3.12)+7*np.sin(t*8.2)+3*np.sin(t*42)+1.4*noise(t,10,60)
phase=np.cumsum(hz)*2*pi/sr
y=sum(np.sin(phase*i)*w for i,w in enumerate([0,.51,.29,.15,.18,.08,.053,.051]))*(.57+.42*np.sin(19*t+3*np.sin(t*9))**2)
y+=noise(t,60,199)*.7+noise(t,415,1400)*.094
panadd(5.58,y*edge(t,.38,1.2)*.074,-.26,.45)
t=sec(3.6)
panadd(5.71,(noise(t,60,390)*.027+noise(t,820,3300)*.007)*edge(t,1.53,2.07),0,.43)
# A pentatonic bell motif opening out into strings
chord(0,[38,45,52,57],5.69,.016,.93)
chord(3.35,[33,45,52,59],4.15,.018,1.37)
for at,k,a in [(.34,69,.047),(1.49,76,.033),(2.86,74,.052),(4.41,64,.044),(5.08,69,.025)]:
 resonant(at,freq(k),a,3.25,-.23)
chord(5.72,[26,38,45,54,57,64],5.53,.031,1.71)
chord(8.74,[31,43,50,59,62,69],4.66,.026,1.32)
chord(11.46,[33,45,52,59,64,69],4.22,.027,1.4)
chord(13.94,[38,45,50,54,61,66],4.1,.022,1.32)
for j,(at,k) in enumerate([(6.52,57),(6.85,64),(7.08,69),(7.38,76),(7.98,78),(8.86,81),(9.69,78),(10.17,76),(10.86,74),(11.56,71),(12.23,69),(12.61,76),(13.53,73),(14.35,69),(15.15,66),(15.97,69),(16.21,74),(16.52,81)]):
 resonant(at,freq(k),.049 if k<76 else .035,2.71,.35*np.sin(j))
 if j%3==1:resonant(at+.057,freq(k+12),.011,2.25,-.56,True)
for at in [8.5,8.78,10.16,11.55,12.16]:
 t=sec(.26);phase=np.cumsum(1850+420*np.sin(17*t)+rng.uniform(-260,260))*2*pi/sr
 panadd(at,(np.sin(phase)+.16*np.sin(phase*2))*.011*edge(t,.111,.149),rng.uniform(-.68,.68),.4)
# Stereo impulse tails
for i in [0,1]:
 t=sec(2.63)
 ir=signal.sosfilt(signal.butter(2,5100,fs=sr,output='sos'),rng.normal(size=len(t)))*np.exp(-3.3*t)*np.clip((t-.029)/.023,0,1)
 ir=ir/np.linalg.norm(ir)
 master[:,i]+=signal.fftconvolve(room[:,i],ir)[:n]*.67
master=signal.sosfilt(signal.butter(2,32,'high',fs=sr,output='sos'),master,axis=0)
master*=edge(sec(18),.14,.96)[:,None]
master=np.tanh(master/np.max(np.abs(master))*1.37)*.954
write(D/'UHD'/'River.wav',sr,(master*32766).astype('int16'))
print('Duration',len(master)/sr,'Peak',np.max(abs(master)),'RMS',np.sqrt(np.mean(master**2)))


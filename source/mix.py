from pathlib import Path
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d
D=Path(__file__).resolve().parent.parent
sr,bed=read(D/'Beyond.wav')
_,laugh=read(D/'source'/'laughter.wav')
laugh=sosfilt(butter(2,72,btype='highpass',fs=sr,output='sos'),laugh/32768.)
n=462*2000
out=np.zeros((n,2));t=np.arange(n)/sr
out[:len(bed)]=bed/32768.
# Retain music and room atmosphere under the supplied belly laugh
out*=(1-.65*np.clip((t-14.56)/.65,0,1))[:,None]
start=int(14.64*sr)
vo=np.zeros(n)
vo[start:start+round(4.39*sr)]=laugh[:round(4.39*sr)]
vo*=np.clip((t-14.94)/.062,0,1)*np.clip((19.02-t)/.12,0,1)
for k in [0,1]:
 wet=np.roll(vo,1467+k*432)*.068+np.roll(vo,3257-k*254)*.038
 out[:,k]+=np.tanh((vo+wet)*2.54)*.88
out=np.clip(out,-.93,.93)
write(D/'Milkfrog_mix.wav',sr,np.int16(32767*out))
en=gaussian_filter1d(np.abs(vo).reshape(462,-1).mean(axis=1),.66)
np.savetxt(D/'source'/'pulse.txt',np.clip(en/.063,0,1))
print('peak',np.max(abs(out)),len(out)/sr,'s')

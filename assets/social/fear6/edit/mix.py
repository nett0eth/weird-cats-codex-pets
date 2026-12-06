import numpy as np, subprocess, wave
SR=48000; DUR=37.0; A='/home/user/fear6/audio/'
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',A+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); x=np.frombuffer(r.stdout,np.float32).reshape(-1,2); return x/np.abs(x).max()
dark=load('dark_7.mp3'); hope=load('hope_0.mp3')
N=int(SR*DUR); t=np.arange(N)/SR; out=np.zeros((N,2),np.float32)
def seg(m,off):
    i=np.clip(((t+off)*SR).astype(int),0,len(m)-1); return m[i]
gd=np.where(t<16.0,1.0,0.0); k=(t>=15.7)&(t<16.0); gd[k]=(16.0-t[k])/.3
gd[t<2.0]*=.7
gh=np.zeros(N); k=t>=17.5; gh[k]=np.clip((t[k]-17.5)/1.5,0,1)*.8; gh[(t>=26.6)&(t<27.0)]=0; gh[t>=27.0]=1.0
gh[t>=31.0]=0
out+=seg(dark,14.0)*gd[:,None]*.9 + seg(hope,4.5)*gh[:,None]*.9
rng=np.random.default_rng(7)
# music tail: the last beat before the end card rings out through a long reverb
i0=int(31.0*SR); src=out[i0-int(.5*SR):i0].copy()
L=int(5.5*SR); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/SR/1.4); ir/=np.sqrt((ir**2).sum())
from numpy.fft import rfft, irfft
def conv(x,h):
    n=len(x)+len(h); n2=1<<(n-1).bit_length(); return irfft(rfft(x,n2)*rfft(h,n2),n2)[:n]
for ch in (0,1):
    y=conv(src[:,ch],ir)*1.6; y=y[int(.5*SR):]; e=min(len(y),N-i0); out[i0:i0+e,ch]+=y[:e]
# warm pad chord F major under the end card, slow swell and long fade
tt=t-31.0; env=np.clip(tt/.4,0,1)*np.clip(1-(tt-1.0)/5.0,0,1)**1.3*(tt>=0)
pad=sum(np.sin(2*np.pi*f*t+ph)*a for f,a,ph in ((87.31,.5,0),(174.61,.35,1),(220.0,.3,2),(261.63,.25,3),(349.23,.18,4),(440.0,.1,5)))
out+=(pad*env*.35)[:,None]
# crash on STILL WEIRD and on STAY WEIRD
def crash(t0,g,dec):
    n=int(dec*3*SR); x=rng.standard_normal(n); x=np.diff(x,prepend=0)*np.exp(-np.arange(n)/SR/dec); i=int(t0*SR); e=min(n,N-i); out[i:i+e]+=(x[:e]*g)[:,None]
crash(27.0,.18,1.2); crash(32.0,.12,1.6)
# shimmer bell on STAY WEIRD
tb=t-32.0; bell=sum(np.sin(2*np.pi*f*t)*a for f,a in ((698.46,.5),(880,.35),(1046.5,.3)))*np.exp(-np.clip(tb,0,None)/1.3)*(tb>=0)
out+=(bell*.12)[:,None]
w=wave.open(A+'sfx.wav'); s=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
s=s/np.abs(s).max()*.9; out[:min(N,len(s))]+=s[:N]*.8
out=np.tanh(out*1.1)*.92
fo=np.ones(N); k=t>DUR-.8; fo[k]=(DUR-t[k])/.8; out*=fo[:,None]
ww=wave.open(A+'mix.wav','wb'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR); ww.writeframes((out*32767).astype(np.int16).tobytes()); ww.close()
print('peak',np.abs(out).max())

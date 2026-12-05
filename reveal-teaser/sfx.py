import numpy as np, wave
sr=44100; D=29.0; n=int(sr*D)
def rd(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768; return x
a=rd('a.wav'); b=rd('b.wav')
mus=np.zeros((n,2),np.float32)
fa=int(0.012*sr)
a[-fa:]*=np.linspace(1,0,fa)[:,None]; b[:fa]*=np.linspace(0,1,fa)[:,None]
mus[:len(a)]+=a; i0=len(a); L=min(len(b),n-i0); mus[i0:i0+L]+=b[:L]
fx=np.zeros(n,np.float32); rng=np.random.default_rng(1)
def add(t,s,g=1.0):
    i=int(t*sr); L=min(len(s),n-i); fx[i:i+L]+=g*s[:L]
def boom(dur=0.7,f0=95,f1=38):
    t=np.arange(int(dur*sr))/sr; f=f1+(f0-f1)*np.exp(-t*9); ph=2*np.pi*np.cumsum(f)/sr
    s=np.sin(ph)*np.exp(-t*4.5); c=rng.normal(0,1,len(t))*np.exp(-t*60)*0.5
    return np.tanh(1.6*(s+c))
def kick(): return boom(0.25,140,50)*0.8
def whoosh(dur):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t))
    # simple rising lowpass via moving average shrinking
    out=np.zeros_like(x); y=0
    for k in range(len(x)):
        a=0.02+0.5*(t[k]/dur)**2; y+=a*(x[k]-y); out[k]=y
    return out*(t/dur)**2*1.2
for t in [1.6,4.8,8.8,9.2,13.6,14.0,24.8,25.6,26.4]: add(t,boom(),0.55)
for t in [3.2,4.0,5.6,6.4,6.8,7.2,7.6,8.0,17.6,18.0,18.4,18.8,19.2,19.6]: add(t,kick(),0.35)
add(9.6,boom(1.2,80,30),0.8); add(23.6,boom(1.4,85,28),0.9)
w=whoosh(0.8); add(9.6-0.8,w,0.35); w2=whoosh(0.6); add(23.6-0.6,w2,0.4); add(20.0-0.4,whoosh(0.4),0.25)
mix=mus*0.85+fx[:,None]*0.9
# end fade
fe=int(0.9*sr); mix[-fe:]*=np.linspace(1,0,fe)[:,None]
mix=np.tanh(mix*1.05)
o=wave.open('mix.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); o.close()
print('ok',mix.shape, np.abs(mix).max())

import numpy as np, wave, sys, subprocess
sr=44100; b=.6; D=43*b+4.0; n=int(sr*D); rng=np.random.default_rng(1)
def rd(f):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar','44100','-ac','2','_m.wav'],check=True)
    w=wave.open('_m.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
fx=np.zeros(n,np.float32)
def add(t,s,g=1.0):
    i=int(t*sr); L=min(len(s),n-i)
    if L>0 and i>=0: fx[i:i+L]+=g*s[:L]
def boom(dur=0.7,f0=95,f1=38):
    t=np.arange(int(dur*sr))/sr; f=f1+(f0-f1)*np.exp(-t*9); ph=2*np.pi*np.cumsum(f)/sr
    return np.tanh(1.6*(np.sin(ph)*np.exp(-t*4.5)+rng.normal(0,1,len(t))*np.exp(-t*60)*.5))
def taiko(): 
    t=np.arange(int(.45*sr))/sr; f=62+70*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/sr
    return np.tanh(2.2*(np.sin(ph)*np.exp(-t*9)+rng.normal(0,1,len(t))*np.exp(-t*90)*.6))
def whoosh(dur):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t)).astype(np.float32); out=np.zeros_like(x); y=0.
    for k in range(len(x)):
        a=.02+.5*(t[k]/dur)**2; y+=a*(x[k]-y); out[k]=y
    return out*(t/dur)**2*1.2
def thunder(dur=2.2):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t)); k=np.exp(-np.arange(400)/120.); x=np.convolve(x,k,'same')/8
    return np.tanh(x*np.exp(-t*1.6)*(1+2*np.exp(-t*25)))
def crack():
    t=np.arange(int(.5*sr))/sr; x=rng.normal(0,1,len(t))*(rng.random(len(t))>.97)*5; x=np.convolve(x,np.exp(-np.arange(40)/6),'same'); return x*np.exp(-t*5)*.5
def grind(dur):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t)); x=np.convolve(x,np.ones(180)/180,'same')*14; return np.tanh(x*(1+.5*np.sin(2*np.pi*11*t)))*np.minimum(1,t/.3)*np.minimum(1,(dur-t)/.3)*.5
def rainbed(dur):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t)); x=x-np.convolve(x,np.ones(8)/8,'same'); return x*.06*np.minimum(1,t/.5)*np.minimum(1,(dur-t)/.4)
B=lambda k:k*b
add(0,rainbed(B(18)),1.0)
add(0.0,thunder(2.4),.8); add(B(2),taiko(),.5)
add(B(4),boom(.9,80,32),.7); add(B(4)+.2,grind(2.6),.8); add(B(4)+2.7,boom(1.2,70,28),.9); add(B(4)+2.7,taiko(),.8)
add(B(10)+.15,thunder(2.2),1.2); add(B(10)+.15,boom(1.0,110,34),1.0); 
for k in range(8): add(B(10)+.5+k*.2+rng.random()*.05,crack(),.6)
for k in range(10): add(B(14)+k*.11,crack(),.5+.04*k)
add(B(16)-.9,whoosh(.9),.6); add(B(16),boom(2.2,90,24),1.3); add(B(16),thunder(2.5),1.0)
add(B(18),boom(1.2,90,30),1.0); add(B(18),taiko(),1.0)
for k in range(18,42): add(B(k),taiko(),.75 if k%2==0 else .5)
for k in [24,25,26,27,28,29,30,30.5,31,31.25,31.5,31.75]: add(B(k),boom(.5,100,40),.55); add(B(k)-.15,whoosh(.15),.2)
add(B(32)-.5,whoosh(.5),.5); add(B(32),boom(1.8,85,26),1.2)
add(B(39),boom(1.2,85,28),1.0)
add(B(42),boom(.6,70,30),.5)
add(B(43),boom(1.8,80,26),1.1); add(B(45),boom(1.4,95,32),1.0); add(B(45),taiko(),.9)
mus=np.zeros((n,2),np.float32)
if len(sys.argv)>1:
    m=rd(sys.argv[1]); off=float(sys.argv[2]); t0=B(16)
    seg=m[int(off*sr):int(off*sr)+n-int(t0*sr)].copy()
    seg[:int(.02*sr)]*=np.linspace(0,1,int(.02*sr))[:,None]
    mus[int(t0*sr):int(t0*sr)+len(seg)]+=seg
    pre=m[:int(t0*sr)].copy()                      # quiet bed before the drop
    k=np.ones(60)/60; pre=np.stack([np.convolve(pre[:,c],k,'same') for c in (0,1)],1)*.5
    pre[-int(.5*sr):]*=np.linspace(1,0,int(.5*sr))[:,None]; mus[:len(pre)]+=pre
    e0=int(B(42)*sr); mus[e0:e0+int(.6*sr)]*=.25
mix=mus*.75+fx[:,None]*.8
fe=int(1.0*sr); mix[-fe:]*=np.linspace(1,0,fe)[:,None]
mix=np.tanh(mix*1.05)
o=wave.open('mix2.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); o.close()
print('ok',np.abs(mix).max(),D)

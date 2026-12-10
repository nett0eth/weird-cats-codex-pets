import numpy as np, wave, sys, subprocess
sr=44100; D=33.0; n=int(sr*D); rng=np.random.default_rng(1)
def rd(f):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar','44100','-ac','2','_m.wav'],check=True)
    w=wave.open('_m.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
def lp(x,a):
    y=np.zeros_like(x); s=np.zeros(x.shape[1:],np.float32)
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
fx=np.zeros(n,np.float32)
def add(t,s,g=1.0):
    i=int(t*sr); L=min(len(s),n-i)
    if L>0: fx[i:i+L]+=g*s[:L]
def boom(dur=0.7,f0=95,f1=38):
    t=np.arange(int(dur*sr))/sr; f=f1+(f0-f1)*np.exp(-t*9); ph=2*np.pi*np.cumsum(f)/sr
    return np.tanh(1.6*(np.sin(ph)*np.exp(-t*4.5)+rng.normal(0,1,len(t))*np.exp(-t*60)*.5))
def kick(): return boom(.25,140,50)*.8
def whoosh(dur):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t)).astype(np.float32); out=np.zeros_like(x); y=0.
    for k in range(len(x)):
        a=.02+.5*(t[k]/dur)**2; y+=a*(x[k]-y); out[k]=y
    return out*(t/dur)**2*1.2
def clack():
    t=np.arange(int(.35*sr))/sr; return (np.sin(2*np.pi*190*t)*np.exp(-t*30)+rng.normal(0,1,len(t))*np.exp(-t*45)*.9+np.sin(2*np.pi*2300*t)*np.exp(-t*60)*.3)
def spark(dur=.9):
    t=np.arange(int(dur*sr))/sr; x=rng.normal(0,1,len(t))*(rng.random(len(t))>.985)*6; x=np.convolve(x,np.exp(-np.arange(60)/8),'same'); return x*np.exp(-t*3)*.4
def click():
    t=np.arange(int(.05*sr))/sr; return np.sin(2*np.pi*1500*t)*np.exp(-t*120)*.6+rng.normal(0,1,len(t))*np.exp(-t*200)*.5
def heart():
    a=boom(.22,70,42)*.9; o=np.zeros(int(.5*sr),np.float32); o[:len(a)]+=a; i=int(.2*sr); o[i:i+len(a)]+=a[:len(o)-i]*.7; return o
def hum(dur,f=55):
    t=np.arange(int(dur*sr))/sr; return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t))*np.minimum(1,t/1.5)*np.minimum(1,(dur-t)/.3)*.25
# act 1
add(0,hum(7.3),.9); add(.6,boom(1.0,70,30),.5); add(3.0,boom(.9,75,32),.55); add(3.2,boom(.5,60,34),.3); add(4.25,boom(.5,60,34),.3); add(5.5,boom(.9,75,32),.55)
add(7.4-.9,whoosh(.9),.45); add(7.4,clack(),1.0); add(7.42,spark(.5),.9); add(7.4,boom(.5,90,30),.8)
# drop
add(8.0,boom(1.5,85,28),1.0); add(8.0-.25,whoosh(.25),.3)
for k in range(60): add(8.05+1.6*(k/60)**.7+rng.random()*.03,click(),.35)   # lights clicking on
for t0 in [10.0,12.0,13.5,15.5,16.0,16.5,17.0,17.25,17.5,17.75,18.0]: add(t0,boom(.6,100,40),.6); add(t0-.18,whoosh(.18),.22)
for t0 in [10.05,10.15,10.25,10.35,10.45]: add(t0,click(),.4)
add(18.0,boom(1.3,85,28),.9)
add(21.3,click(),.9); add(22.0,boom(1.4,80,26),1.0); add(22.0-.5,whoosh(.5),.4)
for t0 in [23.2,24.2,25.2,26.2,27.2]: add(t0,heart(),.75)
add(28.0,boom(1.6,80,26),1.0); add(28.9,boom(1.2,95,34),.9); add(28.0-.6,whoosh(.6),.4)
mus=np.zeros((n,2),np.float32)
if len(sys.argv)>1:
    m=rd(sys.argv[1]); off=float(sys.argv[2]) if len(sys.argv)>2 else 0.0   # off = time in the song that lands on the drop (8.0)
    # act 1: muffled bed from the song start region
    i0=int(max(0,off-8.0)*sr); seg=m[i0:i0+int(8.0*sr)]
    if len(seg)<int(8.0*sr): seg=np.vstack([np.zeros((int(8.0*sr)-len(seg),2),np.float32),seg])
    seg=seg*1.6; seg[:int(.4*sr)]*=np.linspace(0,1,int(.4*sr))[:,None]
    mus[:len(seg)]+=seg
    a=int(off*sr); b=a+int(14.0*sr); main=m[a:b].copy(); main[-int(.02*sr):]*=np.linspace(1,0,int(.02*sr))[:,None]
    mus[int(8*sr):int(8*sr)+len(main)]+=main
    # break 22-28: muffled, quiet
    c=b; br=lp(m[c:c+int(6*sr)].copy(),.02)*.5
    br[:int(1.0*sr)]*=0
    mus[int(22*sr):int(22*sr)+len(br)]+=br
    e=m[a:a+int(5*sr)].copy(); e*=np.linspace(1,0,len(e))[:,None]**1.5
    mus[int(28*sr):int(28*sr)+len(e)]+=e
mix=mus*.8+fx[:,None]*.85
fe=int(1.2*sr); mix[-fe:]*=np.linspace(1,0,fe)[:,None]
mix=np.tanh(mix*1.05)
o=wave.open('mix.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); o.close()
print('ok',np.abs(mix).max())

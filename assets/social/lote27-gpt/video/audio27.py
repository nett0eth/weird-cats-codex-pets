import numpy as np, wave
SR=44100; BPM=150; BEAT=60/BPM; BAR=4*BEAT  # 1.6 s
T_INTRO=2*BAR; NSEG=10; SEG=2*BAR
T_OUT=T_INTRO+NSEG*SEG     # 35.2
T_LOGO=T_OUT+2*BAR         # 38.4
TOTAL=T_LOGO+4.6
N=int(TOTAL*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(27)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g
    L[i:i+len(s)]+=s*(1-pan)*0.5*2**0.5 if False else s*min(1,1-pan)
    R[i:i+len(s)]+=s*min(1,1+pan)
def env(n,a,d):
    t=np.arange(n)/SR; e=np.exp(-t/d); k=int(a*SR)
    if k>0: e[:k]*=np.linspace(0,1,k)
    return e
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.zeros_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def lpf(x,fc):
    from scipy.signal import butter,lfilter
    b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def hpf(x,fc):
    from scipy.signal import butter,lfilter
    b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
def bpf(x,f1,f2):
    from scipy.signal import butter,lfilter
    b,a=butter(2,[f1/(SR/2),f2/(SR/2)],'band'); return lfilter(b,a,x)
# ---- drums
def kick():
    n=int(0.45*SR); t=np.arange(n)/SR
    f=48+110*np.exp(-t/0.035); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-t/0.18); s+=0.3*np.tanh(4*np.sin(ph))*np.exp(-t/0.04)
    click=rng.standard_normal(n)*np.exp(-t/0.003)*0.3
    return np.tanh(1.4*(s+click))
def snare():
    n=int(0.35*SR); t=np.arange(n)/SR
    nz=bpf(rng.standard_normal(n),1200,7000)*np.exp(-t/0.09)
    tone=np.sin(2*np.pi*190*t)*np.exp(-t/0.05)
    clap=np.zeros(n)
    for o in (0,0.011,0.022):
        k=int(o*SR); m=n-k; tt=np.arange(m)/SR
        clap[k:]+=bpf(rng.standard_normal(m),900,3000)*np.exp(-tt/0.012)
    return 0.9*nz+0.5*tone+0.6*clap
def hat(open_=False):
    n=int((0.25 if open_ else 0.05)*SR); t=np.arange(n)/SR
    return hpf(rng.standard_normal(n),7000)*np.exp(-t/(0.08 if open_ else 0.014))
K=kick(); S=snare(); H=hat(); HO=hat(True)
def boom():
    n=int(1.8*SR); t=np.arange(n)/SR
    f=30+70*np.exp(-t/0.12); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-t/0.7)+lpf(rng.standard_normal(n),900)*np.exp(-t/0.25)*0.6
    return np.tanh(1.5*s)
def whoosh(d=0.45,rev=False):
    n=int(d*SR); t=np.linspace(0,1,n)
    e=np.sin(np.pi*t)**2 if not rev else t**3
    x=rng.standard_normal(n); out=np.zeros(n); 
    # sweeping bandpass via chunks
    ch=512
    for i in range(0,n,ch):
        fc=600+5000*(i/n if not rev else (i/n)**2)
        seg=bpf(x[max(0,i-2048):i+ch],fc*0.6,min(fc*1.6,20000))[-min(ch,n-i):]
        out[i:i+len(seg)]=seg
    return out*e
def riser(d):
    n=int(d*SR); t=np.arange(n)/SR
    f=200*2**(3*t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (0.4*np.sign(np.sin(ph))*0.3+whoosh(d,True)*0.8)*(t/d)**2
# ---- tonal
def note(m): return 440*2**((m-69)/12)
def bass808(m,d):
    n=int(d*SR); t=np.arange(n)/SR; f=note(m)
    ph=2*np.pi*f*t+ 2*np.pi*f*0.5*0.02*np.exp(-t/0.03)
    s=np.sin(ph)+0.25*np.sin(2*ph)
    e=np.minimum(1,t/0.004)*np.exp(-t/max(d*0.9,0.3)); e[-int(0.02*SR):]*=np.linspace(1,0,int(0.02*SR))
    return np.tanh(1.8*s*e)
def saw(f,n,det=0.0):
    t=np.arange(n)/SR; out=0
    for dd in (-det,0,det):
        out=out+2*((t*f*(1+dd))%1)-1
    return out/3
def pluck(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; s=0
    for m in ms: s=s+saw(note(m),n,0.004)
    s=lpf(s,1800)
    return s*np.exp(-t/0.22)*np.minimum(1,t/0.003)
def pad(ms,d,fc=1200):
    n=int(d*SR); t=np.arange(n)/SR; s=0
    for m in ms: s=s+saw(note(m),n,0.007)
    s=lpf(s,fc); e=np.minimum(1,t/0.4)*np.minimum(1,(d-t)/0.4)
    return s*e
# progression per bar: Am, F, C, G  (bass root, chord)
PROG=[(38,[57,62,65]),(46,[58,62,65]),(41,[57,60,65]),(48,[55,60,64])]
def bar_full(t0,bi,last=False):
    root,ch=PROG[bi%4]
    # kick pattern (16ths): 0, 7(?), 10
    for s in (0,6,10): add(K,t0+s*BEAT/4,0.95)
    add(S,t0+2*BEAT,0.55); 
    if bi%2==1: add(S,t0+3.75*BEAT,0.18)
    for s in range(8):
        sw=0.02 if s%2 else 0
        add(H,t0+s*BEAT/2+sw,0.22 if s%2==0 else 0.13,pan=0.25)
    if bi%2==1:
        for s in (13,14,15): add(H,t0+s*BEAT/4,0.12,pan=0.25)
    else: add(HO,t0+3.5*BEAT,0.12,pan=-0.2)
    add(bass808(root-12+12,BEAT*1.5),t0,0.42)
    add(bass808(root,BEAT*1.0),t0+1.5*BEAT,0.36)
    add(bass808(root+(7 if bi%2 else 12),BEAT*1.2),t0+2.5*BEAT,0.32)
    for s in (0,1.5,3): add(pluck(ch,BEAT*0.9),t0+s*BEAT,0.11,pan=-0.3 if s==1.5 else 0.2)
    add(pad(ch,BAR,900),t0,0.05)
def bar_intro(t0,bi):
    root,ch=PROG[bi%4]
    add(pad(ch,BAR,600),t0,0.09)
    for s in range(8): add(H,t0+s*BEAT/2,0.1,pan=0.25)
    for s in (0,1.5,3): add(pluck(ch,BEAT*0.9),t0+s*BEAT,0.06)
# build
for b in range(2): bar_intro(b*BAR,b)
add(riser(BAR),T_INTRO-BAR,0.35)
bi=0
for b in range(int(round((T_OUT+2*BAR-T_INTRO)/BAR))):
    bar_full(T_INTRO+b*BAR,b)
for k in range(NSEG):
    t=T_INTRO+k*SEG
    add(boom(),t,0.55 if k==0 else 0.32)
    add(whoosh(0.35),t-0.22,0.22)
add(boom(),T_OUT,0.45); add(whoosh(0.4),T_OUT-0.25,0.25)
# logo: final hit + long pad
add(riser(BAR*0.5),T_LOGO-BAR*0.5,0.3)
add(boom(),T_LOGO,0.75); add(K,T_LOGO,1.0); add(S,T_LOGO,0.5)
add(pad([57,62,65,69],4.6,1400),T_LOGO,0.12)
add(bass808(38,2.5),T_LOGO,0.4)
# simple reverb (multi-tap) on everything
def verb(x):
    y=x.copy()
    for d,g in ((0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2),(0.163,0.15),(0.241,0.1),(0.347,0.07)):
        k=int(d*SR); y[k:]+=lpf(x[:-k],3000)*g*0.5
    return y
L=verb(L); R=verb(R)
# end fade
fo=int(2.5*SR); L[-fo:]*=np.linspace(1,0,fo)**1.5; R[-fo:]*=np.linspace(1,0,fo)**1.5
mx=max(abs(L).max(),abs(R).max()); L=np.tanh(1.1*L/mx)*0.89; R=np.tanh(1.1*R/mx)*0.89
st=np.stack([L,R],1); st=(st*32767).astype('<i2')
with wave.open('/home/user/v27/music.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('total',TOTAL,'out',T_OUT,'logo',T_LOGO)

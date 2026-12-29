import numpy as np, scipy.signal as ss, soundfile as sf
SR=48000; BPM=120; B=60/BPM; T=46.0
N=int(SR*T); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def add(buf,x,start,g=1.0):
    i=int(start*SR); j=min(N,i+len(x)); 
    if i<N: buf[i:j]+=x[:j-i]*g
def st(x,start,g=1.0,pan=0.0):
    add(L,x,start,g*np.sqrt(0.5*(1-pan))); add(R,x,start,g*np.sqrt(0.5*(1+pan)))
def env(n,a=0.005,d=0.1,s=0.6,r=0.1,dur=None):
    tt=np.arange(n)/SR; dur=dur or n/SR
    e=np.where(tt<a,tt/a,np.where(tt<a+d,1-(1-s)*(tt-a)/d,s))
    rel=np.clip((tt-(dur-r))/r,0,1); return e*(1-rel)
def hz(m): return 440*2**((m-69)/12)
def pulse(f,d,duty=0.25,vib=0.0):
    tt=t_(d); ph=np.cumsum(f*(1+vib*np.sin(2*np.pi*5.5*tt)*np.clip(tt/0.15,0,1)))/SR
    return np.where((ph%1)<duty,1.0,-1.0)
def tri(f,d):
    ph=(t_(d)*f)%1; return 4*np.abs(ph-0.5)-1
def saw(f,d): ph=(t_(d)*f)%1; return 2*ph-1
def lp(x,fc,order=2): 
    b,a=ss.butter(order,min(fc/(SR/2),0.99)); return ss.lfilter(b,a,x)
def hp(x,fc): b,a=ss.butter(2,fc/(SR/2),'high'); return ss.lfilter(b,a,x)
# chords Am F C G  (bars of 2s each chord 1 bar)
prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[48,52,55,60]),(55,[55,59,62])]
DROP=4.0; BIG=20.0; BREAK=36.0; END=40.0
# --- pads
padL=np.zeros(N); padR=np.zeros(N)
for bar in range(int(T/2)):
    t0=bar*2.0; root,ch=prog[bar%4]
    if t0>=END: break
    for k,m in enumerate(ch):
        for det,side in ((-0.12,-0.6),(0.12,0.6)):
            x=saw(hz(m+12)*2**(det/12),2.05)*env(int(SR*2.05),a=0.25,d=0.5,s=0.8,r=0.3)
            fc=900 if t0<DROP else (1800 if t0<BREAK else 1200)
            x=lp(x,fc)*0.05
            if side<0: add(padL,x,t0)
            else: add(padR,x,t0)
# final chord (Am add9) ringing
for m in [57,64,69,71,72,76]:
    x=lp(saw(hz(m),6.0),1500)*env(int(SR*6),a=0.01,d=1.5,s=0.5,r=3.5)*0.06
    add(padL,x,END); add(padR,x*0.9,END+0.01)
# --- arp (all song, quieter under drop)
for i in range(int(END/(B/2))):
    t0=i*B/2; bar=int(t0//2); root,ch=prog[bar%4]
    notes=ch+[ch[0]+12]; m=notes[i%len(notes)]+24
    g=0.07 if t0<DROP or t0>=BREAK else 0.04
    x=pulse(hz(m),B/2*0.9,0.125)*env(int(SR*B/2*0.9),a=0.002,d=0.08,s=0.3,r=0.05)
    st(lp(x,5000),t0,g,pan=0.4*np.sin(i))
# --- drums
def kick():
    tt=t_(0.35); f=50+120*np.exp(-tt*30); ph=np.cumsum(f)/SR
    return np.sin(2*np.pi*ph)*np.exp(-tt*9)*1.0 + 0.3*np.exp(-tt*200)*rng.standard_normal(len(tt))*0.2
def snare():
    tt=t_(0.25); n=hp(rng.standard_normal(len(tt)),1500)*np.exp(-tt*18)
    return 0.5*n+0.4*np.sin(2*np.pi*190*tt)*np.exp(-tt*25)
def hat(o=False):
    tt=t_(0.2 if o else 0.05); return hp(rng.standard_normal(len(tt)),7000)*np.exp(-tt*(15 if o else 80))
def crash():
    tt=t_(2.5); return hp(rng.standard_normal(len(tt)),4000)*np.exp(-tt*1.6)
def impact():
    tt=t_(1.5); f=40+60*np.exp(-tt*6); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.5)
    return s+0.3*lp(rng.standard_normal(len(tt)),400)*np.exp(-tt*4)
duck=np.ones(N)
K=kick(); S=snare()
beat_times=[]
t0=DROP
while t0<BREAK-1e-6:
    beat=round((t0-DROP)/B)
    st(K,t0,0.9); beat_times.append(t0)
    if beat%2==1: st(S,t0,0.55)
    st(hat(),t0+B/2,0.22,0.3); st(hat(),t0,0.12,-0.3)
    if t0>=BIG and beat%4==3: st(hat(True),t0+B/2,0.15,0.2)
    t0+=B
# snare roll before BIG and BREAK
for k in range(8): st(S,BIG-1.0+k*0.125,0.15+0.05*k)
for k in range(8): st(S,DROP-1.0+k*0.125,0.1+0.05*k)
# kicks back for finale hit
for tt_ in beat_times:
    i=int(tt_*SR); n=int(0.25*SR); duck[i:i+n]=np.minimum(duck[i:i+n],0.35+0.65*np.linspace(0,1,n)**0.6)
# chapter impacts every 4s from DROP to BREAK + crashes
for c in np.arange(DROP,BREAK,4.0):
    st(crash(),c,0.18 if c<BIG else 0.25); st(impact(),c,0.35)
st(impact(),END,0.7); st(crash(),END,0.35); st(K,END,1.0)
# riser into drop and into end
for (a,b_) in ((0.5,DROP),(BREAK+0.5,END)):
    d=b_-a; tt=t_(d); x=hp(rng.standard_normal(len(tt)),300)
    x=ss.lfilter(*ss.butter(2,[0.02,0.3],'band'),x)*(tt/d)**2*0.25
    st(x,a,1.0)
# --- bass
for i in range(int((BREAK-DROP)/(B/2))):
    t0=DROP+i*B/2; bar=int(t0//2); root,_=prog[bar%4]
    m=root-12+(12 if i%2 else 0)
    x=(0.7*tri(hz(m),B/2*0.95)+0.3*lp(pulse(hz(m),B/2*0.95,0.5),700))*env(int(SR*B/2*0.95),a=0.003,d=0.1,s=0.7,r=0.03)
    st(x,t0,0.28)
# --- lead melody (8-bar phrase) from DROP to BREAK
mel=[ (0,76,1),(1,74,0.5),(1.5,72,0.5),(2,71,1),(3,72,1), (4,69,1.5),(5.5,72,0.5),(6,74,1),(7,76,1),
      (8,77,1),(9,76,0.5),(9.5,74,0.5),(10,72,2), (12,74,1),(13,72,0.5),(13.5,71,0.5),(14,67,1),(15,71,1)]
for rep,t_start in enumerate(np.arange(DROP,BREAK-0.01,16*B)):
    up=12 if t_start>=BIG else 0
    for (bt,m,dl) in mel:
        tt0=t_start+bt*B; d=dl*B*0.92
        x=pulse(hz(m+up),d,0.25,vib=0.004)*env(int(SR*d),a=0.004,d=0.15,s=0.6,r=0.06)
        x=lp(x,4500)
        st(x,tt0,0.09,-0.15); st(x,tt0+0.375,0.03,0.5)  # echo
# breakdown melody softer
for (bt,m,dl) in mel[:9]:
    tt0=BREAK+bt*B*0.5; d=dl*B*0.5*0.92
    if tt0>=END: break
    x=tri(hz(m+12),d)*env(int(SR*d),a=0.004,d=0.1,s=0.5,r=0.05); st(x,tt0,0.08)
padL*=duck; padR*=duck
L+=padL; R+=padR
# simple reverb
def rev(x):
    n=int(SR*1.8); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*3.5); ir=lp(ir,5000)
    return ss.fftconvolve(x,ir)[:len(x)]*0.012
L2=L+rev(L); R2=R+rev(R)
mx=np.c_[L2,R2]
mx=mx/np.max(np.abs(mx))*0.89
mx=np.tanh(mx*1.3)/np.tanh(1.3)*0.95
fade=np.ones(N); fs=int(SR*2.5); fade[-fs:]=np.linspace(1,0,fs)**1.5; mx*=fade[:,None]
fi=int(SR*0.3); mx[:fi]*=np.linspace(0,1,fi)[:,None]
sf.write('/home/user/work/music.wav',mx,SR)
print('ok')

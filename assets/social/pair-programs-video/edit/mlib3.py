import numpy as np, json
from scipy import signal
from scipy.io import wavfile
SR=44100; BPM=120; B=60/BPM; DUR=40.0; n=int(SR*DUR)
rng=np.random.default_rng(7)
def buf(): return np.zeros(n)
def add(dst,x,t,g=1.0):
    i=int(t*SR)
    if i>=n or i<0: return
    x=x[:n-i]; dst[i:i+len(x)]+=x*g
def env(L,a=.002,d=.2): t=np.arange(int(L*SR))/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick():
    t=np.arange(int(.32*SR))/SR; f=45+110*np.exp(-t/.028); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh((np.sin(ph)*np.exp(-t/.13)+.4*rng.standard_normal(len(t))*np.exp(-t/.004))*1.8)
def bp(x,lo,hi): b,a=signal.butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return signal.lfilter(b,a,x)
def hp(x,f): b,a=signal.butter(2,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def lp(x,f): b,a=signal.butter(2,min(.99,f/(SR/2)),'low'); return signal.lfilter(b,a,x)
def snare():
    L=.22; t=np.arange(int(L*SR))/SR; return bp(rng.standard_normal(len(t)),1200,7000)*np.exp(-t/.07)*.9+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.5
def clap():
    L=.25; t=np.arange(int(L*SR))/SR; e=sum(np.exp(-np.maximum(0,t-d)/.012)*(t>=d) for d in (0,.011,.023))*.5+np.exp(-t/.09)*.4
    return bp(rng.standard_normal(len(t)),900,5000)*e
def hat(d=.03):
    t=np.arange(int(.2*SR))/SR; return hp(rng.standard_normal(len(t)),7500)*np.exp(-t/d)
def crash():
    t=np.arange(int(2.2*SR))/SR; return hp(rng.standard_normal(len(t)),4500)*np.exp(-t/.6)
def sq(f,L,duty=.5):
    t=np.arange(int(L*SR))/SR; ph=(f*t)%1; return np.where(ph<duty,1.0,-1.0)
def saw(f,L):
    t=np.arange(int(L*SR))/SR; return 2*((f*t)%1)-1
def tri(f,L):
    t=np.arange(int(L*SR))/SR; return 2*np.abs(2*((f*t)%1)-1)-1
def hz(m): return 440*2**((m-69)/12)
def boom():
    t=np.arange(int(1.2*SR))/SR; f=38+70*np.exp(-t/.05); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.35)*2)+lp(rng.standard_normal(len(t)),900)*np.exp(-t/.12)*.6
def whoosh(L=.35,up=True):
    m=int(L*SR); x=rng.standard_normal(m); t=np.arange(m)/m; e=(t**2 if up else (1-t)**1.5)
    out=np.zeros(m); k=8; seg=m//k
    for j in range(k):
        fc=(600+5000*(j/k if up else 1-j/k)); out[j*seg:(j+1)*seg]=bp(x,fc*.6,fc*1.6)[j*seg:(j+1)*seg]
    return out*e
def riser(L):
    m=int(L*SR); t=np.arange(m)/m; x=rng.standard_normal(m); out=np.zeros(m); k=24; seg=m//k
    for j in range(k): fc=400+7000*(j/k)**2; out[j*seg:(j+1)*seg]=bp(x,fc*.7,fc*1.5)[j*seg:(j+1)*seg]
    tone=np.sin(2*np.pi*np.cumsum(200+900*t**2)/SR)*.25
    return (out+tone)*t**1.6
def tick(f=2400,d=.012):
    t=np.arange(int(.05*SR))/SR; return (np.sin(2*np.pi*f*t)*.6+hp(rng.standard_normal(len(t)),3000)*.5)*np.exp(-t/d)
def pop(f=520):
    t=np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(1+1.2*np.exp(-t/.02)))/SR)*np.exp(-t/.035)
def ding(m1=84,m2=88):
    out=np.zeros(int(.7*SR))
    for k,m in enumerate((m1,m2)):
        t=np.arange(int(.5*SR))/SR; x=(np.sin(2*np.pi*hz(m)*t)+.3*np.sin(2*np.pi*hz(m)*2*t))*np.exp(-t/.14); i=int(k*.09*SR); out[i:i+len(x)]+=x
    return out
drums=buf(); mus=buf(); kicks=[]
CH=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]   # Am F C G
ROOT=[45,41,36,43]
def chord(t): return int(t//2)%4
K,SN,CL,HH,CR=kick(),snare(),clap(),hat(),crash()
def groove(t0,t1,full=True,lead=None):
    t=t0; b=0
    while t<t1-1e-6:
        add(drums,K,t,1.0); kicks.append(t)
        if b%2==1: add(drums,SN,t,.55); add(drums,CL,t,.5)
        for h in range(4):
            add(drums,HH,t+h*B/4,.16 if h%2==0 else .09)
        add(drums,hat(.09),t+B/2,.16)
        b+=1; t+=B
    # bass 8ths + arp 16ths
    t=t0
    while t<t1-1e-6:
        c=chord(t); r=ROOT[c]
        k8=int(round((t-t0)/(B/2)))
        note=r+(12 if k8%4==3 else 0)
        x=lp(saw(hz(note),B/2*.9)*.6+sq(hz(note),B/2*.9)*.4,700)*env(B/2*.9,.003,.16)
        add(mus,x,t,.55 if k8%2==1 else .4)   # offbeat bass louder
        t+=B/2
    t=t0; k=0
    while t<t1-1e-6:
        c=CH[chord(t)]; seq=[c[0],c[1],c[2],c[1]+12,c[2],c[0]+12,c[1],c[2]+12]
        m=seq[k%8]+12
        add(mus,sq(hz(m),B/4*.8,.25)*env(B/4*.8,.002,.07),t,.11 if full else .07)
        k+=1; t+=B/4
    if lead:
        for (bt,m,L) in lead:
            for rep in np.arange(t0,t1,8.0):
                tt=rep+bt*B
                if tt<t1:
                    vib=1+.004*np.sin(2*np.pi*6*np.arange(int(L*B*SR))/SR)
                    ph=np.cumsum(hz(m)*vib)/SR; x=(np.where(ph%1<.5,1.0,-1.0)*.6+tri(hz(m),L*B)*.4)*env(L*B,.005,L*B*.7)
                    add(mus,x,tt,.13)
LEAD=[(0,76,1),(1,79,.5),(1.5,81,1.5),(3,79,.5),(3.5,76,.5),(4,77,1),(5,81,.5),(5.5,84,1.5),(7,81,1),
      (8,79,1),(9,76,.5),(9.5,72,1.5),(11,76,.5),(11.5,79,.5),(12,83,1),(13,79,.5),(13.5,74,1.5),(15,71,1)]

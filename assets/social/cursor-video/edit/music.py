from mlib import *
import numpy as np
from scipy.io import wavfile
def tb(b): return b*B
# --- intro: muffled groove, beats 0-12
intro=buf()
t=0.0
for b in range(12):
    add(intro,K,tb(b),.9 if b%2==0 else .0)
    if b>=8: add(intro,SN,tb(b+.5),.25+.05*(b-8))
    for h in range(2): add(intro,HH,tb(b+h*.5),.12)
pad=buf()
for b in range(0,12,4):
    c=CH[(b//4)%4]
    for m in c:
        x=saw(hz(m-12),tb(4))*env(tb(4),.4,tb(4)*1.5)
        add(pad,x,tb(b),.12)
intro=lp(intro+pad,700)
for b in (4,4.5,5,5.75,6.25,6.5,7,7.5,7.75):  # lights switching on
    add(intro,tick(1800+int(b*200)),tb(b),.5)
add(intro,riser(tb(4)),tb(8),.5)
for k in range(8): add(intro,SN,tb(11+k/8),.25+k*.06)
# --- main groove
groove(tb(12),tb(48),True,LEAD if False else None)
groove(tb(52),tb(68),True,LEAD)
# lead from beat 24 to 48
for (bt,m,L) in LEAD:
    for rep in (24,32,40):
        tt=tb(rep+bt)
        if tt<tb(48):
            ph=np.cumsum(np.full(int(L*B*SR),hz(m)))/SR; x=(np.where(ph%1<.5,1.0,-1.0)*.6+tri(hz(m),L*B)*.4)*env(L*B,.005,L*B*.7)
            add(mus,x,tt,.12)
# wall section: double hats
for k in range(64): add(drums,HH,tb(40+k/8),.12)
add(drums,riser(tb(2)),tb(46),.45)
# --- dropout 48-52: heartbeat + drone
for b in (48,48.4,49,49.4): add(drums,K,tb(b),.7)
dr=buf()
L=tb(2.6); tt=np.arange(int(L*SR))/SR
add(dr,(np.sin(2*np.pi*55*tt)+.5*np.sin(2*np.pi*82.4*tt))*np.minimum(1,tt/.3)*np.exp(-tt/1.6),tb(50),.5)
fx=buf()
# hits
add(fx,boom(),tb(12),1.0); add(fx,crash(),tb(12),.5)
for q in range(8): add(fx,whoosh(.22,True),tb(16+q)-.2,.35); add(fx,CL,tb(16+q),.35)
for b in (24,26,28): add(fx,whoosh(.3,True),tb(b)-.28,.4); add(fx,crash(),tb(b),.22)
for q in range(8): add(fx,pop(700+q*60),tb(32+q+.4),.35)
for b in (40,42,44): add(fx,boom(),tb(b),.55); add(fx,crash(),tb(b),.25)
add(fx,ding(76,79),tb(48.2),.3)
add(fx,boom(),tb(50),1.0)
add(fx,boom(),tb(52),.9); add(fx,crash(),tb(52),.5)
add(fx,crash(),tb(60),.5); add(fx,boom(),tb(60),.8); add(fx,ding(84,88),tb(60.5),.3)
add(fx,crash(),tb(68),.6); add(fx,boom(),tb(68),.6)
# end: last chord ring
for m in CH[0]:
    x=sq(hz(m),2.0,.25)*env(2.0,.005,.6); add(mus,x,tb(68),.10)
mix=intro+drums*.85+mus+fx+dr
# sidechain-ish duck after kicks in main
duck=np.ones(n)
for kt in kicks:
    i=int(kt*SR); L=int(.18*SR); duck[i:i+L]=np.minimum(duck[i:i+L],.55+.45*np.linspace(0,1,L))
mix=intro+drums*.85+(mus*duck)+fx+dr
# fade end
fe=int((DUR-.8)*SR); mix[fe:]*=np.linspace(1,0,n-fe)
mix=np.tanh(mix*.9)/np.tanh(.9)
mix/=np.max(np.abs(mix))*1.06
wavfile.write('music.wav',SR,(mix*32767).astype(np.int16))
print('ok',DUR)

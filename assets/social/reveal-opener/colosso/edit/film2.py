import os, sys, math
import numpy as np, cv2
from PIL import Image
from base import *
import cat, film, col
from film import cam, ease, eout, spr, bbox
from col import plate, rain, flash, army, HERO
film.S=S
def vid(name,st):
    p=S+'h3c/pick/'+name+'.mp4'
    if not os.path.exists(p): return None
    if name not in film._v:
        cap=cv2.VideoCapture(p); fr=[]
        while True:
            ok,f=cap.read()
            if not ok: break
            fr.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4))
        film._v[name]=(fr,cap.get(cv2.CAP_PROP_FPS) or 24)
    fr,fps=film._v[name]; i=int(np.clip(st*fps,0,len(fr)-1)); return fr[i].astype(np.float32)
import json
CFG=json.load(open(S+'film/cfg2.json')) if os.path.exists(S+'film/cfg2.json') else {}
b=CFG.get('beat',0.6)
T_WIDE=0.0; T_TURN=4*b; T_FACE=10*b; T_BOOM=14*b; T_HERO=18*b; T_RAP=24*b; T_ARMY=32*b; T_BLK=42*b; T_END=43*b; T_OUT=T_END+4.0
VO=CFG.get('vo',{})          # per-clip (offset, speed)
def clip(name,t,fallback,dflt=(0,1.0)):
    o,sp=VO.get(name,dflt); v=vid(name,o+t*sp)
    return v if v is not None else plate(fallback)
PED=(962,884)                 # feet point on the pedestal (c3 16:9)
def giant(img,n,look,light=1.0,k=None,alpha=1.0):
    x0,y0,x1,y1,w=bbox(n)
    if k is None: k=3 if w>300 else 6
    f=cat.frame_for(look[0],look[1],dead=.5); s=spr(n,f,k)
    if light!=1.0: s=s.copy(); s[...,:3]=np.clip(s[...,:3]*light,0,255)
    cx=PED[0]-((x0+x1)/2-w/2)*k; top=PED[1]-y1*k
    sh=np.zeros((120,900,4),np.float32); cv2.ellipse(sh,(450,60),(360,40),0,0,360,(0,0,0,170),-1); sh=cv2.GaussianBlur(sh,(0,0),12); paste_rgba(img,sh,PED[0],PED[1]-6)
    paste_rgba(img,s,cx,top+s.shape[0]/2,1.0,alpha)
def sh_wide(t):
    D=T_TURN-T_WIDE; img=clip('wide',t,'c1',(0.2,1.6))
    if vid('wide',0) is None: img=cam(img,960,560-80*t/D,1.0+.12*t/D)
    img=img*(.3+.7*ease(t/.6))
    slam(img,t,.4,D-.05,'THEY SLEPT IN STONE',.92,112)
    return img
def sh_face(t):
    D=T_BOOM-T_FACE; img=clip('face',t,'c2',(0.2,1.3))
    if vid('face',0) is None: img=cam(img,960,540,1.0+.1*t/D)
    return img
def sh_turn(t):
    D=T_FACE-T_TURN; img=clip('turn',t,'c2',(1.0,1.1))
    if vid('turn',0) is None: img=cam(img,960,540,1.1+.1*t/D)
    slam(img,t,.3,2.4,'UNTIL TONIGHT',.92,112); slam(img,t,2.7,D,'IT SEES YOU',.92,128,YEL)
    return img
def sh_boom(t):
    D=T_HERO-T_BOOM; img=clip('boom',t,'c1',(1.2,1.3))
    img=cam(img,960,540,1.03,shake=4+14*max(0,1-abs(t-1.3)/.5),t=t)
    return img
def sh_hero(t):
    D=T_RAP-T_HERO; u=t/D
    img=plate('c3')
    seq=[(0,(0,0)),(2*b,(-1,0)),(3*b,(1,0)),(4*b,(1,-1)),(5*b,(0,0))]
    lk=[s_ for s_ in seq if t>=s_[0]][-1][1]
    fl=flash(t,[0,2*b,4*b],.25)
    giant(img,HERO,lk,light=1.0+.08*fl)
    rain(img,t,.45)
    img=img*(1+.25*fl)
    img=cam(img,960,560-60*u,1.0+.22*ease(u),shake=3+10*max(0,1-t/.4),t=t)
    if t<.15: img=img+255*(1-t/.15)
    slam(img,t,b,D-.05,'WEIRD CATS ARE AWAKE',.93,104)
    return img
RAPC=[593,743,833,235,795,328,863,105,64,282,767,338]
RAPT=[0,1,2,3,4,5,6,6.5,7,7.25,7.5,7.75]      # in beats
def sh_rap(t):
    bt=t/b; i=max(j for j,x in enumerate(RAPT) if bt>=x-1e-6); lt=t-RAPT[i]*b; n=RAPC[i]
    dur=((RAPT[i+1] if i+1<len(RAPT) else 8)-RAPT[i])*b
    dirs=[(-1,0),(1,0),(-1,-1),(1,-1),(0,-1),(-1,0),(1,0),(0,0),(0,0),(0,0),(0,0),(0,0)]
    lk=dirs[i] if lt<dur*.55 else (0,0)
    img=plate('c3'); giant(img,n,lk,light=1.0+.1*max(0,1-lt/.2)); rain(img,t,.45,seed=i)
    img=cam(img,960,560,1.06+.03*lt,shake=3,t=t,rot=(-1)**i*.8)
    if lt<.07: img=img+235*(1-lt/.07)
    slam(img,t,0,4*b,'EVERY ONE',.93,112); slam(img,t,4*b,8*b,'HAS A FACE',.93,112)
    return img
def sh_army(t):
    D=T_BLK-T_ARMY; u=t/D
    img=clip('plaza',t,'c4')
    rev=min(1.0,.08+(t/(3*b))*.9)                       # ranks pop in over 3 beats
    lp=(960+1500*math.sin(t*1.7),200+250*math.sin(t*2.3))
    front=t>D-3*b
    army(img,t,look_pt=lp,front=front,reveal=rev if t<3.2*b else None)
    img=cam(img,960,600-40*u,1.14-.14*eout(u),shake=3*max(0,1-t/.4),t=t)
    if t<.12: img=img+255*(1-t/.12)
    slam(img,t,4*b,D-3*b,'ALL OF THEM',.1,130)
    if front: slam(img,t,D-3*b,D,'LOOKING AT YOU',.1,130,YEL)
    return img
def sh_blk(t): return np.zeros((H,W,3),np.float32)
_lg=None
def sh_end(t):
    global _lg
    img=np.zeros((H,W,3),np.float32)+np.array([15,13,12],np.float32)
    if _lg is None:
        L=np.array(Image.open(S+'kf/logo.png').convert('RGBA')).astype(np.float32); L=np.dstack([L[...,2::-1],L[...,3]])
        w=1100; _lg=cv2.resize(L,(w,int(L.shape[0]*w/L.shape[1])),interpolation=cv2.INTER_AREA)
    paste_rgba(img,_lg,W/2,H*.38,1.0+.05*max(0,1-t/.2),min(1,t/.15))
    slam(img,t,2*b,99,'THE REVEAL IS LIVE',.64,150,YEL,shake=14)
    D=T_OUT-T_END
    if t>D-.9: img=img*max(0,(D-t)/.9)
    return img
SH=[(T_WIDE,sh_wide),(T_TURN,sh_turn),(T_FACE,sh_face),(T_BOOM,sh_boom),(T_HERO,sh_hero),(T_RAP,sh_rap),(T_ARMY,sh_army),(T_BLK,sh_blk),(T_END,sh_end)]
def render(t):
    i=max(j for j,(s,_) in enumerate(SH) if t>=s-1e-6); s,f=SH[i]
    img=f(t-s)
    if f is not sh_end: img=film.finish(img,t)
    return np.clip(img,0,255)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for a in sys.argv[2:]: cv2.imwrite(f'c2_{a}.jpg',render(float(a)).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
    elif sys.argv[1]=='len': print(int(round(T_OUT*FPS)))
    else:
        out,a,bb=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
        import subprocess
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(a,bb): p.stdin.write(render(i/FPS).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()

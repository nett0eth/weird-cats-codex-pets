import os, sys, math, json
import numpy as np, cv2
from PIL import Image
from base import *
import cat
KF=S+'kf169/'; GEO=json.load(open(S+'film/geo.json'))
_p={}
def plate(k):
    if k not in _p:
        if k=='k7f':
            im=cv2.resize(cv2.imread(S+'kf/k7.png'),(1920,1280),interpolation=cv2.INTER_LANCZOS4)[60:60+951]; im=np.vstack([im,im,im])
        else: im=cv2.imread(KF+k+'.png')
        _p[k]=im.astype(np.float32)
    return _p[k]
_v={}
def vid(name,st):
    p=S+'h3/pick/'+name+'.mp4'
    if not os.path.exists(p): return None
    if name not in _v:
        cap=cv2.VideoCapture(p); fr=[]
        while True:
            ok,f=cap.read()
            if not ok: break
            fr.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4))
        _v[name]=(fr,cap.get(cv2.CAP_PROP_FPS) or 24)
    fr,fps=_v[name]; i=int(np.clip(st*fps,0,len(fr)-1)); return fr[i].astype(np.float32)
def ease(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def eout(u): u=np.clip(u,0,1); return 1-(1-u)**3
def cam(img,cx,cy,z,shake=0,t=0,rot=0):
    h,w=img.shape[:2]
    if shake:
        cx+=shake*(math.sin(t*7.1)+.6*math.sin(t*13.3+1)); cy+=shake*(math.cos(t*6.3)+.6*math.sin(t*11.7+2))
    M=cv2.getRotationMatrix2D((cx,cy),rot,z); M[0,2]+=W/2-cx; M[1,2]+=H/2-cy
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def bluemask(img):
    hsv=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
    hh,ss,vv=hsv[...,0],hsv[...,1],hsv[...,2]
    m=np.clip(1-np.abs(hh-103)/14,0,1)*np.clip((ss-45)/50,0,1)*np.clip((vv-60)/60,0,1)
    return m,vv/250
def recolor(img,box,bg,pad=(30,30,30,330),gain=1.0):
    """replace the pale-blue door light (and its floor reflection) inside box by the token colour"""
    x,y,w,h=box; x0=max(0,x-pad[0]); y0=max(0,y-pad[1]); x1=min(img.shape[1],x+w+pad[2]); y1=min(img.shape[0],y+h+pad[3])
    r=img[y0:y1,x0:x1]; m,v=bluemask(r)
    col=np.array(bg[::-1],np.float32)
    lum=max(40.,col.mean()); col2=col*min(1.0,170/lum) if False else col
    new=col2[None,None,:]*np.clip(v,0,1.05)[...,None]*gain
    # dark token colours still need to read as a lit room: lift a little
    new=new+ (1-col2.mean()/255)*18*v[...,None]
    img[y0:y1,x0:x1]=r*(1-m[...,None])+new*m[...,None]
_bb={}
def bbox(n):
    if n not in _bb:
        c=cat.load(n); a=np.zeros((c['w'],c['w']),bool)
        for f in c['fr']: a|=f[...,3]>40
        ys,xs=np.where(a); _bb[n]=(xs.min(),ys.min(),xs.max()+1,ys.max()+1,c['w'])
    return _bb[n]
_sp={}
def spr(n,f,k):
    key=(n,f,round(k,3))
    if key not in _sp:
        c=cat.load(n); im=c['fr'][f]; w=c['w']; size=int(round(w*k))
        if abs(k-round(k))<1e-3: o=np.repeat(np.repeat(im,int(round(k)),0),int(round(k)),1)
        else:
            kk=max(1,math.ceil(k)); big=np.repeat(np.repeat(im,kk,0),kk,1)
            o=cv2.resize(big,(size,size),interpolation=cv2.INTER_AREA if size<big.shape[0] else cv2.INTER_NEAREST)
        o=o.astype(np.float32); _sp[key]=np.dstack([o[...,2::-1],o[...,3]])
        if len(_sp)>400: _sp.clear(); 
    return _sp[key]
def put_cat(img,n,fx,fy,hpx,look=(0,0),refl=.22,shadow=.5,light=1.0,alpha=1.0):
    """cat with feet centre at (fx,fy), body height hpx px; look = target point minus head (px)"""
    x0,y0,x1,y1,w=bbox(n); k=hpx/(y1-y0)
    if w<=220: k=max(1,round(k*2)/2) if k<3 else round(k)   # keep pixels crisp for v7 strips
    f=cat.frame_for(look[0],look[1],dead=hpx*.12)
    s=spr(n,f,k)
    if light!=1.0: s=s.copy(); s[...,:3]*=light
    cx=fx-((x0+x1)/2-w/2)*k; top=fy-y1*k
    # shadow
    sw=(x1-x0)*k*.55
    if shadow>0:
        sh=np.zeros((int(sw*.36)+2,int(sw*2)+2,4),np.float32); cv2.ellipse(sh,(sh.shape[1]//2,sh.shape[0]//2),(int(sw*.9),int(sw*.14)),0,0,360,(0,0,0,255*shadow),-1)
        sh=cv2.GaussianBlur(sh,(0,0),max(1,sw*.05)); paste_rgba(img,sh,fx,fy+sw*.02)
    if refl>0:
        r=s[::-1].copy(); hh=r.shape[0]; fade=np.clip(1-np.arange(hh)/(hh*.55),0,1)[:,None]
        r[...,3]*=fade*refl; skip=(w-y1)*k
        paste_rgba(img,r,cx,fy+hh/2-skip*1.0)
    paste_rgba(img,s,cx,top+s.shape[0]/2,1.0,alpha)
    return (fx,fy-hpx*.62)   # head centre
def vign(img,amt=.35):
    yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2
    return img*(1-amt*np.clip(d-.35,0,1))[...,None]
_VG=None
def finish(img,t):
    global _VG
    if _VG is None:
        yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2; _VG=(1-.3*np.clip(d-.4,0,1))[...,None].astype(np.float32)
    return img*_VG

# ---------------- cast
DOORS=[593,743,594,833,235,795,328,863,105,64,282,767,338,257,959,853]
FAC=[593,673,426,743,879,364,946,988,105,920,853,64,247,314,505,878,888,497,335,320,257,306,570,795,282,328,367,978,280,307,767,961,235,386,337,190,929,745,397,332,833,450,537,594,338,465,71,863]
HERO=6

# ---------------- shots (start times)
T_DIST=0.0; T_CORR=3.0; T_SW=5.5; T_DROP=8.0; T_CL=10.0; T_D1=12.0; T_D3=13.5; T_RAP=15.5; T_FAC=18.0; T_BLK=22.0; T_SPOT=23.0; T_END=28.0; T_OUT=33.0
RAP=[(15.5,.5),(16.0,.5),(16.5,.5),(17.0,.25),(17.25,.25),(17.5,.25),(17.75,.25)]

def sh_dist(t):
    u=t/3.0; v=vid('dist',t*1.3+.3)
    if v is None: v=cam(plate('k1'),960-40*u,560-60*u,1.06+.06*u)
    img=v*(.55+.45*ease(t/.8))
    slam(img,t,.6,2.85,'YOU CROSSED IN THE DARK',.5,118)
    return img
def sh_corr(t):
    u=t/2.5; v=vid('corr',t*1.6)
    if v is None: v=cam(plate('k2'),960,455,1.0+.16*u*u+.06*u)
    img=v
    slam(img,t,.2,1.25,'YOU NEVER SAW',.46,118); slam(img,t,1.25,2.4,'WHO WAS INSIDE',.46,118)
    return img
def sh_sw(t):
    u=t/2.5; v=vid('switch',t+2.43)
    if v is not None: v=cam(v,960,540,1.0+.06*u,shake=14*max(0,1-abs(t-1.95)/.3),t=t)
    if v is None:
        v=cam(plate('k3'),960,430+60*u,1.0+.22*ease(u),shake=2+6*max(0,u-.6),t=t)
        fl=1.0-.5*(math.sin(t*37)>.72)*(t>1.2)       # bulb flicker
        v=v*fl
    img=v
    slam(img,t,.5,1.8,'UNTIL NOW',.86,130,YEL)
    if t>2.25: img=img*0
    return img
_wave=None
def sh_wave(t):
    """district lights come on in a wave from the central tower"""
    global _wave
    v=vid('wave',.6+t*2.0)
    if v is not None: v=cam(v,960,540,1.04,shake=6*max(0,1-t/.5),t=t)
    if v is None:
        if _wave is None:
            yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-960,(yy-620)*1.2)/1100
            rng=np.random.default_rng(3); n=cv2.resize(rng.random((27,48)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)
            _wave=(d+.22*n).astype(np.float32)
        p=eout(t/1.7)*1.5
        m=np.clip((p-_wave)/.06,0,1)[...,None]
        a,b=plate('k1'),plate('k9')
        edge=np.clip(1-np.abs(p-_wave)/.07,0,1)[...,None]
        v=a*(1-m)+b*m+edge*np.array([60,150,255],np.float32)*.55
        u=t/2.4; v=cam(v,960+30*u,560-70*u,1.12-.1*eout(u),shake=5*max(0,1-t/.5),t=t)
    img=v
    if t<.12: img=img+255*(1-t/.12)
    return img
def corridor(t):
    img=plate('k4').copy()
    boxes=GEO['k4'][:10]
    order=[0,1,2,3,4,9,5,8]; nocat={0,1}
    for j,bi in enumerate(order):
        b=boxes[bi]; n=DOORS[j]; c=cat.load(n); recolor(img,b,c['bg'],pad=(20,20,20,260))
    # cats sit on the floor just inside the corridor in front of their door
    # floor line of each doorway: bottom of the box; cats placed toward the corridor centre
    for j,bi in enumerate(order[::-1]):
        jj=len(order)-1-j; b=boxes[bi]; n=DOORS[jj]
        if bi in nocat: continue
        x,y,w,h=b; left=x<960
        hpx=h*.40
        fx=(x+w+hpx*.42) if left else (x-hpx*.42); fy=y+h+ (hpx*.10)
        fy=min(fy,1075)
        look=(960-fx,(540-(fy-hpx*.6)))
        # looking at the camera that passes: nearer cats look straight
        put_cat(img,n,fx,fy,hpx,look=(look[0]*(1 if t<1.2 else 0),look[1]*0+(-1 if t<1.2 else 0)*0),refl=.25)
    return img
def sh_cl(t):
    u=t/2.0
    img=corridor(t)
    # lights arrive from the far end
    yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-960,yy-515)/1100
    p=eout(t/.55)*1.2; m=np.clip((p-d)/.08,0,1)[...,None]
    img=img*(.06+.94*m)
    img=cam(img,960,515+40*u,1.0+.38*u*u+.1*u,shake=3,t=t)
    slam(img,t,.7,1.95,'NO MORE HIDING',.17,140)
    return img
def door(n,t,z0=1.0,z1=1.1,pan=0,lookfn=None):
    img=plate('k5').copy(); b=GEO['k5'][0]; c=cat.load(n)
    recolor(img,b,c['bg'],pad=(40,30,40,120))
    x,y,w,h=b; fx=x+w/2; fy=y+h+8; hpx=h*.80
    hd=(fx,fy-hpx*.62)
    lk=lookfn(t) if lookfn else (0,0)
    put_cat(img,n,fx,fy,hpx,look=lk,refl=.3)
    return img
def sh_d1(t):
    u=t/1.5
    def lk(t): return (-300,-40) if t<.45 else ((300,-120) if t<.95 else (0,0))
    img=door(DOORS[0],t,lookfn=lk)
    img=cam(img,960-70+140*ease(u),560,1.12+.1*u,shake=2,t=t)
    if t<.1: img=img+200*(1-t/.1)
    return img
def sh_d3(t):
    u=t/2.0
    img=plate('k6').copy(); bs=GEO['k6'][:3]; ns=[DOORS[1],DOORS[2],DOORS[3]]
    camx=560+800*ease(u)
    for b,n in zip(bs,ns):
        c=cat.load(n); recolor(img,b,c['bg'],pad=(30,20,30,200))
        x,y,w,h=b; fx=x+w/2; fy=y+h+6; hpx=h*.86
        put_cat(img,n,fx,fy,hpx,look=(camx-fx,-60 if abs(camx-fx)>260 else 0),refl=.3)
    img=cam(img,camx,560,1.45,shake=2,t=t)
    if t<.1: img=img+200*(1-t/.1)
    return img
def sh_rap(t):
    i=max(j for j,(s,_) in enumerate(RAP) if T_RAP+t>=s-1e-6); s,d=RAP[i]; lt=T_RAP+t-s; n=DOORS[4+i]
    dirs=[(-300,0),(300,0),(-250,-250),(250,-250),(0,-300),(-300,0),(300,0)]
    def lk(tt): return dirs[i] if tt<d*.5 else (0,0)
    img=door(n,lt,lookfn=lk)
    zz=1.04+.025*i+.12*lt; img=cam(img,960,555,zz,shake=3,t=t,rot=(-1)**i*1.0)
    if lt<.07: img=img+230*(1-lt/.07)
    if i<3: slam(img,t,0,RAP[3][0]-T_RAP,'EVERY CAT',.075,104)
    else: slam(img,t,RAP[3][0]-T_RAP,T_FAC-T_RAP,'HAS A FACE',.075,104)
    return img
def sh_fac(t):
    D=T_BLK-T_FAC; u=t/D
    img=plate('k7f').copy()
    bs=[[x,y-60+951*r,w,h] for r in range(3) for (x,y,w,h) in GEO['k7f'][:18]]
    # sweeping searchlight target the cats follow
    tx=960+900*math.sin(t*1.9); ty=1400+1300*math.sin(t*2.7+.6)
    snap=t>D-.7
    for j,b in enumerate(bs):
        n=(FAC+DOORS)[j%64]; c=cat.load(n); x,y,w,h=b
        recolor(img,b,c['bg'],pad=(6,6,6,6))
        fx=x+w/2; fy=y+h; hpx=h*.86
        put_cat(img,n,fx,fy,hpx,look=(0,0) if snap else (tx-fx,ty-(fy-hpx*.6)),refl=0,shadow=0)
    z=1.9-.9*ease(u*1.15); e=ease(u*1.1); cy=(2853-540/z-4)*(1-e)+(540/z+4)*e
    img=cam(img,960,cy,z,shake=2,t=t)
    if t<.1: img=img+200*(1-t/.1)
    return img
def sh_blk(t):
    img=np.zeros((H,W,3),np.float32)
    slam(img,t,0,1.15,"AND IT'S LOOKING AT YOU",.5,128,YEL)
    return img
def sh_spot(t):
    D=T_END-T_SPOT; u=t/D
    v=vid('spot',t)
    img=(v if v is not None else plate('k8').copy())
    n=HERO
    seq=[(0,(-400,0)),(1.1,(400,0)),(2.0,(300,-300)),(2.7,(0,0))]
    lk=[s for s in seq if t>=s[0]][-1][1]
    put_cat(img,n,960,872,430,look=lk,refl=.28,shadow=.7,light=1.0)
    img=cam(img,960,640-30*u,1.12+.14*ease(u),shake=1,t=t)
    img=img*min(1,t/.5)
    slam(img,t,2.9,D-.05,'SAY HI TO YOUR CAT',.2,128,shake=10)
    return img
_lg=None
def sh_end(t):
    global _lg
    img=np.zeros((H,W,3),np.float32)+np.array([15,13,12],np.float32)
    if _lg is None:
        L=np.array(Image.open(S+'kf/logo.png').convert('RGBA')).astype(np.float32); L=np.dstack([L[...,2::-1],L[...,3]])
        w=1100; _lg=cv2.resize(L,(w,int(L.shape[0]*w/L.shape[1])),interpolation=cv2.INTER_AREA)
    a=min(1,t/.25); paste_rgba(img,_lg,W/2,H*.36,1.0+.04*max(0,1-t/.2),a)
    slam(img,t,.9,9,'THE REVEAL IS LIVE',.60,150,YEL,shake=14)
    if t>1.8: paste_rgba(img,text_layer('MOVE YOUR CURSOR. THEY ARE WATCHING',56),W/2,H*.78,1.0,min(1,(t-1.8)/.3))
    D=T_OUT-T_END
    if t>D-1.1: img=img*max(0,(D-t)/1.1)
    return img
SH=[(T_DIST,sh_dist),(T_CORR,sh_corr),(T_SW,sh_sw),(T_DROP,sh_wave),(T_CL,sh_cl),(T_D1,sh_d1),(T_D3,sh_d3),(T_RAP,sh_rap),(T_FAC,sh_fac),(T_BLK,sh_blk),(T_SPOT,sh_spot),(T_END,sh_end)]
def render(t):
    i=max(j for j,(s,_) in enumerate(SH) if t>=s-1e-6); s,f=SH[i]
    img=f(t-s)
    if f not in (sh_end,): img=finish(img,t)
    return np.clip(img,0,255)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for a in sys.argv[2:]:
            cv2.imwrite(f'st_{a}.jpg',render(float(a)).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
    else:
        out,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
        import subprocess
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(render(i/FPS).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()

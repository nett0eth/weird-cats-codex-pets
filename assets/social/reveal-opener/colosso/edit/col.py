import os, sys, math, json
import numpy as np, cv2
from PIL import Image
from base import *
import cat, film
from film import cam, vid, ease, eout, spr, bbox, put_cat
KC=S+'kc/'
_p={}
def plate(k):
    if k not in _p:
        im=cv2.imread(KC+k+'.png')
        if im is None: im=np.zeros((H,W,3),np.uint8)+np.array([40,28,20],np.uint8)
        _p[k]=im.astype(np.float32)
    return _p[k].copy()
BEAT=0.6
B=lambda n: n*BEAT
HERO=6
# ---- stone shader
_st={}
def stone(n,f,k):
    key=(n,f,k)
    if key not in _st:
        s=spr(n,f,k).copy(); a=s[...,3]
        g=cv2.cvtColor(np.clip(s[...,:3],0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
        g=70+g*.42
        h,w=g.shape; rng=np.random.default_rng(5); cell=max(4,int(round(k*6)))
        nz=cv2.resize(rng.random((h//cell+1,w//cell+1)).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)
        g=g*(.82+.3*nz); g=np.round(g/14)*14
        yy=np.linspace(1.12,.72,h)[:,None]; g=g*yy
        out=np.dstack([g*1.10,g*1.0,g*.90,a])        # bluish grey (BGR)
        # moss speckle
        ms=(cv2.resize(rng.random((h//cell+1,w//cell+1)).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)>.93)
        out[...,1][ms]+=18
        _st[key]=out
    return _st[key]
_cr={}
def cracks(h,w,seed=2):
    if (h,w) not in _cr:
        rng=np.random.default_rng(seed); m=np.zeros((h,w),np.float32); order=np.zeros((h,w),np.float32)
        for c in range(9):
            x,y=w*(.5+.08*rng.normal()),h*(.30+.05*rng.normal()); ang=rng.random()*6.28
            for i in range(60):
                ang+=rng.normal()*.5; nx,ny=x+math.cos(ang)*w*.022,y+math.sin(ang)*h*.022
                cv2.line(m,(int(x),int(y)),(int(nx),int(ny)),1.0,max(2,w//160)); cv2.line(order,(int(x),int(y)),(int(nx),int(ny)),(i+1)/60,max(2,w//160)); x,y=nx,ny
        _cr[(h,w)]=(m,order)
    return _cr[(h,w)]
def rain(img,t,amt=.5,seed=0):
    rng=np.random.default_rng(seed); n=260
    xs=rng.random(n)*W*1.2; ys=rng.random(n)*H; sp=900+rng.random(n)*700; ln=30+rng.random(n)*50
    lay=np.zeros((H,W),np.float32)
    for i in range(n):
        y=(ys[i]+sp[i]*t)%(H+100)-50; x=(xs[i]-0.25*sp[i]*t)%(W*1.2)-W*.1
        cv2.line(lay,(int(x),int(y)),(int(x-ln[i]*.25),int(y+ln[i])),1.0,2)
    img+=lay[...,None]*np.array([255,235,215],np.float32)*amt*.35
def flash(t,times,dur=.18):
    return max([max(0,1-(t-x)/dur) if t>=x else 0 for x in times]+[0])
def glow_add(img,mask,col,sig,g):
    b=cv2.GaussianBlur(mask,(0,0),sig); img+=b[...,None]*np.array(col,np.float32)*g
# ---- colossus on the peak
CK=3            # integer scale for the 528 sprite -> 1584 px tall frame
def colossus(img,t0,fx,fy,k,look,phase,tt):
    """phase: 'stone' | 'break' | 'alive'. returns nothing; draws at feet (fx,fy)"""
    n=HERO; x0,y0,x1,y1,w=bbox(n); f=cat.frame_for(look[0],look[1],dead=.5)
    col=spr(n,f,k); cx=fx-((x0+x1)/2-w/2)*k; top=fy-y1*k; cy=top+col.shape[0]/2
    if phase=='alive':
        paste_rgba(img,col,cx,cy); return
    st=stone(n,0,k).copy(); h,wd=st.shape[:2]; m,order=cracks(h,wd)
    if phase=='stone':
        g=np.clip((tt-order)*4,0,1)*m*(st[...,3]>0)       # cracks grow with tt 0..1
        paste_rgba(img,st,cx,cy)
        lay=np.zeros((H,W),np.float32); xx0,yy0=int(round(cx-wd/2)),int(round(cy-h/2))
        X0,Y0,X1,Y1=max(0,xx0),max(0,yy0),min(W,xx0+wd),min(H,yy0+h)
        lay[Y0:Y1,X0:X1]=g[Y0-yy0:Y1-yy0,X0-xx0:X1-xx0]
        img+=lay[...,None]*np.array([200,240,255],np.float32); glow_add(img,lay,(120,200,255),14,1.6)
        return
    # break: colour cat underneath, stone chunks fly
    paste_rgba(img,col,cx,cy)
    cs=max(24,int(k*16)); rng=np.random.default_rng(9)
    for gy in range(0,h,cs):
        for gx in range(0,wd,cs):
            ch=st[gy:gy+cs,gx:gx+cs]
            if ch[...,3].max()<10: continue
            dx,dy=(gx+cs/2-wd/2),(gy+cs/2-h*.35); d=math.hypot(dx,dy)+1
            delay=.0+.10*rng.random()+d/(wd*4.0)
            u=tt-delay
            if u<=0: px,py=gx,gy
            else:
                v=(900+900*rng.random()); px=gx+dx/d*v*u+rng.normal()*40*u; py=gy+dy/d*v*u-300*u+1900*u*u
            paste_rgba(img,ch,cx-wd/2+px+cs/2,cy-h/2+py+cs/2)
def fog(img,t,y,amt=.5,col=(70,55,45)):
    xx=np.arange(W)[None,:]; yy=np.arange(H)[:,None]
    band=np.exp(-((yy-y)/120.)**2)*(.6+.4*np.sin(xx/260.+t*.7+yy/90.))
    img[:]=img*(1-amt*band[...,None])+np.array(col,np.float32)*amt*band[...,None]

# ---- army on the plaza
ARMY=[593,743,594,833,235,795,328,863,105,64,282,767,338,257,959,853,673,426,879,364,946,988,920,247,314,505,878,888,497,335,320,306,570,367,978,280,307,961,386,337,190,929,745,397,332,450,537,465,71,765,953,442,932,194,599,122,151,130,381,141]
HORIZ=.428     # horizon y (fraction) of plate c4
def army(img,t,look_pt=None,front=False,cols=13,rows=7,reveal=None):
    hy=HORIZ*H; idx=0
    for r in range(rows):                      # far to near
        d=1.0-r/(rows-1)                       # 1 far .. 0 near
        s=1/(1+3.2*d)                          # perspective scale
        fy=hy+(H*1.04-hy)*s**1.0
        hpx=330*s
        nc=cols+ (1 if r%2 else 0)
        for c in range(nc):
            n=ARMY[idx%len(ARMY)]; idx+=1
            fx=W/2+(c-(nc-1)/2)*470*s
            if fx<-200 or fx>W+200: continue
            if reveal is not None and (r*.08+abs(c-(nc-1)/2)*.03)>reveal: continue
            lk=(0,0) if front or look_pt is None else (look_pt[0]-fx,look_pt[1]-(fy-hpx*.6))
            x0,y0,x1,y1,w=bbox(n); k=hpx/(.72*w)          # same scale for every cat (frame based)
            f=cat.frame_for(lk[0],lk[1],dead=hpx*.15)
            sp_=spr(n,f,max(.25,round(k*4)/4)); light=.55+.45*(1-d)
            kk=sp_.shape[0]/w; cx=fx-((x0+x1)/2-w/2)*kk; top=fy-y1*kk
            sw=(x1-x0)*kk*.5; sh=np.zeros((int(sw*.4)+2,int(sw*2)+2,4),np.float32); cv2.ellipse(sh,(sh.shape[1]//2,sh.shape[0]//2),(int(sw*.9),max(1,int(sw*.14))),0,0,360,(0,0,0,150),-1); paste_rgba(img,sh,fx,fy)
            ss=sp_.copy(); ss[...,:3]*=light
            paste_rgba(img,ss,cx,top+ss.shape[0]/2)

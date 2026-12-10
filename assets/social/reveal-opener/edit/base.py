import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cat
S='/home/user/rv/'; FPS=30; W,H=1920,1080
FONT=S+'src/Pixelify.ttf'
WHITE=(255,255,255); YEL=(0,212,255); AMB=(60,170,255)
def font(size):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
_tl={}
def text_layer(txt,size,col=WHITE):
    k=(txt,size,col)
    if k not in _tl:
        f=font(size); bb=f.getbbox(txt); pad=int(size*.45)
        w,h=bb[2]-bb[0]+2*pad, bb[3]-bb[1]+2*pad; ow=max(3,size//16)
        m=Image.new('L',(w,h)); ImageDraw.Draw(m).text((pad-bb[0],pad-bb[1]),txt,font=f,fill=255)
        M=(np.array(m)>127).astype(np.float32)
        O=cv2.dilate(M.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ow+1,2*ow+1))).astype(np.float32)
        halo=cv2.GaussianBlur(O,(0,0),size*.16)*.55
        a=np.maximum(np.maximum(O,halo),M)
        rgb=np.zeros((h,w,3),np.float32)+np.array(col,np.float32)*M[...,None]
        _tl[k]=np.dstack([rgb,a*255])
    return _tl[k]
def paste_rgba(img,lay,cx,cy,sc=1.0,alpha=1.0,interp=cv2.INTER_LINEAR):
    if sc!=1.0: lay=cv2.resize(lay,(max(1,int(lay.shape[1]*sc)),max(1,int(lay.shape[0]*sc))),interpolation=interp)
    Hh,Ww=img.shape[:2]; h,w=lay.shape[:2]; x0,y0=int(round(cx-w/2)),int(round(cy-h/2))
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(Ww,x0+w),min(Hh,y0+h)
    if X1<=X0 or Y1<=Y0: return
    s=lay[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=s[...,3:4]/255*alpha
    img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+s[...,:3]*a
def slam(img,t,t0,t1,txt,cy,size,col=WHITE,fade=.07,shake=22):
    if not (t0<=t<t1): return
    lay=text_layer(txt,size,col); u=t-t0
    sc=1.0+0.7*max(0,1-u/.1)**2+.025*u
    sh=(0.5-np.random.default_rng(int(t*1000)).random(2))*shake*max(0,1-u/.22)
    a=min(1,u/.04)*min(1,(t1-t)/fade)
    paste_rgba(img,lay,W/2+sh[0],cy*H+sh[1],sc,a)
def cover(f,fx=.5,fy=.5,z=1.0):
    h,w=f.shape[:2]; s=max(W/w,H/h)*z; nw,nh=math.ceil(w*s),math.ceil(h*s)
    r=cv2.resize(f,(nw,nh),interpolation=cv2.INTER_LINEAR)
    x0=int(np.clip(fx*nw-W/2,0,nw-W)); y0=int(np.clip(fy*nh-H/2,0,nh-H))
    return r[y0:y0+H,x0:x0+W].copy(),(s,x0,y0)
def cat_bgra(n,f,size):
    s=cat.sprite(n,f,size).astype(np.float32); return np.dstack([s[...,2::-1],s[...,3]])

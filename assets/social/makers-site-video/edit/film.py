import os, sys, math, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
S='/home/user/mk/'; FPS=30; W,H=1920,1080; N=1170
FONT=S+'fonts/Pixelify.ttf'
WHITE=(255,255,255); YEL=(0,233,255); GRAY=(150,150,150); CHAR=(15,13,12)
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
def paste(img,lay,cx,cy,sc=1.0,alpha=1.0,interp=cv2.INTER_LINEAR):
    if sc!=1.0: lay=cv2.resize(lay,(max(1,int(lay.shape[1]*sc)),max(1,int(lay.shape[0]*sc))),interpolation=interp)
    Hh,Ww=img.shape[:2]; h,w=lay.shape[:2]; x0,y0=int(round(cx-w/2)),int(round(cy-h/2))
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(Ww,x0+w),min(Hh,y0+h)
    if X1<=X0 or Y1<=Y0: return
    s=lay[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=s[...,3:4]/255*alpha
    img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+s[...,:3]*a
def slam(img,f,f0,f1,txt,cx,cy,size,col=WHITE,left=False,shake=20,fade=3):
    if not (f0<=f<f1): return
    lay=text_layer(txt,size,col); u=(f-f0)/FPS
    sc=1.0+0.7*max(0,1-u/.1)**2+.02*u
    sh=(0.5-np.random.default_rng(f*7+len(txt)).random(2))*shake*max(0,1-u/.22)
    a=min(1,(f-f0+1)/2)*min(1,(f1-f)/fade)
    if left: cx=cx+lay.shape[1]/2-int(size*.45)
    paste(img,lay,cx+sh[0],cy+sh[1],sc,a)
_cache={}
def src(scene,i):
    k=(scene,i)
    if k not in _cache:
        if len(_cache)>3: _cache.pop(next(iter(_cache)))
        im=None
        while im is None and i>=0: im=cv2.imread(f'{S}cap/{scene}/{i:05d}.jpg'); i-=1
        _cache[k]=im
    return _cache[k]
LAG={'s3':2,'s4':2,'s5':2,'s6':2}
def cam(scene,i,cx=640,cy=360,z=1.0):
    im=src(scene,i+LAG.get(scene,0)); w=1280/z; h=720/z
    cx=min(max(cx,w/2),1280-w/2); cy=min(max(cy,h/2),720-h/2)
    x0=(cx-w/2)*3; y0=(cy-h/2)*3
    M=np.float32([[W/(w*3),0,-x0*W/(w*3)],[0,H/(h*3),-y0*H/(h*3)]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if z<1.4 else cv2.INTER_LINEAR).astype(np.float32)
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def eo(u): u=min(1,max(0,u)); return 1-(1-u)**3
LOG={s:json.load(open(f'{S}cap/{s}/log.json')) for s in ['s1','s2','s3','s4','s5','s6']}
def pos(s,i): 
    p=[e for e in LOG[s] if isinstance(e[0],int)]; e=p[min(i,len(p)-1)]; return e[1],e[2]
def clicks(s): return [e[1] for e in LOG[s] if e[0]=='click']
def keys(s): return [e[1] for e in LOG[s] if e[0]=='key']
def pulse(s,i,amt=.05,dec=7):
    v=0
    for c in clicks(s):
        c=c-LAG.get(s,0)
        if 0<=i-c<dec*2: v=max(v,amt*math.exp(-(i-c)/dec*2.2))
    return v
logo=cv2.imread(S+'logo.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
def logo_at(img,cx,cy,w,alpha=1.0,sc=1.0):
    l=cv2.resize(logo,(w,int(w*logo.shape[0]/logo.shape[1])),interpolation=cv2.INTER_AREA); paste(img,l,cx,cy,sc,alpha)
_sh=None
def wm(img):
    global _sh
    w=300; l=cv2.resize(logo,(w,int(w*logo.shape[0]/logo.shape[1])),interpolation=cv2.INTER_AREA)
    if _sh is None:
        a=cv2.GaussianBlur(cv2.dilate(l[...,3],np.ones((5,5),np.uint8)),(0,0),5); _sh=np.dstack([np.zeros(l.shape[:2]+(3,),np.float32),np.clip(a*1.6,0,255)*.75])
    paste(img,_sh,60+150,36+52); paste(img,l,60+150,36+50)
def blank(): return np.zeros((H,W,3),np.float32)+np.array(CHAR,np.float32)
def gif_frames(p,size):
    g=Image.open(p); out=[]
    for k in range(g.n_frames):
        g.seek(k); out.append(cv2.cvtColor(np.array(g.convert('RGB').resize((size,size),Image.NEAREST)),cv2.COLOR_RGB2BGR).astype(np.float32))
    return out
GS=560
GIFS=[gif_frames(S+'cap/'+n,GS) for n in ['g_a.gif','s5.gif','g_c.gif']]
def rgba(p,size):
    a=np.array(Image.open(p).convert('RGBA').resize((size,size),Image.NEAREST)).astype(np.float32); return np.dstack([a[...,2::-1],a[...,3]])
PF=380
PFPS=[rgba(S+'cap/'+n,PF) for n in ['s6.png','p_1.png','p_2.png']]
def card(f,f0,lines,size=170,gap=1.12):
    img=np.zeros((H,W,3),np.float32)+np.array(CHAR,np.float32)
    n=len(lines); y0=H/2-(n-1)*size*gap/2
    for k,(t,c,d) in enumerate(lines): slam(img,f,f0+d,10**6,t,W/2,y0+k*size*gap,size,c,shake=26)
    return img
def flash(img,f,f0,n=4,amt=.85):
    if f0<=f<f0+n: a=amt*(1-(f-f0)/n); img[:]=img*(1-a)+255*a
banner=None
def frame(f):
    global banner
    if f<120:                                   # A hook
        img=cam('s1',f)
        if f<60:
            slam(img,f,-9,60,'THE CATS',100,330,150,left=True); slam(img,f,-9,60,'ARE',100,500,150,left=True); slam(img,f,6,60,'REVEALED.',100,670,150,left=True,shake=30)
        else:
            slam(img,f,60,120,'NOW PUT',100,330,150,left=True); slam(img,f,67,120,'YOURS',100,500,150,left=True); slam(img,f,74,120,'TO WORK.',100,670,150,YEL,left=True,shake=30)
        wm(img)
        if f>=114: 
            z=1+((f-113)/6)**2*.35; M=cv2.getRotationMatrix2D((W*.71,H*.42),0,z); img=cv2.warpAffine(img,M,(W,H))
        return img
    if f<300:                                   # B wall
        i=f-120; u=ease(i/85); z=2.0-u*1.0+max(0,i-85)/95*.05
        ks=range(max(0,i-6),i+1); cx=np.mean([pos('s2',k)[0] for k in ks]); cy=np.mean([pos('s2',k)[1] for k in ks])
        cx=cx*(1-u)+640*u; cy=cy*(1-u)+360*u
        img=cam('s2',i,cx,cy,z)
        slam(img,f,203,249,'THE NEW WEIRDCATS.XYZ',W/2,965,88)
        slam(img,f,251,297,'EVERY CAT FOLLOWS YOUR CURSOR',W/2,965,84,YEL)
        flash(img,f,120,5)
        return img
    if f<420:                                   # C find
        i=f-300
        if i<45: u=ease(i/40); cx,cy,z=330,215+u*10,1.75+u*.08
        else: u=eo((i-45)/7); cx,cy,z=330+(780-330)*u,220+(345-220)*u,1.83-(1.83-1.15)*u+max(0,i-52)/68*.04
        img=cam('s3',i,cx,cy,z+pulse('s3',i,.03))
        flash(img,f,345,3,.35)
        return img
    if f<480:                                   # D gate
        if f<435: return card(f,420,[('HOLDERS',WHITE,0),('GET TOYS.',YEL,5)])
        i=f-420; u=ease((i-15)/14)*(1-ease((i-44)/8)); z=1.0+u*.35+pulse('s4',i,.05)
        img=cam('s4',i,640+(380-640)*u,360+(430-360)*u,z)
        return img
    if f<720:                                   # E gif maker
        if f<495: return card(f,480,[('GIF MAKER',WHITE,0),('YOUR CAT. YOUR CAPTION.',YEL,5)],size=150) if False else card(f,480,[('GIF MAKER',WHITE,0)],size=210)
        i=f-480; img=cam('s5',i,640,415,1.18+pulse('s5',i,.045))
        if f>=714:
            z=1+((f-713)/6)**2*.5; img=cv2.warpAffine(img,cv2.getRotationMatrix2D((W*.3,H*.5),0,z),(W,H))
        return img
    if f<780:                                   # F gifs
        img=blank(); i=f-720; k=int((i/FPS)/.06)%24
        for j in range(3):
            d=i-j*5
            if d<0: continue
            sc=1+.25*math.exp(-d/2.5)*math.cos(d*.9) if d<14 else 1.0
            g=GIFS[j][k]; g=np.dstack([g,np.full((GS,GS),255,np.float32)])
            paste(img,g,W/2+(j-1)*(GS+50),600,sc,min(1,(d+1)/2),interp=cv2.INTER_NEAREST)
        slam(img,f,722,780,'MAKE IT MOVE.',W/2,170,150,YEL,shake=30)
        flash(img,f,720,4)
        return img
    if f<945:                                   # G pfp maker
        if f<795: return card(f,780,[('PFP MAKER',WHITE,0)],size=210)
        i=f-780; img=cam('s6',i,640,415,1.18+pulse('s6',i,.045))
        return img
    if f<1020:                                  # H profile mock
        img=blank(); i=f-945
        if banner is None:
            b=cam('s2',150,640,400,1.0)[200:560]; banner=cv2.GaussianBlur(b,(0,0),2)*.38
        img[0:360]=banner
        cx,cy=330,380
        cv2.circle(img,(cx,cy),PF//2+14,CHAR,-1,cv2.LINE_AA)
        sw=[0,30,45,60]; idx=[0,1,2,0]; j=max(k for k in range(4) if i>=sw[k]); d=i-sw[j]
        sc=1+.22*math.exp(-d/2.5)*math.cos(d*.9) if d<14 else 1.0
        paste(img,PFPS[idx[j]],cx,cy,sc,min(1,(d+1)/2),interp=cv2.INTER_NEAREST if sc==1 else cv2.INTER_LINEAR)
        paste(img,text_layer('YOU, BUT WEIRDER',72),140+text_layer('YOU, BUT WEIRDER',72).shape[1]/2-32,650,1,1)
        paste(img,text_layer('@yourhandle',48,GRAY),140+text_layer('@yourhandle',48,GRAY).shape[1]/2-21,740,1,1)
        for k,wd in enumerate([760,640,420]): cv2.rectangle(img,(140,830+k*56),(140+wd,860+k*56),(44,40,38),-1)
        slam(img,f,950,1020,'MAKE IT',1380,590,150,shake=30); slam(img,f,957,1020,'YOURS.',1380,760,150,YEL,shake=30)
        flash(img,f,945,4,.6)
        return img
    if f<1050: return card(f,1020,[('HOLDERS',WHITE,0),('ONLY.',YEL,5)],size=200)
    if f<1080: return card(f,1050,[('NO CAT?',WHITE,0),('MINT IS OPEN.',YEL,6)],size=170)
    img=blank(); i=f-1080
    sc=1+.6*max(0,1-i/3)**2
    logo_at(img,W/2,410,1000,min(1,(i+1)/2),sc)
    slam(img,f,1092,N,'WEIRDCATS.XYZ',W/2,680,110,YEL)
    slam(img,f,1104,N,'GIF MAKER + PFP MAKER. HOLDERS ONLY.',W/2,820,52,WHITE,shake=8)
    flash(img,f,1080,4,.5)
    if f>=1140: img*=max(0,1-(f-1140)/26)
    return img
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in sys.argv[2:]: cv2.imwrite(f'{S}out/still_{int(f):04d}.jpg',np.clip(frame(int(f)),0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(np.clip(frame(f),0,255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()

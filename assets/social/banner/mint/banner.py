import sys; sys.path.insert(0,'/tmp/claude-0/b'); import pet2 as P, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U="/mnt/user-data/uploads/Claude Code/weirdcats-banner-mint/"
F=U+"PixelifyWC6-Bold.ttf"
S=2  # supersample: work at 3000x1000
W,H=1500*S,500*S
LOGO=Image.open(U+"logo2026.png").convert("RGBA")

def open_door(bg):
    """paint the door interior as open light (kf 1344x768 coords)"""
    a=np.array(bg).astype(np.float32); h,w=a.shape[:2]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    cx,cy,rx,ry=674,300,152,118
    m=((xx>=522)&(xx<=826)&(yy>=cy)&(yy<=606)) | ((((xx-cx)/rx)**2+((yy-cy)/ry)**2)<=1)
    m=m.astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1.2)
    d=np.sqrt(((xx-cx)/170)**2+((yy-430)/260)**2)
    k=np.clip(1-d,0,1)[...,None]
    light=np.array([255,214,150])*(1-k)+np.array([255,253,245])*k
    a=a*(1-m[...,None])+light*m[...,None]
    bloom=cv2.GaussianBlur(m,(0,0),22)[...,None]*0.55*(1-m[...,None])
    a=a+(np.array([255,245,215])-a)*bloom
    # spill on path + soft halo
    g=np.exp(-(((xx-cx)/260)**2+((yy-640)/90)**2))*0.55 + np.exp(-(((xx-cx)/330)**2+((yy-380)/300)**2))*0.25*(1-m)
    a=a+(np.array([255,240,200])-a)*g[...,None]*0.8
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))

def rays(img,cx,cy,alpha=0.22):
    o=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    cols=[(255,59,48),(255,149,0),(255,214,10),(52,199,89),(0,199,255),(10,132,255)]
    L=3000
    import math
    for i,c in enumerate(cols):
        for side in (-1,1):
            ang=math.radians(-90+side*(25+i*9)); ang2=math.radians(-90+side*(25+i*9+7))
            p=[(cx,cy),(cx+L*math.cos(ang),cy+L*math.sin(ang)),(cx+L*math.cos(ang2),cy+L*math.sin(ang2))]
            d.polygon(p,fill=c+(int(255*alpha),))
    o=o.filter(ImageFilter.GaussianBlur(6*S))
    img.alpha_composite(o)

def text(img,xy,s,size,fill=(255,255,255),anchor="la",outline=3,glow=True):
    f=ImageFont.truetype(F,size*S)
    lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    x,y=xy[0]*S,xy[1]*S
    if glow:
        sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+3*S,y+4*S),s,font=f,fill=(0,0,0,200),anchor=anchor,stroke_width=outline*S,stroke_fill=(0,0,0,200))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7*S)))
    d.text((x,y),s,font=f,fill=fill,anchor=anchor,stroke_width=outline*S,stroke_fill=(8,8,12))
    img.alpha_composite(lay)
    return ImageDraw.Draw(img).textbbox((x,y),s,font=f,anchor=anchor,stroke_width=outline*S)

def logo(img,x,y,w):
    L=LOGO.resize((int(w*S),int(LOGO.height*w*S/LOGO.width)),Image.NEAREST if w*S<LOGO.width/2 else Image.LANCZOS)
    sh=Image.new("RGBA",img.size,(0,0,0,0)); a=L.split()[3]
    blk=Image.new("RGBA",L.size,(0,0,0,190)); blk.putalpha(a.point(lambda v:int(v*0.75)))
    sh.paste(blk,(int(x*S)+3*S,int(y*S)+4*S),blk); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6*S)))
    img.alpha_composite(L,(int(x*S),int(y*S))); return L.height/S

def cats(img,lineup,feet,sc):
    a=cv2.cvtColor(np.array(img.convert("RGB")),cv2.COLOR_RGB2BGR).astype(np.float32)
    for n,cx in lineup: P.draw(a,n,(0,0),cx*S,feet*S,sc*S,glow=0,shadow=0.55)
    out=Image.fromarray(cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)).convert("RGBA")
    return out

def sky(w,h):
    yy=np.linspace(0,1,h)[:,None,None]
    top=np.array([10,21,47]);bot=np.array([11,17,30])
    a=np.broadcast_to(top*(1-yy)+bot*yy,(h,w,3)).copy()
    r=np.random.default_rng(3)
    for _ in range(int(w*h/9000)):
        x,y=r.integers(0,w),r.integers(0,int(h*.75)); b=r.uniform(90,230); a[y:y+S,x:x+S]=b
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")

kf=Image.open("/tmp/claude-0/b/approach.png").convert("RGB")
kfo=open_door(kf)

def door_bg(cxd, opened=True, scale=None):
    """sky canvas + door keyframe placed so the door centre lands on cxd (banner px)"""
    src=kfo if opened else kf
    sc=scale or (H/768)
    k=src.resize((int(1344*sc),int(768*sc)),Image.LANCZOS).convert("RGBA")
    c=sky(W,H); ox=int(cxd*S-674*sc); oy=H-k.height
    # feather the keyframe's left/right edges into the sky
    m=np.ones((k.height,k.width),np.float32); fe=int(160*S)
    ramp=np.linspace(0,1,fe)
    if ox>0: m[:,:fe]*=ramp
    if ox+k.width<W: m[:,-fe:]*=ramp[::-1]
    ground=Image.new("RGBA",(W,H),(13,26,22,255))
    gm=np.zeros((H,W),np.float32); gm[int(H-(768-560)*sc):,:]=1; gm=cv2.GaussianBlur(gm,(0,0),20*S)
    c=Image.composite(ground,c,Image.fromarray((gm*255).astype(np.uint8)))
    kk=k.copy(); kk.putalpha(Image.fromarray((m*255).astype(np.uint8)))
    c.alpha_composite(kk,(ox,oy)); return c,sc,ox,oy

def save(img,name):
    img.convert("RGB").save(f"/tmp/claude-0/b/out/{name}_3000x1000.png")
    img.convert("RGB").resize((1500,500),Image.LANCZOS).save(f"/tmp/claude-0/b/out/{name}_1500x500.png")

import os; os.makedirs("/tmp/claude-0/b/out",exist_ok=True)

# ---------- A: door open on the right, text left ----------
cxd=1085
img,sc,ox,oy=door_bg(cxd)
rays(img,cxd*S,int((oy+300*sc)),0.16)
feet=470
img=cats(img,[(21,cxd-330),(4,cxd-238),(5,cxd-148),(8,cxd+148),(10,cxd+238),(7,cxd+330)],feet,0.62)
lx=345
h=logo(img,lx,155,330)
text(img,(lx,155+h+16),"THE DOOR IS OPEN.",46)
text(img,(lx,155+h+76),"MINT LIVE NOW",28,fill=(255,214,10))
text(img,(lx,155+h+114),"ONLY ON OPENSEA",20,fill=(235,235,240))
save(img,"weirdcats_banner_x_mint_A")

# ---------- B: door centred, cats both sides, one big line ----------
cxd=750
img,sc,ox,oy=door_bg(cxd)
rays(img,cxd*S,int((oy+300*sc)),0.22)
img=cats(img,[(3,cxd-560),(21,cxd-450),(4,cxd-340),(5,cxd-230),(8,cxd+230),(10,cxd+340),(7,cxd+450),(19,cxd+560)],feet,0.62)
logo(img,350,150,270)
text(img,(1150,168),"MINT LIVE",44,fill=(255,214,10),anchor="ma")
text(img,(1150,222),"ONLY ON OPENSEA",20,anchor="ma")
save(img,"weirdcats_banner_x_mint_B")

# ---------- C: charcoal, big logo, rainbow door ----------
img=Image.new("RGBA",(W,H),(12,13,15,255))
cols=[(255,59,48),(255,149,0),(255,214,10),(52,199,89),(0,199,255),(10,132,255)]
dx,dw,dt,db=1095,250,140,470
def doorshape(d,inset,fill):
    x0,x1=(dx-dw/2+inset)*S,(dx+dw/2-inset)*S
    d.ellipse((x0,(dt+inset)*S,x1,(dt+dw-inset)*S),fill=fill); d.rectangle((x0,(dt+dw/2)*S,x1,db*S),fill=fill)
gl=Image.new("RGBA",(W,H),(0,0,0,0)); doorshape(ImageDraw.Draw(gl),-10,(255,236,200,150))
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40*S)))
d=ImageDraw.Draw(img)
for i,c in enumerate(cols[::-1]):
    doorshape(d,-(5-i)*5-3,c+(255,))
doorshape(d,3,(255,248,232,255))
inn=Image.new("RGBA",(W,H),(0,0,0,0)); doorshape(ImageDraw.Draw(inn),30,(255,255,252,255))
img.alpha_composite(inn.filter(ImageFilter.GaussianBlur(28*S)))
fl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(fl).ellipse(((dx-260)*S,(feet-14)*S,(dx+260)*S,(feet+22)*S),fill=(255,236,200,90))
img.alpha_composite(fl.filter(ImageFilter.GaussianBlur(14*S)))
img=cats(img,[(21,dx-300),(4,dx-200),(5,dx-90),(10,dx+90),(8,dx+200),(7,dx+300)],feet,0.62)
d=ImageDraw.Draw(img); d.line((0,feet*S+2*S,W,feet*S+2*S),fill=(40,42,48),width=2*S)
lx=345
h=logo(img,lx,155,340)
text(img,(lx,155+h+16),"MINT IS LIVE.",50,glow=False)
text(img,(lx,155+h+84),"ONLY ON OPENSEA",22,fill=(255,214,10),glow=False)
save(img,"weirdcats_banner_x_mint_C")

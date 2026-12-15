import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U="/mnt/user-data/uploads/Claude Code/weirdcats-banner-mint/"
F=U+"PixelifyWC6-Bold.ttf"; LOGO=Image.open(U+"logo2026.png").convert("RGBA")
GL=Image.open("giphy_logo.png").convert("RGBA")
RV="/home/user/rv/reveal-1011/"
S=2; W,H=1500*S,500*S
BG=(12,13,15)

def frame(i,k):
    s=Image.open(f"{RV}strips/{i}.png").convert("RGBA"); h=s.height
    return s.crop((k*h,0,(k+1)*h,h))
def tilebg(i):
    return Image.open(f"{RV}images/{i}.png").convert("RGB").getpixel((5,5))

def shadow_text(img,x,y,s,f,anchor,outline):
    sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+3*S,y+4*S),s,font=f,fill=(0,0,0,200),anchor=anchor,stroke_width=outline*S,stroke_fill=(0,0,0,200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7*S)))
def text(img,xy,s,size,fill=(255,255,255),anchor="la",outline=3):
    f=ImageFont.truetype(F,size*S); x,y=xy[0]*S,xy[1]*S
    shadow_text(img,x,y,s,f,anchor,outline)
    ImageDraw.Draw(img).text((x,y),s,font=f,fill=fill,anchor=anchor,stroke_width=outline*S,stroke_fill=(8,8,12))
    return ImageDraw.Draw(img).textbbox((x,y),s,font=f,anchor=anchor,stroke_width=outline*S)
def chroma(img,xy,s,size,anchor="la",D=2):
    f=ImageFont.truetype(F,size*S); x,y=xy[0]*S,xy[1]*S
    shadow_text(img,x,y,s,f,anchor,3)
    ImageDraw.Draw(img).text((x,y),s,font=f,fill=(8,8,12),anchor=anchor,stroke_width=3*S,stroke_fill=(8,8,12))
    for dx,col in ((-D,(250,42,90)),(D,(44,216,250)),(0,(254,254,254))):
        l=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(l).text((x+dx*S,y),s,font=f,fill=col,anchor=anchor); img.alpha_composite(l)
    return ImageDraw.Draw(img).textbbox((x,y),s,font=f,anchor=anchor)
def giphy_row(img,x,y,n=28,num="36M+"):
    bb=chroma(img,(x,y),num,n); x2=bb[2]/S+12
    bb2=text(img,(x2,y+n*0.32),"views on",int(n*0.62),outline=2)
    gh=int(n*S); G=GL.resize((int(GL.width*gh/GL.height),gh),Image.LANCZOS)
    gx,gy=int(bb2[2]+10*S),int(y*S+n*0.02*S)
    sh=Image.new("RGBA",img.size,(0,0,0,0)); blk=Image.new("RGBA",G.size,(0,0,0,200)); blk.putalpha(G.split()[3])
    sh.paste(blk,(gx+2*S,gy+3*S),blk); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5*S))); img.alpha_composite(G,(gx,gy))
def logo(img,x,y,w):
    L=LOGO.resize((int(w*S),int(LOGO.height*w*S/LOGO.width)),Image.LANCZOS)
    sh=Image.new("RGBA",img.size,(0,0,0,0)); blk=Image.new("RGBA",L.size,(0,0,0,190)); blk.putalpha(L.split()[3].point(lambda v:int(v*.75)))
    sh.paste(blk,(int(x*S)+3*S,int(y*S)+4*S),blk); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6*S)))
    img.alpha_composite(L,(int(x*S),int(y*S))); return L.height/S
def mintline(img,x,y,size=22,price=True):
    bb=text(img,(x+2,y),"MINT OPEN",size,fill=(255,214,10))
    d=ImageDraw.Draw(img); sx=bb[2]+12*S; d.rectangle((sx,(y+10)*S,sx+6*S,(y+16)*S),fill=(255,214,10))
    text(img,(sx/S+18,y),"0.0015 ETH ON OPENSEA" if price else "ONLY ON OPENSEA",size)
def bgcanvas():
    yy=np.linspace(0,1,H)[:,None,None]; top=np.array([14,20,36]); bot=np.array(BG)
    a=np.broadcast_to(top*(1-yy)+bot*yy,(H,W,3)).astype(np.uint8).copy()
    r=np.random.default_rng(3)
    for _ in range(int(W*H/12000)):
        x,y=r.integers(0,W),r.integers(0,int(H*.7)); a[y:y+S,x:x+S]=int(r.uniform(70,200))
    return Image.fromarray(a).convert("RGBA")
def glowspot(img,cx,cy,rx,ry,col,k):
    sw,sh=W//4,H//4; yy,xx=np.mgrid[0:sh,0:sw].astype(np.float32)
    g=np.exp(-(((xx-cx/4)/(rx/4))**2+((yy-cy/4)/(ry/4))**2))*k
    l=Image.fromarray((g*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    c=Image.new("RGBA",(W,H),col+(0,)); c.putalpha(l); img.alpha_composite(c)
def save(img,name):
    img=img.convert("RGB"); img.save(name+"_3000x1000.png"); img.resize((1500,500),Image.LANCZOS).save(name+"_1500x500.png")

opt=sys.argv[1]
if opt=="A":   # lineup on a ledge, all looking at the headline
    img=bgcanvas()
    glowspot(img,1160*S,430*S,520*S,140*S,(90,120,255),0.18)
    d=ImageDraw.Draw(img); d.rectangle((0,455*S,W,H),fill=(22,24,30)); d.rectangle((0,455*S,W,458*S),fill=(48,52,64))
    ids=[73,162,155,227,70,303,274,322]; xs=np.linspace(880,1395,len(ids)); size=128
    for i,x in zip(ids,xs):
        fr=frame(i,8).resize((size*S,size*S),Image.NEAREST)
        sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse(((x-36)*S,450*S,(x+36)*S,462*S),fill=(0,0,0,150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3*S)))
        img.alpha_composite(fr,(int((x-size/2)*S),int((458-size+2)*S)))
    lx,ty=430,140
    h=logo(img,lx,ty,260)
    text(img,(lx,ty+h+14),"THEY LOOK BACK.",46)
    mintline(img,lx,ty+h+74)
    giphy_row(img,lx,ty+h+112)
    save(img,"weirdcats_banner_x_36M_A")
if opt in("B","C"):
    cols,rows=(11,4) if opt=="C" else (6,4); t=125
    pool=[32,39,51,52,59,63,70,73,75,81,108,111,113,117,128,142,148,149,155,156,161,162,168,170,172,176,177,178,184,185,187,188,201,213,219,227,231,234,240,245,249,260,265,271,274,289,294,295,303,309,310,322]
    rng=np.random.default_rng(7); rng.shuffle(pool)
    img=Image.new("RGBA",(W,H),BG+(255,))
    x0=1500-cols*t if opt=="B" else (1500-cols*t)//2
    y0=0
    for r in range(rows):
        for c in range(cols):
            i=pool[(r*cols+c)%len(pool)]; x=x0+c*t; y=y0+r*t
            cx=x+t/2
            if opt=="B": k=[6,7,7,8][r]
            else: k=([4,3,3,2][r] if cx<750 else [6,7,7,8][r])
            tile=Image.new("RGBA",(t*S,t*S),tilebg(i)+(255,))
            fr=frame(i,k).resize((int(t*S*1.0),int(t*S*1.0)),Image.NEAREST)
            tile.alpha_composite(fr,(0,int(t*S*0.06)))
            img.alpha_composite(tile,(x*S,y*S))
            ImageDraw.Draw(img).rectangle((x*S,y*S,(x+t)*S-1,(y+t)*S-1),outline=BG+(255,),width=2*S)
    # darken toward text area
    yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32)
    if opt=="B":
        a=np.clip((xx*4/S-760)/420,0,1); a=1-a*0.95
    else:
        a=np.exp(-(((xx*4/S-750)/430)**2+((yy*4/S-270)/170)**2)); a=0.3+0.78*np.exp(-(((xx*4/S-750)/360)**2+((yy*4/S-280)/160)**4))
    m=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    dark=Image.new("RGBA",(W,H),BG+(0,)); dark.putalpha(m); img.alpha_composite(dark)
    if opt=="B":
        lx,ty=430,140
        h=logo(img,lx,ty,260); text(img,(lx,ty+h+14),"THEY LOOK BACK.",46)
        mintline(img,lx,ty+h+74); giphy_row(img,lx,ty+h+112)
    else:
        cx=750; ty=150
        L=LOGO; w=280; lh=L.height*w/L.width; logo(img,cx-w/2,ty,w)
        text(img,(cx,ty+lh+14),"THEY LOOK BACK.",50,anchor="ma")
        f=ImageFont.truetype(F,22*S)
        # centered mint line
        tmp=Image.new("RGBA",img.size,(0,0,0,0)); s1,s2="MINT OPEN","0.0015 ETH ON OPENSEA"
        w1=ImageDraw.Draw(tmp).textlength(s1,font=f)/S; w2=ImageDraw.Draw(tmp).textlength(s2,font=f)/S
        sx=cx-(w1+36+w2)/2; mintline(img,sx-2,ty+lh+80)
        f2=ImageFont.truetype(F,28*S); wn=ImageDraw.Draw(tmp).textlength("36M+",font=f2)/S
        giphy_row(img,cx-(wn+12+95+10+120)/2,ty+lh+118)
    save(img,f"weirdcats_banner_x_36M_{opt}")

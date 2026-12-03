exec(open('/tmp/claude-0/b/lib.py').read())
import math
GL=Image.open('/tmp/claude-0/b/giphy_logo.png').convert('RGBA')

def chroma(img,xy,s,size,anchor="la",D=2):
    f=ImageFont.truetype(F,size*S); x,y=xy[0]*S,xy[1]*S
    sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+3*S,y+4*S),s,font=f,fill=(0,0,0,210),anchor=anchor,stroke_width=3*S,stroke_fill=(0,0,0,210))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6*S)))
    l=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(l).text((x,y),s,font=f,fill=(8,8,12,255),anchor=anchor,stroke_width=3*S,stroke_fill=(8,8,12,255)); img.alpha_composite(l)
    for dx,col in ((-D,(250,42,90,255)),(D,(44,216,250,255)),(0,(254,254,254,255))):
        l=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(l).text((x+dx*S,y),s,font=f,fill=col,anchor=anchor); img.alpha_composite(l)
    return ImageDraw.Draw(img).textbbox((x,y),s,font=f,anchor=anchor)

def giphy_row(img,x,y,num_size=30):
    bb=chroma(img,(x,y),"28M+",num_size)
    x2=bb[2]/S+12
    bb2=text(img,(x2,y+num_size*0.32),"views on",int(num_size*0.62),outline=2)
    gh=int(num_size*1.0*S); G=GL.resize((int(GL.width*gh/GL.height),gh),Image.LANCZOS)
    sh=Image.new("RGBA",img.size,(0,0,0,0)); blk=Image.new("RGBA",G.size,(0,0,0,200)); blk.putalpha(G.split()[3])
    gx,gy=int(bb2[2]+10*S),int(y*S+num_size*0.02*S)
    sh.paste(blk,(gx+2*S,gy+3*S),blk); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5*S)))
    img.alpha_composite(G,(gx,gy))

def sparkles(img,cx,cy,n=70,seed=5,spread=(420,260)):
    r=np.random.default_rng(seed); l=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(l)
    for _ in range(n):
        x=cx+r.normal(0,spread[0]*S*0.5); y=cy+r.normal(0,spread[1]*S*0.5); s=int(r.choice([1,1,2,2,3]))*S
        a=int(r.uniform(90,230)); d.rectangle((x,y,x+s,y+s),fill=(255,245,220,a))
        if s>=3*S: d.rectangle((x-s,y+s//3,x+2*s,y+2*s//3),fill=(255,245,220,a//2)); d.rectangle((x+s//3,y-s,x+2*s//3,y+2*s),fill=(255,245,220,a//2))
    img.alpha_composite(l)

def vignette(img,strength=0.45):
    a=np.array(img).astype(np.float32); h,w=a.shape[:2]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    v=1-strength*np.clip(((xx/w-0.62)/0.75)**2+((yy/h-0.55)/0.9)**2,0,1)
    a[...,:3]*=v[...,None]; return Image.fromarray(a.astype(np.uint8))

def rim(img,doorx,doory,k=0.18):
    """warm light from the open door over the whole scene (bloom)"""
    a=np.array(img).astype(np.float32); h,w=a.shape[:2]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    g=np.exp(-(((xx-doorx)/(520*S))**2+((yy-doory)/(380*S))**2))*k
    a[...,:3]=a[...,:3]+(np.array([255,232,190])-a[...,:3])*g[...,None]; return Image.fromarray(a.astype(np.uint8))

# ---------- A2: refined. door right, headline left, 28M row ----------
cxd=1090
img,sc,ox,oy=door_bg(cxd)
dy=int(oy+380*sc)
rays(img,cxd*S,int(oy+300*sc),0.13)
img=rim(img,cxd*S,dy,0.16).convert("RGBA")
sparkles(img,cxd*S,dy-40*S)
feet=474
img=cats(img,[(21,cxd-345),(4,cxd-250),(5,cxd-155),(8,cxd+155),(10,cxd+250),(7,cxd+345)],feet,0.68)
img=vignette(img,0.5).convert("RGBA")
lx=340; ty=148
h=logo(img,lx,ty,340)
text(img,(lx,ty+h+14),"THE DOOR IS OPEN.",52)
bb=text(img,(lx+2,ty+h+82),"MINT LIVE",22,fill=(255,214,10))
d=ImageDraw.Draw(img); sx=bb[2]+12*S; d.rectangle((sx,(ty+h+92)*S,sx+6*S,(ty+h+98)*S),fill=(255,214,10))
text(img,(sx/S+18,ty+h+82),"ONLY ON OPENSEA",22)
giphy_row(img,lx,ty+h+126,32)
save(img,"weirdcats_banner_x_mint_A2")

# ---------- B2: refined centre door ----------
cxd=750
img,sc,ox,oy=door_bg(cxd)
dy=int(oy+380*sc)
rays(img,cxd*S,int(oy+300*sc),0.2)
img=rim(img,cxd*S,dy,0.14).convert("RGBA")
sparkles(img,cxd*S,dy-40*S,90,spread=(600,300))
img=cats(img,[(3,cxd-575),(21,cxd-460),(4,cxd-345),(5,cxd-232),(8,cxd+232),(10,cxd+345),(7,cxd+460),(19,cxd+575)],feet,0.66)
img=vignette(img,0.35).convert("RGBA")
logo(img,345,150,270)
text(img,(1165,150),"THE DOOR",40,anchor="ma"); text(img,(1165,198),"IS OPEN.",40,anchor="ma")
text(img,(1165,254),"MINT LIVE ON OPENSEA",17,fill=(255,214,10),anchor="ma")
giphy_row(img,345,240,26)
save(img,"weirdcats_banner_x_mint_B2")

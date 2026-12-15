import numpy as np, random
from PIL import Image, ImageDraw
random.seed(7)
m=Image.open('/tmp/chk/median.png').convert('RGB')
W,H=m.size
im=m.copy(); d=ImageDraw.Draw(im)
# sky from y=600 to horizon 1010
Y0,HZ=590,1010
c0=np.array((232,152,91)); c1=np.array((236,202,102)); c2=np.array((244,222,140))
for y in range(Y0,HZ,10):
    t=(y-Y0)/(HZ-Y0)
    c=c0+(c1-c0)*min(1,t/0.45) if t<0.45 else c1+(c2-c1)*((t-0.45)/0.55)
    d.rectangle([0,y,W,y+10],fill=tuple(int(v) for v in c))
# restore clean cloud bits of median above y=640 except center-left smudge zone: keep median where y<600 only (already)
# hedge + pines
dark=(17,32,14); mid=(13,52,40); P=10
def pine(cx,base,h,col):
    w=h*0.42; tiers=5
    y=base-h
    for i in range(int(h//P)):
        frac=(i*P)/h
        tier=frac*tiers; loc=tier-int(tier)
        half=int((w*(0.25+0.75*frac))*(0.55+0.45*loc)/P)*P+P//2
        d.rectangle([cx-half,y+i*P,cx+half,y+i*P+P],fill=col)
for cx in range(-20,W+60,70):
    h=random.choice([150,190,230,280,330]) 
    if 380<cx<700: h=min(h,150)
    pine(cx+random.randint(-15,15),HZ,h,mid if random.random()<0.4 else dark)
d.rectangle([0,HZ-50,W,HZ],fill=dark)
for x in range(0,W,20):
    hh=random.choice([50,60,70]); d.rectangle([x,HZ-hh,x+20,HZ],fill=dark)
# grass
d.rectangle([0,HZ,W,1100],fill=(15,82,29)); d.rectangle([0,1100,W,1130],fill=(22,66,22)); d.rectangle([0,1130,W,1150],fill=(80,94,13))
# pole (redraw over sky/trees)
d.rectangle([516,560,564,940],fill=(16,23,46)); d.rectangle([516,560,526,940],fill=(0,2,21))
d.rectangle([492,740,588,1140],fill=(12,21,46)); d.rectangle([492,740,504,1140],fill=(0,2,21)); d.rectangle([480,1130,600,1160],fill=(0,2,21))
# floor
cols=[(163,108,72),(150,102,72),(140,90,58),(122,75,44),(156,112,79)]
y=1150; h=14.0
while y<H:
    hh=int(h); base=random.choice(cols)
    d.rectangle([0,y,W,y+hh],fill=base)
    x=random.randint(-200,0)
    while x<W:
        L=random.randint(140,420); c=random.choice(cols)
        d.rectangle([x,y,x+L,y+hh],fill=c); d.rectangle([x+L-4,y,x+L,y+hh],fill=(110,66,40))
        x+=L
    d.rectangle([0,y+hh-3,W,y+hh],fill=(110,66,40))
    y+=hh; h*=1.07
# court lines
ln=(226,216,222); T=10
def ell(cx,cy,rx,ry):
    for k in range(T): d.ellipse([cx-rx-k,cy-ry-k,cx+rx+k,cy+ry+k],outline=ln)
ell(540,1300,430,120); ell(540,1430,820,250)
d.rectangle([0,1466,W,1476],fill=ln); d.rectangle([0,1752,W,1764],fill=ln); d.rectangle([528,1420,552,H],fill=ln)
# pixelate middle+floor a bit for consistent pixel look
a=np.asarray(im).copy()
im=Image.fromarray(a)
im.save('/tmp/work/plate_raw.png')
d=ImageDraw.Draw(im)
d.rectangle([1010,520,W,600],fill=(232,152,91))
hsv=np.asarray(im.convert('HSV')).copy()
hmask=(hsv[...,0]>165)&(hsv[...,0]<240)&(hsv[...,1]>40)   # purple/magenta range (0-255 hue)
hsv[...,0][hmask]=152
hsv[...,1][hmask]=np.minimum(255,hsv[...,1][hmask]*1.15+10).astype('uint8')
im=Image.fromarray(hsv,'HSV').convert('RGB'); im.save('/tmp/work/plate.png')

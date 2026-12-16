import random
from PIL import Image, ImageDraw
random.seed(7)
W,H=270,480
im=Image.new('RGB',(W,H),(24,44,78)); d=ImageDraw.Draw(im)
FL=318  # floor line
# wallpaper stripes
for x in range(0,W,18):
    d.rectangle([x,0,x+8,FL],fill=(28,52,90))
for y in range(10,FL,22):
    for x in range(4,W,18):
        d.point((x,y),fill=(70,110,160)); d.point((x+9,y+11),fill=(70,110,160))
# wainscot
d.rectangle([0,FL-34,W,FL],fill=(214,206,190)); d.rectangle([0,FL-36,W,FL-33],fill=(240,234,220))
for x in range(0,W,30): d.rectangle([x+3,FL-28,x+26,FL-6],outline=(182,172,154))
d.rectangle([0,FL-3,W,FL],fill=(150,140,124))
# window (center-left)
wx0,wy0,wx1,wy1=22,70,112,190
d.rectangle([wx0-5,wy0-5,wx1+5,wy1+5],fill=(240,234,220)); d.rectangle([wx0-5,wy0-5,wx1+5,wy1+5],outline=(20,20,26))
d.rectangle([wx0,wy0,wx1,wy1],fill=(10,22,48))
for i in range(4): d.rectangle([wx0,wy1-26+i*3-random.randint(0,2),wx1,wy1],fill=(18+i*4,36+i*6,70+i*8))
# snowy hills + pines
sub=Image.new('RGB',(wx1-wx0+1,wy1-wy0+1)); sub.paste(im.crop((wx0,wy0,wx1+1,wy1+1))); sd=ImageDraw.Draw(sub)
sd.ellipse([-30,wy1-wy0-26,70,wy1-wy0+30],fill=(214,228,244)); sd.ellipse([30,wy1-wy0-18,wx1-wx0+40,wy1-wy0+30],fill=(232,240,250)); im.paste(sub,(wx0,wy0))
for px in (40,58,92):
    for k in range(4): d.polygon([(px,wy1-52+k*8),(px-5-k*2,wy1-40+k*8),(px+5+k*2,wy1-40+k*8)],fill=(22,70,58))
d.ellipse([86,82,100,96],fill=(250,246,214))
for _ in range(60):
    d.point((random.randint(wx0+1,wx1-1),random.randint(wy0+1,wy1-1)),fill=(240,246,255))
d.rectangle([wx0,(wy0+wy1)//2-1,wx1,(wy0+wy1)//2+1],fill=(240,234,220)); d.rectangle([(wx0+wx1)//2-1,wy0,(wx0+wx1)//2+1,wy1],fill=(240,234,220))
d.rectangle([wx0-9,wy1+5,wx1+9,wy1+10],fill=(240,234,220)); d.rectangle([wx0-9,wy1+5,wx1+9,wy1+10],outline=(20,20,26))
for x in range(wx0-8,wx1+8,3): d.point((x,wy1+4),fill=(250,250,255))
# string lights across top
cols=[(240,60,60),(250,200,60),(70,200,110),(80,170,250)]
import math
for x in range(0,W,2):
    y=34+int(10*math.sin(x/270*math.pi*3)**2); d.point((x,y),fill=(16,20,30))
for i,x in enumerate(range(6,W,14)):
    y=35+int(10*math.sin(x/270*math.pi*3)**2); c=cols[i%4]
    d.rectangle([x-1,y+1,x+1,y+4],fill=c); d.point((x,y+2),fill=(255,255,240)); d.rectangle([x-1,y,x+1,y],fill=(16,20,30))
# fireplace (right)
fx0,fx1=150,262; fy0=196
d.rectangle([fx0,fy0,fx1,FL],fill=(150,62,50)); 
for y in range(fy0,FL,8):
    off=0 if (y//8)%2 else 8
    d.line([fx0,y,fx1,y],fill=(96,36,32))
    for x in range(fx0+off,fx1,16): d.line([x,y,x,y+8],fill=(96,36,32))
d.rectangle([fx0-6,fy0-10,fx1+6,fy0],fill=(240,234,220)); d.rectangle([fx0-6,fy0-10,fx1+6,fy0],outline=(20,20,26))
d.rectangle([fx0+22,fy0+34,fx1-22,FL],fill=(14,14,20)); d.rectangle([fx0+22,fy0+34,fx1-22,FL],outline=(20,20,26))
# fire
for (cx,h,c) in ((196,44,(230,80,30)),(212,54,(240,110,30)),(204,36,(250,190,50)),(214,26,(255,236,150))):
    d.polygon([(cx-12,FL-2),(cx-6,FL-h//2),(cx,FL-h),(cx+7,FL-h//2),(cx+12,FL-2)],fill=c)
d.rectangle([186,FL-6,232,FL-2],fill=(70,40,24))
# stockings
for i,x in enumerate((162,184,228,250)):
    c=[(220,50,50),(60,170,100),(220,50,50),(60,170,100)][i]
    d.rectangle([x-4,fy0+1,x+4,fy0+5],fill=(250,250,250)); d.rectangle([x-3,fy0+6,x+3,fy0+18],fill=c); d.rectangle([x-3,fy0+15,x+8,fy0+20],fill=c)
    d.rectangle([x-4,fy0+1,x+4,fy0+5],outline=(20,20,26))
# garland + candles on mantel
for x in range(fx0-4,fx1+4,6):
    d.ellipse([x-4,fy0-18,x+5,fy0-9],fill=(26,96,66))
    if (x//6)%3==0: d.point((x,fy0-13),fill=(240,60,60))
# wreath above fireplace
cx,cy=206,130
d.ellipse([cx-26,cy-26,cx+26,cy+26],fill=(26,96,66)); d.ellipse([cx-26,cy-26,cx+26,cy+26],outline=(12,40,30)); d.ellipse([cx-13,cy-13,cx+13,cy+13],fill=(28,52,90))
for a in range(0,360,40):
    x=cx+int(20*math.cos(math.radians(a))); y=cy+int(20*math.sin(math.radians(a))); d.rectangle([x-1,y-1,x+1,y+1],fill=(240,60,60))
d.polygon([(cx-9,cy+14),(cx,cy+20),(cx-9,cy+27)],fill=(220,50,50)); d.polygon([(cx+9,cy+14),(cx,cy+20),(cx+9,cy+27)],fill=(220,50,50))
# floor planks
d.rectangle([0,FL,W,H],fill=(150,98,58))
y=FL; k=0
while y<H:
    hgt=10+k*3; d.line([0,y,W,y],fill=(104,62,36))
    off=(k*37)%60
    for x in range(-off,W,60+k*8): d.line([x,y,x,y+hgt],fill=(104,62,36))
    for x in range(0,W,7):
        if random.random()<0.3: d.point((x,y+random.randint(2,max(3,hgt-2))),fill=(170,116,72))
    y+=hgt; k+=1
# rug
d.ellipse([20,352,250,452],fill=(178,40,44)); d.ellipse([20,352,250,452],outline=(20,20,26)); d.ellipse([34,360,236,444],outline=(240,226,200)); d.ellipse([52,370,218,434],fill=(196,52,52))
# tree far left behind (partially offscreen) small
tx=18
for k in range(6):
    w=14+k*9; y0=214+k*18
    d.polygon([(tx,y0-16),(tx-w,y0+18),(tx+w,y0+18)],fill=(20,104,70)); d.line([(tx-w,y0+18),(tx+w,y0+18)],fill=(12,60,44))
d.rectangle([tx-5,330,tx+5,344],fill=(90,54,30))
for _ in range(26):
    x=random.randint(0,70); y=random.randint(214,326)
    if im.getpixel((x,y))==(20,104,70): d.rectangle([x,y,x+2,y+2],fill=random.choice(cols)); 
d.polygon([(tx,186),(tx-6,200),(tx+6,200)],fill=(250,210,60)); d.polygon([(tx,206),(tx-6,192),(tx+6,192)],fill=(250,210,60))
# gifts
for (x,y,w,h,c,r) in ((40,322,30,24,(60,130,220),(250,220,80)),(66,332,22,18,(220,50,50),(250,250,250)),(232,330,26,22,(60,170,100),(220,50,50))):
    d.rectangle([x,y,x+w,y+h],fill=c); d.rectangle([x,y,x+w,y+h],outline=(20,20,26)); d.rectangle([x+w//2-2,y,x+w//2+2,y+h],fill=r); d.rectangle([x,y+h//2-1,x+w,y+h//2+1],fill=r)
im=im.resize((1080,1920),Image.NEAREST); im.save('xplate.png'); im.resize((405,720)).save('xplate_s.jpg')

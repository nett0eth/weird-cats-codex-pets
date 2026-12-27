import sys, math, random, os, json
sys.path.insert(0,'/root/th')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import caption_v2_ext as C
W=H=1024; FPS=15
cfg=json.load(open(sys.argv[1]))
logo=Image.open('/root/th/weird-cats-logo-2026.png').convert('RGBA').resize((200,66),Image.LANCZOS)
COL=tuple(cfg['col']); title=cfg['title']; base=cfg['dir']
def smooth(t): t=min(max(t,0),1); return t*t*(3-2*t)
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def cap(im,text,unit,top,col):
    while True:
        try: w,k,h=C.caption_masks(text,unit,(W,H),top=top); break
        except ValueError: unit-=1
    im.paste((0,0,0),(0,0),h); im.paste((0,0,0),(0,0),k); im.paste(col,(0,0),w)
frames=[]; R=random.Random(3)
parts=[(R.uniform(0,W),R.uniform(0,H),R.choice([4,6,8]),R.uniform(.5,1.6),R.uniform(0,6.28)) for _ in range(70)]
for si,sh in enumerate(cfg['shots']):
    kf=Image.open(f"{base}/{sh['kf']}").convert('RGB').resize((W,H),Image.LANCZOS)
    n=sh['n']; (x0,y0,z0),(x1,y1,z1)=sh['cam']
    for i in range(n):
        p=i/(n-1); e=ease(p) if sh.get('ease')=='out' else smooth(p)
        cx=x0+(x1-x0)*e; cy=y0+(y1-y0)*e; z=z0+(z1-z0)*e
        shake=0
        if i<sh.get('shake',0): shake=(sh['shake']-i)*3
        cx+=shake*math.sin(i*2.9); cy+=shake*math.cos(i*3.7)
        bx=min(max(cx-z/2,0),W-z); by=min(max(cy-z/2,0),H-z)
        im=kf.crop((int(bx),int(by),int(bx+z),int(by+z))).resize((W,H),Image.BILINEAR).convert('RGBA')
        kk=W/z
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        f=len(frames)
        # drifting particles (kind per shot)
        kind=sh.get('fx','up')
        for (px,py,s,sp,ph) in parts:
            if kind=='up': x=px+8*math.sin(f/7+ph); y=(py-f*sp*6)%H; a=170
            elif kind=='down': x=(px+f*sp*2)%W; y=(py+f*sp*7)%H; a=200
            elif kind=='rain': x=(px-f*sp*4)%W; y=(py+f*sp*30)%H; d.line([(x,y),(x-6,y+26)],fill=(*COL,140),width=3); continue
            else: x=(px+f*sp*3)%W; y=(py-f*sp*3)%H; a=160
            d.rectangle((x,y,x+s-1,y+s-1),fill=(*COL,a))
        # beam pulse
        if sh.get('beam'):
            bxc=(sh['beam'][0]-bx)*kk; bw=sh['beam'][1]*kk*(0.9+0.15*math.sin(f/2))
            b=Image.new('RGBA',(W//4,H//4),(0,0,0,0)); bd=ImageDraw.Draw(b)
            al=int(55+30*math.sin(f/3)+(80 if i<5 else 0))
            bot=(sh['beam'][2]-by)*kk/4 if len(sh['beam'])>2 else H/4*0.8
            bd.rectangle(((bxc-bw/2)/4,0,(bxc+bw/2)/4,bot),fill=(*COL,al))
            b=b.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR); im.alpha_composite(b)
        # burst
        if sh.get('burst') and i<20:
            k=i; ccx=(sh['burst'][0]-bx)*kk; ccy=(sh['burst'][1]-by)*kk; rr=random.Random(si*11)
            for _ in range(80):
                a3=rr.uniform(0,6.28); v=rr.uniform(14,46); s3=rr.choice([6,8,10])
                x=ccx+math.cos(a3)*v*k; y=ccy+math.sin(a3)*v*k*0.7+k*k*0.5
                d.rectangle((x,y,x+s3,y+s3),fill=(240,255,255,int(255*(1-k/20))))
        # shadow pass (whale etc)
        if sh.get('shadow'):
            sp_=(i/n)
            sx=-600+sp_*(W+900)
            sm=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(sm).ellipse(((sx)/8,0,(sx+700)/8,60),fill=90)
            sm=sm.filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)
            sha=Image.new('RGBA',(W,H),(0,8,16,0)); sha.putalpha(sm); im.alpha_composite(sha)
        im.alpha_composite(lay)
        # flash on cut
        fl=sh.get('flash',0)
        if i<fl: im.alpha_composite(Image.new('RGBA',(W,H),(230,255,255,int(200*(1-i/fl)))))
        if si==0 and i<10: im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*(1-i/10)))))
        if sh.get('title') and i>=sh['title']:
            k=i-sh['title']; u=[15,12,10][k] if k<3 else 9
            cap(im,title,u,max(96,150-u*5),COL)
        im.alpha_composite(logo,(24,18))
        frames.append(im.convert('RGB'))
out=cfg['out']; os.makedirs(out+'/f',exist_ok=True)
for i,x in enumerate(frames): x.save(f'{out}/f/{i:03d}.png')
print(len(frames))

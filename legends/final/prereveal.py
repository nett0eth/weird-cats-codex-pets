import sys, math, random, subprocess, os
sys.path.insert(0,'/root/th')
from PIL import Image, ImageDraw
import legend as LG
W=H=1024; N=60; GOLD=(255,214,90)
src=Image.open('/root/th/gpt/throne.png').convert('RGB')
os.makedirs('/tmp/pr',exist_ok=True)
for f in range(N):
    z=820*(1-0.03*(0.5-0.5*math.cos(2*math.pi*f/N))); cx,cy=596,640
    x0=cx-z/2; y0=cy-z/2
    im=src.crop((int(x0),int(y0),int(x0+z),int(y0+z))).resize((W,H),Image.BICUBIC).convert('RGBA')
    d=ImageDraw.Draw(im); r=random.Random(3)
    for q in range(40):
        ax=r.randint(0,W); ay=r.randint(0,H); sp=r.choice([1,2])
        y=(ay-f*H*sp//N)%H
        if (q+f//4)%4: d.rectangle((ax,y,ax+5,y+5),fill=GOLD)
    k=W/z; px=(596-x0)*k; py=(700-y0)*k
    if (f//10)%2==0: LG.cap(im,'?',16,int(py-90),col=GOLD,cx=int(px))
    LG.cap(im,'WEIRD LEGENDS',10,110,col=GOLD)
    LG.cap(im,'SPECIAL EDITION',6,900); LG.cap(im,'REVEAL SOON',5,960,col=GOLD)
    im.alpha_composite(LG.logo,(26,20))
    im.convert('RGB').save(f'/tmp/pr/{f:03d}.png')
    if f==0: im.convert('RGB').save('/root/th/out/legends/pre-reveal.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i','/tmp/pr/%03d.png','-vf','scale=720:720:flags=lanczos,split[a][b];[a]palettegen=max_colors=200:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle','-loop','0','/root/th/out/legends/weird-legends-pre-reveal.gif'])

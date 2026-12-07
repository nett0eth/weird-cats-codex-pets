import sys, math, random, subprocess, os
sys.path.insert(0,'/root/th')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import legend as LG
W=H=1024; GOLD=(255,214,90); RV=LG.RV
def sil(tok,col,size=500,pose=0):
    strip=Image.open(f'{RV}/strips/{tok}.png').convert('RGBA')
    c=strip.crop((pose*200,0,pose*200+200,200)).resize((size,size),Image.NEAREST)
    a=np.array(c)[:,:,3]>40
    a=ndi.binary_fill_holes(a)
    rim=ndi.binary_dilation(a,iterations=5)&~a
    out=Image.new('RGBA',(size,size),(0,0,0,0))
    gm=Image.fromarray((ndi.binary_dilation(a,iterations=12)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(24))
    gl=Image.new('RGBA',(size,size),(*col,0)); gl.putalpha(gm.point(lambda v:int(v*.7))); out.alpha_composite(gl)
    r=Image.new('RGBA',(size,size),(*col,0)); r.putalpha(Image.fromarray((rim*255).astype('uint8'))); out.alpha_composite(r)
    b=Image.new('RGBA',(size,size),(6,6,10,0)); b.putalpha(Image.fromarray((a*255).astype('uint8'))); out.alpha_composite(b)
    return out
def scene_frame(n,t,zoom=0.05):
    scene,title,tok,holder,cx,by,crop,col,kind=LG.L[n]
    src=SRC[n]; cy=by-crop*0.30 if scene!='launch' else by+crop*0.18
    z=crop*(1-zoom*t)
    x0=min(max(cx-z/2,0),1254-z); y0=min(max(cy-z/2,0),1254-z)
    im=src.crop((int(x0),int(y0),int(x0+z),int(y0+z))).resize((W,H),Image.BICUBIC).convert('RGBA')
    kk=W/z; return im,(cx-x0)*kk,(by-y0)*kk,kk
SRC={n:Image.open(f'/root/th/gpt/{LG.L[n][0]}.png').convert('RGB') for n in LG.L}
def save(frames,name):
    d=f'/tmp/{name}'; os.makedirs(d,exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    for i,x in enumerate(frames): x.save(f'{d}/{i:03d}.png')
    out=f'/root/th/out/legends/{name}'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',f'{d}/%03d.png','-vf','scale=720:720:flags=lanczos,split[a][b];[a]palettegen=max_colors=220:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle','-loop','0',out+'.gif'])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',f'{d}/%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',out+'.mp4'])
    print(out, os.path.getsize(out+'.gif'))
# Option 1: seven scenes
fr=[]; PER=13
for n in range(1,8):
    scene,title,tok,holder,cx,by,crop,col,kind=LG.L[n]
    S=sil(tok,col)
    for f in range(PER):
        t=f/(PER-1); im,px,py,kk=scene_frame(n,t)
        s=S.resize((int(500*kk*crop/crop*1.0*(crop/1024)*1024/crop),)*2,Image.NEAREST) if False else S
        ox=int(px-250); oy=int(py-500*0.99)
        im.paste(s,(ox,oy),s)
        LG.cap(im,'WEIRD LEGENDS',9,96,col=GOLD)
        LG.cap(im,title,8,850,col=col)
        LG.cap(im,'%d/7  REVEAL SOON'%n,5,950)
        im.alpha_composite(LG.logo,(26,20))
        if f==0: im=Image.blend(im,Image.new('RGBA',im.size,(255,255,255,255)),.75)
        elif f==1: im=Image.blend(im,Image.new('RGBA',im.size,(255,255,255,255)),.3)
        fr.append(im.convert('RGB'))
fr[5].save('/tmp/o1a.png'); fr[PER*2+5].save('/tmp/o1b.png'); fr[PER*3+5].save('/tmp/o1c.png')
save(fr,'weird-legends-pre-reveal-scenes')
# Option 2: who sits on the throne
fr=[]; N=84; S={n:sil(LG.L[n][2],(255,225,120)) for n in LG.L}
for f in range(N):
    im,px,py,kk=scene_frame(1,0.5-0.5*math.cos(2*math.pi*f/N),zoom=0.04)
    n=(f//6)%7+1; s=S[n]
    im.paste(s,(int(px-250),int(py-495)),s)
    d=ImageDraw.Draw(im); r=random.Random(3)
    for q in range(40):
        ax=r.randint(0,W); ay=r.randint(0,H); sp=r.choice([1,2]); y=(ay-f*H*sp//N)%H
        if (q+f//4)%4: d.rectangle((ax,y,ax+5,y+5),fill=GOLD)
    LG.cap(im,'WEIRD LEGENDS',9,96,col=GOLD)
    LG.cap(im,'7 LEGENDS  7 SCENES',6,870)
    LG.cap(im,'1/1  REVEAL SOON',5,950,col=GOLD)
    im.alpha_composite(LG.logo,(26,20))
    if f%6==0: im=Image.blend(im,Image.new('RGBA',im.size,(255,240,180,255)),.35)
    fr.append(im.convert('RGB'))
fr[3].save('/tmp/o2a.png')
save(fr,'weird-legends-pre-reveal-throne-v2')

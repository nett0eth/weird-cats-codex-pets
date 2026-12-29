import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1920,1080,30
F='/home/user/assets/PressStart2P-Regular.ttf'
def txt(s,size,color=(255,255,255),stroke=None,accent=None):
    stroke=stroke or max(4,size//9)
    f=ImageFont.truetype(F,size)
    # support accent segments: list of (text,color)
    segs=accent or [(s,color)]
    tw=sum(f.getbbox(t)[2] for t,_ in segs)
    pad=stroke+40
    im=Image.new('RGBA',(tw+2*pad,size+2*pad),(0,0,0,0))
    halo=Image.new('RGBA',im.size,(0,0,0,0)); dh=ImageDraw.Draw(halo)
    d=ImageDraw.Draw(im); x=pad
    for t,c in segs:
        dh.text((x,pad),t,font=f,fill=(0,0,0,220),stroke_width=stroke+8,stroke_fill=(0,0,0,220))
        d.text((x,pad),t,font=f,fill=c,stroke_width=stroke,stroke_fill=(0,0,0,255))
        x+=f.getbbox(t)[2]
    halo=halo.filter(ImageFilter.GaussianBlur(14))
    halo.alpha_composite(im); return halo
Y=(255,214,10)
logo=Image.open('/home/user/assets/logomk.png').convert('RGBA')
wm=logo.resize((330,int(300*logo.height/logo.width)),Image.LANCZOS)
big=logo.resize((900,int(900*logo.height/logo.width)),Image.LANCZOS)
# events: (start,end,img,cx,cy,slam)
E=[]
E.append((0.25,2.0,txt('2026.',150),W/2,H/2,True))
E.append((2.05,4.0,txt('WHAT A WEIRD YEAR.',64),W/2,H/2,True))
ch=[('IT STARTED WITH A ROOM.','OCT'),('THEN CAME THE WEIRDLIST.','OCT-NOV'),('WE PLAYED.','NOV'),('WE MADE MEMES.','NOV-DEC'),
    ('THE DOOR OPENED.','DEC 3'),('THEY LOOKED BACK.','DEC 10'),('THE FAMILY GREW.','DEC'),(None,'ALL YEAR')]
for i,(t,tag) in enumerate(ch):
    s=4+4*i
    if t: img=txt(t,60)
    else: img=txt('',60,accent=[('41M+ ',Y),('VIEWS ON GIPHY.',(255,255,255))])
    E.append((s+0.02,s+(0.98 if s==20 else 2.2),img,W/2,150,True))
    E.append((s,s+4,txt(tag,34,color=Y),W-40,70,False,'right'))
E.append((36.3,39.9,txt('AND YOU STAYED.',72),W/2,200,True))
E.append((40.0,46,big,W/2,430,True))
E.append((41.0,46,txt('SEE YOU IN 2027.',60),W/2,640,True))
E.append((42.0,46,txt('STAY WEIRD.',60,color=Y),W/2,750,True))
E.append((43.0,46,txt('weirdcats.xyz',30),W/2,880,False))
def ease(x): return 1-(1-x)**3
p=subprocess.Popen(['ffmpeg','-v','error','-i','/home/user/work/base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/home/user/work/music.wav',
  '-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','/home/user/work/full.mp4'],stdin=subprocess.PIPE)
n=0
while True:
    raw=p.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t=n/FPS; fr=Image.frombytes('RGB',(W,H),raw).convert('RGBA')
    if 4<=t<40:
        # top gradient for legibility
        if not hasattr(over,'grad') if False else True:
            pass
        fr.alpha_composite(GR) if 'GR' in globals() else None
        fr.alpha_composite(BL) if 'BL' in globals() else None
        fr.alpha_composite(wm,(36,30))
    for ev in E:
        s,e,img,cx,cy,slam=ev[:6]; al='right' if len(ev)>6 else 'c'
        if not(s<=t<e): continue
        dt=t-s; a=1.0
        if dt<0.08 and not slam: a=dt/0.08
        if e-t<0.12 and e<46: a=min(a,(e-t)/0.12)
        sc=1.0; ox=oy=0
        if slam and dt<0.18: sc=1.45-0.45*ease(dt/0.18)
        if slam and 0.18<=dt<0.4:
            k=int(dt*FPS); ox=(k*7%5-2)*3; oy=(k*3%5-2)*3
        im=img
        if sc!=1.0: im=img.resize((int(img.width*sc),int(img.height*sc)),Image.BILINEAR)
        if a<1: 
            im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
        x=int(cx-im.width if al=='right' else cx-im.width/2)+ox; y=int(cy-im.height/2)+oy
        fr.alpha_composite(im,(max(-im.width,x),y)) if x>=0 and y>=0 else fr.paste(im,(x,y),im)
    if t>=45.0:
        k=1-(t-45.0)/1.0; arr=(np.asarray(fr.convert('RGB')).astype(np.float32)*max(k,0)).astype(np.uint8); fr=Image.fromarray(arr).convert('RGBA')
    o.stdin.write(fr.convert('RGB').tobytes()); n+=1
    if n==1:
        g=np.zeros((H,W,4),np.uint8); a=np.clip(1-np.arange(H)/300,0,1)**1.5*150; g[...,3]=a[:,None].astype(np.uint8); GR=Image.fromarray(g,'RGBA')
        b=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-210)/330.)**2+((yy-55)/115.)**2); b[...,0:3]=12; b[...,3]=(np.clip(1.6-d*1.1,0,1)*250).astype(np.uint8); BL=Image.fromarray(b,'RGBA')
o.stdin.close(); o.wait(); print('frames',n)

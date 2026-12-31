import subprocess,sys,numpy as np, soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/user/w2'); from plan import timeline,B0,BT
W,H,FPS=1920,1080,30
F='/home/user/assets/PressStart2P-Regular.ttf'
def txt(s,size,color=(255,255,255),segs=None):
    stroke=max(4,size//9); f=ImageFont.truetype(F,size); segs=segs or [(s,color)]
    tw=sum(f.getbbox(t)[2] for t,_ in segs); pad=stroke+50
    im=Image.new('RGBA',(tw+2*pad,size+2*pad),(0,0,0,0)); halo=im.copy()
    d=ImageDraw.Draw(im); dh=ImageDraw.Draw(halo); x=pad
    for t,c in segs:
        dh.text((x,pad),t,font=f,fill=c+(110,),stroke_width=stroke+6,stroke_fill=c+(110,))
        d.text((x,pad),t,font=f,fill=c,stroke_width=stroke,stroke_fill=(0,0,0,255)); x+=f.getbbox(t)[2]
    halo=halo.filter(ImageFilter.GaussianBlur(22)); halo.alpha_composite(im); return halo
Y=(255,214,10); WH=(255,255,255)
logo=Image.open('/home/user/assets/logomk.png').convert('RGBA')
wm=logo.resize((300,int(300*logo.height/logo.width)),Image.LANCZOS)
big=logo.resize((900,int(900*logo.height/logo.width)),Image.LANCZOS)
T=timeline(); E=[]; CLIPS=[]; impacts=[]
for k,s,a,t0,t1,fade in T:
    if k=='clip': CLIPS.append((t0,t1))
    elif k=='card':
        if s=='2026.': img=txt(s,170,Y)
        elif s.startswith('41M+'): img=txt('',64,segs=[('41M+ ',Y),('VIEWS ON GIPHY.',WH)])
        else: img=txt(s,64 if len(s)<20 else 56)
        soft = fade or s.startswith('THANK')
        E.append((t0,t1,img,W/2,H/2,'soft' if soft else 'slam'))
        if not soft: impacts.append(t0)
    elif k=='end':
        E.append((t0,t1,big,W/2,420,'slam')); impacts.append(t0)
        E.append((t0+0.9,t1,txt('SEE YOU IN 2027.',60),W/2,640,'soft'))
        E.append((t0+1.7,t1,txt('STAY WEIRD.',60,Y),W/2,750,'slam'))
        E.append((t0+2.4,t1,txt('weirdcats.xyz',30),W/2,870,'soft'))
TEND=T[-1][4]; NF=round(TEND*30)
FLASH=[B0+16*BT,B0+40*BT]
def ease(x): return 1-(1-x)**3
g=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[0:H,0:W]; dd=np.sqrt(((xx-200)/320.)**2+((yy-50)/105.)**2)
g[...,0:3]=12; g[...,3]=(np.clip(1.5-dd*1.1,0,1)*215).astype(np.uint8); BL=Image.fromarray(g,'RGBA')
p=subprocess.Popen(['ffmpeg','-v','error','-i','/home/user/w2/base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/home/user/w2/audio.wav',
  '-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','/home/user/w2/full.mp4'],stdin=subprocess.PIPE)
# audio
mus,sr=sf.read('/home/user/w2/m2.mp3') if False else (None,None)
n=0
while True:
    raw=p.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t=n/FPS; fr=Image.frombytes('RGB',(W,H),raw).convert('RGBA')
    if any(a<=t<b for a,b in CLIPS) and t>=B0:
        fr.alpha_composite(BL); fr.alpha_composite(wm,(36,30))
    for s,e,img,cx,cy,mode in E:
        if not(s<=t<e): continue
        dt=t-s; a=1.0; sc=1.0; ox=oy=0
        if mode=='soft':
            a=min(1,dt/0.35); 
            if e<TEND-0.01: a=min(a,(e-t)/0.3)
            sc=1.0+0.03*(dt/(e-s))
        else:
            if dt<0.16: sc=1.5-0.5*ease(dt/0.16)
            elif dt<0.4: k=int(dt*FPS); ox=(k*7%5-2)*4; oy=(k*3%5-2)*4
            sc*=1.0+0.02*dt
            if e<TEND-0.01 and e-t<0.08: a=(e-t)/0.08
        a=max(0,min(1,a)); im=img
        if sc!=1.0: im=img.resize((int(img.width*sc),int(img.height*sc)),Image.BILINEAR)
        if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
        x=int(cx-im.width/2)+ox; y=int(cy-im.height/2)+oy
        lay=Image.new('RGBA',(W,H)); lay.paste(im,(x,y)); fr.alpha_composite(lay)
    arr=None
    for fl in FLASH:
        if fl<=t<fl+0.2:
            k=1-(t-fl)/0.2; arr=np.asarray(fr.convert('RGB')).astype(np.float32); arr=arr+(255-arr)*0.85*k
            fr=Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    if t>=TEND-1.2:
        k=max(0,(TEND-t)/1.2); fr=Image.fromarray((np.asarray(fr.convert('RGB')).astype(np.float32)*k).astype(np.uint8)).convert('RGBA')
    o.stdin.write(fr.convert('RGB').tobytes()); n+=1
o.stdin.close(); o.wait(); print('frames',n,NF)

import sys, math, random, os, subprocess
sys.path.insert(0,'/root/th')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import caption_v2_ext as C
C.G.update({'/':['....##','...##.','...##.','..##..','.##...','.##...','##....']})
W=H=1024; FPS=15; N=120; TOK=265
src=Image.open('/root/th/gpt/abyss.png').convert('RGB')
logo=Image.open('/root/th/weird-cats-logo-2026.png').convert('RGBA').resize((200,66),Image.LANCZOS)
strip=Image.open(f'/root/rv/reveal-1011/strips/{TOK}.png').convert('RGBA')
cells=[strip.crop((i*200,0,i*200+200,200)) for i in range(9)]
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def smooth(t): t=min(max(t,0),1); return t*t*(3-2*t)
COL=(140,240,255)
PX,PY=634,816   # pedestal top (scene coords)
T_LAND=40; T_FLARE=54; T_TITLE=84
glow_cache={}
def glow_for(idx,size):
    k=(idx,size)
    if k not in glow_cache:
        c=cells[idx].resize((size//4,size//4),Image.BICUBIC)
        a=np.array(c)[:,:,3]>40
        g=Image.fromarray((ndi.binary_dilation(a,iterations=6)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)).resize((size,size),Image.BILINEAR)
        glow_cache[k]=g
    return glow_cache[k]
def cap(im,text,unit,top,col=(255,255,255)):
    w,k,h=C.caption_masks(text,unit,(W,H),top=top)
    im.paste((0,0,0),(0,0),h); im.paste((0,0,0),(0,0),k); im.paste(col,(0,0),w)
R=random.Random(7)
bubbles=[(R.uniform(-60,60),R.uniform(0,1),R.choice([4,6,8]),R.uniform(.6,1.4)) for _ in range(40)]
fish=[(R.uniform(0,6.28),R.uniform(.8,1.25),R.choice([-1,1]),R.uniform(.7,1.3)) for _ in range(26)]
dust=[(R.uniform(-1,1),R.uniform(.2,1),R.choice([4,6])) for _ in range(60)]
specks=[(R.randint(0,W),R.randint(0,H),R.choice([1,2]),R.choice([3,4,6])) for _ in range(50)]
# head pose sequence
def pose(f):
    if f<T_LAND: return 1            # looking up while sinking
    if f<T_LAND+6: return 5          # looks down at landing
    if f<T_FLARE: return 0
    if f<T_FLARE+8: return 0
    seq=[7]*5+[8]*3+[1]*3+[2]*3+[3]*5+[0]*40
    return seq[min(f-T_FLARE-8,len(seq)-1)]
frames=[]
for f in range(N):
    t=f/FPS
    # camera
    a=smooth(f/T_LAND)
    z=900-180*a; cy=430+250*a; cx=627+7*a
    if f>=T_FLARE: z-=170*ease((f-T_FLARE)/14)      # punch in on flare
    if f>=T_TITLE: z+=40*smooth((f-T_TITLE)/30)     # slow breathe out
    sh=0
    if T_LAND<=f<T_LAND+7: sh=(7-(f-T_LAND))*2.2
    if T_FLARE<=f<T_FLARE+6: sh=max(sh,(6-(f-T_FLARE))*2.5)
    if T_TITLE<=f<T_TITLE+5: sh=max(sh,(5-(f-T_TITLE))*2.2)
    sx=sh*math.sin(f*2.7); sy=sh*math.cos(f*3.3)
    x0=min(max(cx-z/2+sx,0),1254-z); y0=min(max(cy-z/2+sy,0),1254-z)
    im=src.crop((int(x0),int(y0),int(x0+z),int(y0+z))).resize((W,H),Image.BILINEAR).convert('RGBA')
    kk=W/z
    dk=0.45+0.55*smooth((f-20)/22)
    if T_FLARE-8<=f<T_FLARE: dk=1.0-0.55*smooth((f-T_FLARE+8)/8)
    if f>=T_FLARE: dk=0.45+0.2*smooth((f-T_FLARE)/12)
    arr=np.asarray(im.convert('RGB'),dtype=np.uint16)
    arr=(arr*np.array([dk*0.85,dk*0.95,dk],dtype=np.float32)).clip(0,255).astype(np.uint8) if dk<1 else arr.astype(np.uint8)
    im=Image.fromarray(arr).convert('RGBA')
    rays=Image.new('RGBA',(W,H),(0,0,0,0)); rd=ImageDraw.Draw(rays)
    for q in range(5):
        xx=int((q*230+f*6)%1400)-200
        rd.polygon([(xx,0),(xx+70,0),(xx+260,H),(xx+150,H)],fill=(190,250,255,26))
    im.alpha_composite(rays)
    # darken during descent, brighten at flare
    d=ImageDraw.Draw(im)
    for (sx_,sy_,sp,s) in specks:
        y=(sy_-f*sp*2)%H; x=sx_+int(6*math.sin(f/9+sx_))
        d.rectangle((x,y,x+s-1,y+s-1),fill=(170,235,255,150))
    # cat position (scene coords)
    if f<T_LAND: by=120+(PY-120)*ease(f/T_LAND*1.0)**1.2 ; bx=PX+18*math.sin(f/6)*(1-f/T_LAND)
    else:
        bob=int(4*math.sin((f-T_LAND)/5)) if f>T_LAND+8 else 0
        by=PY+bob*0; bx=PX
    size=int(500*kk/(1024/720))
    idx=pose(f)
    c=cells[idx].resize((size,size),Image.NEAREST)
    ox=int((bx-x0)*kk-size/2); oy=int((by-y0)*kk-size*0.99)
    if f>=T_LAND and f<T_LAND+4: oy+= [6,10,5,2][f-T_LAND]   # squash-ish settle
    # glow
    pulse=0.45+0.15*math.sin(f/3)
    if f>=T_FLARE: pulse=0.6+0.4*max(0,1-(f-T_FLARE)/10)+0.12*math.sin(f/2.5)
    gm=glow_for(idx,size).point(lambda v:int(min(255,v*pulse*2.2)))
    gl=Image.new('RGBA',(size,size),(*COL,0)); gl.putalpha(gm)
    lay=Image.new('RGBA',(W,H),(0,0,0,0))
    lay.paste(gl,(ox,oy),gl)
    # shockwave ring
    if f>=T_FLARE and f<T_FLARE+16:
        r=int((f-T_FLARE)*55); al=int(220*(1-(f-T_FLARE)/16))
        ccx=ox+size//2; ccy=oy+size//2
        ImageDraw.Draw(lay).ellipse((ccx-r,ccy-r*0.6,ccx+r,ccy+r*0.6),outline=(*COL,al),width=10)
    if f>=T_FLARE:
        k2=f-T_FLARE; ccx=ox+size//2
        wbeam=int(size*0.55*(1.25 if k2<4 else 1)*(0.85+0.15*math.sin(f/2)))
        al=int(150 if k2<6 else 95+25*math.sin(f/3))
        beam=Image.new('RGBA',(W,H),(0,0,0,0)); bd=ImageDraw.Draw(beam)
        top=oy+size*0.6-min(1,k2/5)*(oy+size)
        bd.rectangle((ccx-wbeam//2,top,ccx+wbeam//2,oy+size*0.6),fill=(170,250,255,al))
        bd.rectangle((ccx-wbeam//5,top,ccx+wbeam//5,oy+size*0.6),fill=(240,255,255,min(255,al+70)))
        beam=beam.resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W,H),Image.BILINEAR)
        lay.alpha_composite(beam)
        if k2<20:
            rr3=random.Random(99); bd2=ImageDraw.Draw(lay)
            for _ in range(70):
                a3=rr3.uniform(0,6.28); v3=rr3.uniform(18,48); s3=rr3.choice([6,8,10])
                x=ccx+math.cos(a3)*v3*k2; y=oy+size*0.5+math.sin(a3)*v3*k2*0.8+k2*k2*0.6
                bd2.rectangle((x,y,x+s3,y+s3),fill=(220,255,255,int(255*(1-k2/20))))
    im.alpha_composite(lay)
    # fish orbit (behind/in front alternate drawn after cat for front half)
    front=[]
    if f>=T_FLARE-4:
        ap=min(1,(f-T_FLARE+4)/10)
        for (ph,rr,dr,sp) in fish:
            ang=ph+dr*f*0.09*sp
            ex=ox+size/2+math.cos(ang)*size*0.75*rr; ey=oy+size*0.55+math.sin(ang)*size*0.22*rr
            col=(150,255,240,int(230*ap))
            (front if math.sin(ang)>0 else ImageDraw.Draw(im)).__class__  # placeholder
            if math.sin(ang)>0: front.append((ex,ey,col,dr*math.copysign(1,-math.sin(ang))))
            else:
                ImageDraw.Draw(im).rectangle((ex,ey,ex+12,ey+6),fill=(90,200,210,col[3]));ImageDraw.Draw(im).rectangle((ex-5,ey-2,ex,ey+8),fill=(90,200,210,col[3]))
    # foreground whale silhouette pass
    WS,WE=26,66
    if WS<=f<WE:
        p=(f-WS)/(WE-WS); wx=-1100+p*(W+1700); wy=300+40*math.sin(p*3)
        wl=Image.new('RGBA',(W,H),(0,0,0,0)); wd=ImageDraw.Draw(wl)
        q_=1.7; body=[(wx,wy),(wx+120*q_,wy-70*q_),(wx+380*q_,wy-95*q_),(wx+560*q_,wy-60*q_),(wx+640*q_,wy-10*q_),(wx+560*q_,wy+40*q_),(wx+330*q_,wy+70*q_),(wx+120*q_,wy+45*q_)]
        wd.polygon(body,fill=(4,18,30,215))
        wd.polygon([(wx+20,wy),(wx-200,wy-130),(wx-150,wy),(wx-210,wy+120)],fill=(4,18,30,215))
        wd.polygon([(wx+300*q_,wy+50*q_),(wx+250*q_,wy+150*q_),(wx+380*q_,wy+60*q_)],fill=(4,18,30,215))
        sm=wl.resize((W//4,H//4),Image.NEAREST).resize((W,H),Image.NEAREST)
        sh_=Image.new('RGBA',(W,H),(0,10,20,0)); sh_.putalpha(sm.getchannel('A').point(lambda v:int(v*0.25)).filter(ImageFilter.GaussianBlur(40)).transform((W,H),Image.AFFINE,(1,0,0,0,1,-260)))
        im.alpha_composite(sh_); im.alpha_composite(sm)
    im.paste(c,(ox,oy),c)
    d=ImageDraw.Draw(im)
    for ex,ey,col,dd in front:
        d.rectangle((ex,ey,ex+16,ey+8),fill=(235,255,250,col[3])); tx=ex-7 if dd>0 else ex+16
        d.rectangle((tx,ey-3,tx+7,ey+11),fill=(160,255,240,col[3])); d.rectangle((ex+(11 if dd>0 else 3),ey+2,ex+(13 if dd>0 else 5),ey+4),fill=(10,30,40,col[3]))
    # bubbles trailing from cat
    for (dx,ph,s,sp) in bubbles:
        life=(ph+f*0.03*sp)%1
        bxp=ox+size/2+dx*kk*0.8+6*math.sin(life*12)
        byp=oy+size*0.35-life*420
        if f<T_LAND or life<0.5:
            d.rectangle((bxp,byp,bxp+s,byp+s),outline=(200,250,255,200),width=2)
    # landing sand burst
    if T_LAND<=f<T_LAND+14:
        p=(f-T_LAND)/14
        fx=ox+size/2; fy=oy+size*0.97
        for (dx,sp,s) in dust:
            x=fx+dx*p*260*sp; y=fy-math.sin(p*math.pi)*80*sp+p*30
            d.rectangle((x,y,x+s,y+s),fill=(190,235,240,int(255*(1-p))))
    # flash
    if T_FLARE<=f<T_FLARE+4:
        fl=Image.new('RGBA',(W,H),(200,250,255,int(150*(1-(f-T_FLARE)/4)))); im.alpha_composite(fl)
    # vignette darkness at start
    if f<12:
        im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*(1-f/12)))))
    if T_FLARE<=f<T_FLARE+30:
        sp_=ImageDraw.Draw(im); rr2=random.Random(f)
        for _ in range(18):
            a2=rr2.uniform(0,6.28); dd2=rr2.uniform(0.3,0.75)*size
            x=ox+size/2+math.cos(a2)*dd2; y=oy+size*0.45+math.sin(a2)*dd2*0.8
            s2=rr2.choice([4,6,8]); sp_.rectangle((x,y,x+s2,y+s2),fill=(220,255,255,230))
    # titles (top, away from X badge)
    if f>=T_TITLE:
        k=f-T_TITLE
        if k<4:
            u=[14,12,10,9][k]
        else: u=9
        cap(im,'THE ABYSS',u,max(96,140-u*4),col=COL)
    im.alpha_composite(logo,(24,18))
    frames.append(im.convert('RGB'))
out='/root/work/abyss'
os.makedirs(out+'/f',exist_ok=True)
for i,x in enumerate(frames): x.save(f'{out}/f/{i:03d}.png')
for i in (10,38,44,58,70,100): frames[i].resize((512,512)).save(f'{out}/k{i:03d}.png')

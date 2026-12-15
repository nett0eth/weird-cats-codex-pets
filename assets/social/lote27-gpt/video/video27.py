import sys, math, subprocess
sys.path.insert(0,'/home/user/w27')
import os; os.chdir('/home/user/w27')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
import engine as E, caption_v3 as C
C.G.update({
'/': ['....##','....##','...##.','..##..','.##...','##....','##....'],
':': ['..','##','##','..','##','##','..'],
})
W=1080; FPS=30
BEAT=0.4; BAR=1.6; T_IN=3.2; SEG=3.2; NSEG=10; T_OUT=T_IN+NSEG*SEG; T_LOGO=T_OUT+2*BAR; TOTAL=43.0
NAMES=['01_always_this_weird','02_new_pfp_who_dis','03_my_nft_codes_now','04_change_in_my_pocket','05_holders_only',
       '06_mine','07_it_looks_back','08_tell_a_friend','09_just_one_more','10_stay_weird']
NAVY=(16,24,52); NAVY2=(22,33,70)
def load_gif(path, size):
    im=Image.open(path); fr=[]; durs=[]
    try:
        while True:
            fr.append(im.convert('RGB').resize((size,size),Image.LANCZOS)); durs.append(im.info.get('duration',40) or 40); im.seek(im.tell()+1)
    except EOFError: pass
    # resample to 25 fps timeline
    out=[]; acc=0
    for f,d in zip(fr,durs):
        acc+=d
        while len(out)*40<acc: out.append(f)
    return out
print('loading'); GIFS=[load_gif(f'/home/user/g27/weirdcats_v27_{n}.gif',768) for n in NAMES]
THUMB=[[f.resize((180,180),Image.LANCZOS) for f in g[::1]] for g in GIFS]
def gframe(g,t): return g[int(t*25)%len(g)]
FONT=ImageFont.truetype('/home/user/v27/Silkscreen-Regular.ttf',28)
FONT_S=ImageFont.truetype('/home/user/v27/Silkscreen-Regular.ttf',22)
LOGO=Image.open('/home/user/w27/weirdcats-logo.png').convert('RGBA')
def logo(w):
    return LOGO.resize((w,round(LOGO.height*w/LOGO.width)),Image.LANCZOS)
LOGO_S=logo(250)
CUR=E.cursor_img(5); CUR_P=E.cursor_img(5,True)
# ---- background
BG=Image.new('RGB',(W,W),NAVY); d=ImageDraw.Draw(BG)
for x in range(0,W,40): d.line((x,0,x,W),fill=NAVY2,width=2)
for y in range(0,W,40): d.line((0,y,W,y),fill=NAVY2,width=2)
BG=BG.convert('RGBA')
# ---- glyph text with outline + halo
def gtext(s, unit, col=(255,255,255)):
    g=C.glyph_grid(s).astype(bool); h,w=g.shape
    o=max(3,unit//2); pad=o+unit*2
    big=np.zeros((h*unit+2*pad,w*unit+2*pad),bool)
    big[pad:pad+h*unit,pad:pad+w*unit]=np.repeat(np.repeat(g,unit,0),unit,1)
    blk=ndi.binary_dilation(big,structure=np.ones((2*o+1,2*o+1),bool))
    halo=Image.fromarray((ndi.binary_dilation(blk,iterations=unit)*110).astype('uint8')).filter(ImageFilter.GaussianBlur(unit))
    im=Image.new('RGBA',big.shape[::-1],(0,0,0,0))
    im.paste((0,0,0,255),(0,0),halo); im.paste((0,0,0,255),(0,0),Image.fromarray((blk*255).astype('uint8')))
    im.paste(col+(255,),(0,0),Image.fromarray((big*255).astype('uint8')))
    return im
TXT={}
def put_text(fr,s,unit,cx,cy,col=(255,255,255),scale=1.0,alpha=1.0,dx=0,dy=0):
    k=(s,unit,col)
    if k not in TXT: TXT[k]=gtext(s,unit,col)
    im=TXT[k]
    if scale!=1.0: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.NEAREST)
    if alpha<1: a=im.getchannel('A').point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    fr.alpha_composite(im,(int(cx-im.width/2+dx),int(cy-im.height/2+dy)))
def ease_out(x): x=min(1,max(0,x)); return 1-(1-x)**3
def back(x): x=min(1,max(0,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def slam(t,t0,d=0.16):  # returns scale, visible
    if t<t0: return None
    x=(t-t0)/d
    return 1.0 if x>=1 else 1.9-0.9*ease_out(x)
def shake(t,t0,amp=10,d=0.25):
    if t<t0 or t>t0+d: return 0,0
    k=1-(t-t0)/d; r=np.random.default_rng(int(t*1000))
    return int(r.integers(-amp,amp+1)*k), int(r.integers(-amp,amp+1)*k)
# ---- window
WX,WY=156,146; TB=44; BRD=6
def window(fr,img,x,y,title,i):
    w=768+2*BRD; h=768+TB+BRD
    d=ImageDraw.Draw(fr)
    d.rectangle((x+10,y+10,x+w+10,y+h+10),fill=(0,0,0,140))
    d.rectangle((x,y,x+w,y+h),fill=(44,48,58,255),outline=(0,0,0,255),width=4)
    d.rectangle((x+4,y+4,x+w-4,y+TB-4),fill=(70,76,90,255))
    for k,c in enumerate([(240,56,63),(252,212,40),(46,214,98)]):
        d.rectangle((x+16+k*30,y+14,x+16+k*30+16,y+30),fill=c+(255,),outline=(0,0,0,255),width=2)
    d.text((x+120,y+10),title,font=FONT_S,fill=(230,232,240,255))
    fr.paste(img,(x+BRD,y+TB))
def ticker(fr,t):
    d=ImageDraw.Draw(fr); y0=1008
    d.rectangle((0,y0,W,W),fill=(8,10,16,255)); d.line((0,y0,W,y0),fill=(70,76,90,255),width=3)
    items=[('$REVEAL','DONE',1),('$PFP','UPDATED',1),('$MINT','0.0015 ETH',1),('$PAPERHANDS','-100%',0),('$WEIRD','+999%',1),('$NORMAL','-69%',0),('$HOLDERS','STILL HERE',1),('$CATS','LOOKING BACK',1)]
    segs=[]; cyc=0
    for nm,v,up in items:
        segs.append((cyc,nm,(230,232,240,255))); cyc+=int(d.textlength(nm,font=FONT))+14
        segs.append((cyc,v,(46,214,98,255) if up else (240,56,63,255))); cyc+=int(d.textlength(v,font=FONT))+60
    off=int(t*120)%cyc
    for rep in range(-1,3):
        for x,txt,col in segs:
            X=x+rep*cyc-off
            if -400<X<W: d.text((X,y0+20),txt,font=FONT,fill=col)
CATS=['c07','c09','c10','c18']
def cats_row(fr,cx,cy,rise=1.0,y_base=1070):
    xs=[150,405,675,930]
    for k,pid in enumerate(CATS):
        px=xs[k]; py=y_base+int((1-rise)*400)+(k%2)*30
        hx,hy=px,py-(394-250)
        dd=E.look(hx,hy,cx,cy,dead=80)
        E.paste_cat(fr,pid,dd,px,py,scale=1)
def cur_at(fr,x,y,pressed=False):
    fr.alpha_composite(CUR_P if pressed else CUR,(int(x),int(y)))
def frame(t):
    fr=BG.copy()
    if t<T_IN:
        # cursor path: enters bottom right, wanders
        u=t/T_IN
        cx=900-560*ease_out(min(1,t/1.0))+120*math.sin(t*2.6); cy=900-560*ease_out(min(1,t/1.0))+80*math.sin(t*3.7)
        cats_row(fr,cx,cy,rise=ease_out((t-0.1)/0.6))
        s=slam(t,0.15)
        if s: put_text(fr,'THE REVEAL',13,W/2,250,scale=s,dx=shake(t,0.15)[0])
        s=slam(t,0.95)
        if s: put_text(fr,'IS OVER.',13,W/2,380,col=(252,212,40),scale=s,dx=shake(t,0.95)[0])
        s=slam(t,2.0)
        if s: put_text(fr,'THE WEIRD ISN\'T.',10,W/2,510,col=(240,56,63),scale=s,dx=shake(t,2.0,14)[0],dy=shake(t,2.0,14)[1])
        fr.alpha_composite(LOGO_S,(34,30))
        cur_at(fr,cx,cy)
        # flash to white right before drop
        if t>T_IN-0.08: fr=Image.blend(fr,Image.new('RGBA',(W,W),(255,255,255,255)),0.6)
        return fr
    if t<T_OUT:
        k=int((t-T_IN)//SEG); ts=t-T_IN-k*SEG
        # push slide
        sl=back(ts/0.32)
        xn=WX+int((1-sl)*W); 
        if k>0 and ts<0.32:
            xo=WX-int(ease_out(ts/0.32)*W)
            window(fr,gframe(GIFS[k-1],t),xo,WY,f'weirdcats_v27_{NAMES[k-1][:2]}.gif',k-1)
        window(fr,gframe(GIFS[k],ts),xn,WY,f'weirdcats_v27_{NAMES[k][:2]}.gif',k)
        fr.alpha_composite(LOGO_S,(34,48))
        # counter top-right
        put_text(fr,f'{k+1:02d}/10',6,W-130,74,col=(252,212,40),scale=(slam(ts,0.0,0.12) or 1))
        put_text(fr,'NEW ON GIPHY',4,W/2-140,74) if False else None
        ticker(fr,t)
        # cursor wanders over the window
        cx=WX+390+250*math.sin(t*1.3+k)+80*math.sin(t*3.1); cy=WY+430+220*math.sin(t*1.7+2*k)
        pressed=ts<0.12
        # flash on cut
        if ts<0.06: fr=Image.blend(fr,Image.new('RGBA',(W,W),(255,255,255,255)),0.35)
        return fr
    to=t-T_OUT
    if t<T_LOGO:
        s=slam(to,0.0)
        put_text(fr,'10 NEW GIFS',11,W/2,150,scale=s or 1)
        s=slam(to,0.4)
        if s: put_text(fr,'ON GIPHY',11,W/2,270,col=(46,214,98),scale=s)
        # grid 5x2
        gx0=(W-5*192)//2+6; gy0=380
        cx=W/2+380*math.sin(to*2.2); cy=520+130*math.sin(to*3.3)
        for i in range(10):
            r,c=divmod(i,5); x=gx0+c*192; y=gy0+r*220
            a=ease_out((to-0.05*i)/0.25)
            if a<=0: continue
            th=gframe(THUMB[i],t); 
            hov=(x<=cx<=x+180 and y<=cy<=y+180)
            if hov: th=th.resize((206,206),Image.NEAREST); x-=13; y-=13
            yy=y+int((1-a)*120)
            ImageDraw.Draw(fr).rectangle((x-5,yy-5,x+th.width+4,yy+th.height+4),fill=(0,0,0,255),outline=(252,212,40,255) if hov else (70,76,90,255),width=4)
            fr.paste(th,(x,yy))
        s=slam(to,1.6)
        if s: put_text(fr,'SEARCH: WEIRDCATS',7,W/2,880,col=(252,212,40),scale=s)
        fr.alpha_composite(LOGO_S,(34,30)) if False else None
        cur_at(fr,cx,cy)
        if t>T_LOGO-0.06: fr=Image.blend(fr,Image.new('RGBA',(W,W),(255,255,255,255)),0.6)
        return fr
    tl=t-T_LOGO
    cx=W/2+300*math.sin(tl*1.1); cy=420+120*math.sin(tl*1.9)
    cats_row(fr,cx,cy,rise=ease_out(tl/0.5),y_base=1090)
    s=slam(tl,0.0,0.2); lg=logo(int(760*(s or 1)))
    dx,dy=shake(tl,0.0,16,0.35)
    fr.alpha_composite(lg,(int(W/2-lg.width/2+dx),int(300-lg.height/2+dy)))
    s=slam(tl,0.5)
    if s: put_text(fr,'STAY WEIRD.',12,W/2,520,scale=s)
    if tl>1.0: put_text(fr,'GIPHY.COM/WEIRDCATS',5,W/2,640,col=(252,212,40),alpha=ease_out((tl-1.0)/0.4))
    cur_at(fr,cx,cy)
    if tl<0.1: fr=Image.blend(fr,Image.new('RGBA',(W,W),(255,255,255,255)),0.7*(1-tl/0.1))
    fo=TOTAL-t
    if fo<0.9: fr=Image.blend(fr,Image.new('RGBA',(W,W),(0,0,0,255)),1-fo/0.9)
    return fr
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='stills':
        for t in [float(a) for a in sys.argv[2:]]:
            frame(t).convert('RGB').save(f'/home/user/v27/still_{t:05.2f}.png')
        sys.exit()
    n=int(TOTAL*FPS)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{W}','-r',str(FPS),'-i','-',
        '-i','/home/user/v27/music.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
        '-af','loudnorm=I=-14:TP=-1.0:LRA=7','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','/home/user/v27/video_raw.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
        if i%150==0: print(i,flush=True)
    p.stdin.close(); p.wait()

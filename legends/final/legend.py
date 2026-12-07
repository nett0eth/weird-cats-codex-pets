import sys, math, random, subprocess, os, json
sys.path.insert(0,'/root/th')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import caption_v2_ext as C
C.G.update({'/':['....##','...##.','...##.','..##..','.##...','.##...','##....'],'#':['.##.##.','.##.##.','#######','.##.##.','#######','.##.##.','.##.##.']})
W=H=1024; FPS=15; N=90
RV='/root/rv/reveal-1011'
logo=Image.open('/root/th/weird-cats-logo-2026.png').convert('RGBA').resize((220,73),Image.LANCZOS)
# n: (scene, title, token, holder, cx, bottom, crop, glow colour, particle kind)
L={1:('throne','THE THRONE',276,'Zlaylowz_',596,792,700,(255,225,120),'up'),
   2:('wave','THE WAVE',280,'SWS1121',690,866,720,(255,190,80),'up'),
   3:('launch','THE LAUNCH',301,'buy_high',624,402,820,(120,255,180),'up'),
   4:('rooftop','THE ROOFTOP',194,'CryptedHash',624,808,720,(120,210,255),'rain'),
   5:('peak','THE PEAK',212,'Russiafather',628,740,700,(200,250,255),'snow'),
   6:('volcano','THE VOLCANO',146,'CaterpillarKaty',624,746,720,(255,170,60),'up'),
   7:('abyss','THE ABYSS',255,'SeeHearNow_',634,816,720,(140,240,255),'up')}
SEQ=[0]*14+[7]*8+[0]*6+[3]*8+[0]*8+[1]*6+[2]*4+[3]*4+[4]*4+[5]*4+[6]*4+[7]*4+[8]*4+[0]*12
def cap(im,text,unit,top,col=(255,255,255),cx=None):
    w,k,h=C.caption_masks(text,unit,(W,H),top=top,cx=cx)
    im.paste((0,0,0),(0,0),h); im.paste((0,0,0),(0,0),k); im.paste(col,(0,0),w)
def build(n,total=7,scene_dir='/root/th/gpt',out='/root/th/out/legends'):
    scene,title,tok,holder,cx,by,crop,col,kind=L[n]
    src=Image.open(f'{scene_dir}/{scene}.png').convert('RGB')
    strip=Image.open(f'{RV}/strips/{tok}.png').convert('RGBA')
    k=W/crop; catH=int(200*2.5)
    cells=[strip.crop((i*200,0,i*200+200,200)).resize((catH,catH),Image.BICUBIC) for i in range(9)]
    cy=by-crop*0.30 if scene!='launch' else by+crop*0.18
    frames=[]
    for f in range(N):
        z=crop*(1-0.03*(0.5-0.5*math.cos(2*math.pi*f/N)))
        x0=min(max(cx-z/2,0),1254-z); y0=min(max(cy-z/2,0),1254-z)
        im=src.crop((int(x0),int(y0),int(x0+z),int(y0+z))).resize((W,H),Image.BICUBIC).convert('RGBA')
        kk=W/z; px=(cx-x0)*kk; py=(by-y0)*kk
        r=random.Random(n*31); d=ImageDraw.Draw(im)
        for q in range(46):
            ax=r.randint(0,W); ay=r.randint(0,H); sp=r.choice([1,2,3]); s=r.choice([4,6,6,8])
            if kind=='rain': x=(ax-f*W//N*1)%W; y=(ay+f*H*sp//N*3)%H; d.line([(x,y),(x-7,y+28)],fill=col,width=3)
            elif kind=='snow': x=(ax+f*W*sp//N)%W; y=(ay+f*H//N)%H; d.rectangle((x,y,x+s-2,y+s-2),fill=(255,255,255))
            else:
                x=ax+int(10*math.sin(2*math.pi*(f/N)*sp+q)); y=(ay-f*H*sp//N)%H
                if (q+f//4)%4: d.rectangle((x,y,x+s-1,y+s-1),fill=col)
        c=cells[SEQ[f]]
        a=np.array(c)[:,:,3]>40
        gm=Image.fromarray((ndi.binary_dilation(a,iterations=10)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(22))
        pulse=0.55+0.2*math.sin(2*math.pi*f/N*2)
        gl=Image.new('RGBA',c.size,(*col,0)); gl.putalpha(gm.point(lambda v:int(v*pulse)))
        bob=int(3*math.sin(2*math.pi*f/N*3)) if scene in('wave','launch','abyss') else 0
        ox=int(px-catH/2); oy=int(py-catH*0.99)+bob
        im.alpha_composite(gl,(ox,oy)) if 0<=ox and ox+catH<=W and oy>=0 else im.paste(gl,(ox,oy),gl)
        im.paste(c,(ox,oy),c)
        # vignette
        cap(im,title,9,888,col=col)
        cap(im,'WEIRD LEGENDS %d/%d'%(n,total),4,972)
        im.alpha_composite(logo,(26,20))
        frames.append(im.convert('RGB'))
    os.makedirs(out,exist_ok=True); os.makedirs(f'/tmp/lg{n}',exist_ok=True)
    for i,x in enumerate(frames): x.save(f'/tmp/lg{n}/{i:03d}.png')
    frames[0].save(f'{out}/legend-{n}-{scene}.png')
    base=f'{out}/weird-legend-{n}-{scene}'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',f'/tmp/lg{n}/%03d.png','-vf','scale=720:720:flags=lanczos,split[a][b];[a]palettegen=max_colors=200:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle','-loop','0',base+'.gif'])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',f'/tmp/lg{n}/%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',base+'.mp4'])
    return base
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]]: print(build(n))

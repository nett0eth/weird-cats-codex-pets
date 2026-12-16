import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
W,H=1080,1920
plate=Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS)
takes=sys.argv[2:5]; out=sys.argv[5]; nmax=int(sys.argv[6]) if len(sys.argv)>6 else 10**9
FW,FH=736,1280
# layout: (scale, center x, feet y)
LAY=[(500,195,1500),(500,885,1500),(540,540,1760)]
ORDER=[0,1,2]
def reader(p):
    return subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
def key(fr):
    a=fr.astype(np.int16); r,g,b=a[...,0],a[...,1],a[...,2]
    green=(g>110)&(g-r>45)&(g-b>35)
    lab,n=ndi.label(green)
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    bg=np.isin(lab,border[border>0])
    inner=green&~bg
    rgb=fr.copy(); rgb[inner]=(0,0,0); rgb[bg]=(0,0,0)
    # despill edge
    alpha=(~bg).astype(np.uint8)*255
    return rgb,alpha
# pass 1: feet baseline + center from first take stats (each take separately)
stats=[]
for p in takes:
    pr=reader(p); ys=[];xs=[];hs=[]; i=0
    while True:
        buf=pr.stdout.read(FW*FH*3)
        if len(buf)<FW*FH*3: break
        if i%6==0:
            fr=np.frombuffer(buf,np.uint8).reshape(FH,FW,3); _,al=key(fr)
            yy,xx=np.nonzero(al)
            if len(yy): ys.append(yy.max()); xs.append((xx.min()+xx.max())/2); hs.append(yy.max()-yy.min())
        i+=1
    pr.wait(); stats.append((float(np.percentile(ys,60)),float(np.median(xs)),i,float(np.median(hs)))); print(p,stats[-1],flush=True)
N=min(min(s[2] for s in stats),nmax)
base=plate.copy()
# ground shadows
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
for th,cx,fy in LAY: d.ellipse([cx-th*0.36,fy-th*0.04,cx+th*0.36,fy+th*0.04],fill=110)
sh=sh.filter(ImageFilter.GaussianBlur(6))
base=Image.composite(Image.new('RGB',(W,H),(40,24,16)),base,sh)
prs=[reader(p) for p in takes]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',takes[2],'-map','0:v','-map','1:a?','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
for i in range(N):
    frm=base.copy()
    layers=[]
    for k,pr in enumerate(prs):
        fr=np.frombuffer(pr.stdout.read(FW*FH*3),np.uint8).reshape(FH,FW,3)
        rgb,al=key(fr)
        th,cx,fy=LAY[k]; fy0,cx0,_,h0=stats[k]; sc=th/h0
        im=Image.fromarray(np.dstack([rgb,al]),'RGBA').resize((int(FW*sc),int(FH*sc)),Image.LANCZOS)
        layers.append((im,(int(cx-cx0*sc),int(fy-fy0*sc))))
    for k in ORDER:
        im,pos=layers[k]; frm.paste(im,pos,im)
    enc.stdin.write(frm.tobytes())
enc.stdin.close(); enc.wait()
for pr in prs: pr.kill()
print('done',N)

import math, sys, numpy as np
from PIL import Image, ImageFilter
from PIL import ImageDraw
W='/home/user/w89/'
K=5; T=200; M=T*K
TOK=sys.argv[1]; BGH=sys.argv[2]
BG=tuple(int(BGH[i:i+2],16) for i in (0,2,4))
strip=Image.open(W+'strips_'+TOK+'.png').convert('RGBA')
frames=[strip.crop((i*T,0,i*T+T,T)).resize((M,M),Image.NEAREST) for i in range(9)]
HX,HY=0.4994*M,0.5687*M
# logo: fill face black, dark outline
lg=Image.open(W+'logo2026.png').convert('RGBA').crop((113,127,1446,361))
a=np.array(lg)
alpha=a[...,3]>40
mk=Image.fromarray((alpha*255).astype('uint8')).convert('L')
mk2=Image.new('L',(mk.width+2,mk.height+2),0); mk2.paste(mk,(1,1))
ImageDraw.floodfill(mk2,(0,0),128)
fill=np.array(mk2)[1:-1,1:-1]!=128
face=fill&~alpha
a[face]=[0,0,0,255]
lg=Image.fromarray(a)
lw=round(M*0.23); lh=round(lg.height*lw/lg.width)
lg=lg.resize((lw,lh),Image.LANCZOS)
al=lg.getchannel('A').point(lambda v:255 if v>90 else 0)
lg.putalpha(al)
ol=al.filter(ImageFilter.MaxFilter(5))
outline=Image.new('RGBA',lg.size,(12,13,15,255)); outline.putalpha(ol)
LM=round(M*0.027)
def watermark(fr):
    fr.alpha_composite(outline,(LM,LM)); fr.alpha_composite(lg,(LM,LM))
# pixel arrow cursor (1=black outline, 2=white)
CUR=["1","11","121","1221","12221","122221","1222221","12222221","122222221","1222222221","12222211111","1221221","121 1221","11  1221","1    1221","     1221","      11"]
CS=5
def cursor(fr,x,y):
    px=fr.load()
    for r,row in enumerate(CUR):
        for c,ch in enumerate(row):
            if ch==' ':continue
            col=(0,0,0,255) if ch=='1' else (255,255,255,255)
            for dy in range(CS):
                for dx in range(CS):
                    X=int(x)+c*CS+dx; Y=int(y)+r*CS+dy
                    if 0<=X<M and 0<=Y<M: px[X,Y]=col
# cursor path keyframes (x,y,t) in tile fraction; smooth catmull-rom
pts=[(1.10,1.05),(0.88,0.80),(0.80,0.40),(0.62,0.20),(0.40,0.18),(0.18,0.32),(0.14,0.58),(0.22,0.86),(0.50,0.92),(0.80,0.72),(0.86,0.50),(0.66,0.48),(0.52,0.56),(0.52,0.56),(0.52,0.56),(0.30,0.40),(0.70,0.30),(0.95,0.15),(1.15,-0.05)]
FPS=15; N=150
def cr(p0,p1,p2,p3,t):
    return tuple(0.5*((2*p1[i])+(-p0[i]+p2[i])*t+(2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*t*t+(-p0[i]+3*p1[i]-3*p2[i]+p3[i])*t**3) for i in range(2))
P=[pts[0]]+pts+[pts[-1]]
seg=len(pts)-1
def pos(u):
    s=min(int(u*seg),seg-1); t=u*seg-s
    t=t*t*(3-2*t)*0.5+t*0.5
    return cr(P[s],P[s+1],P[s+2],P[s+3],t)
cur=0; out=[]
dead=max(36*2,M*0.09)
for i in range(N):
    x,y=pos(i/(N-1)); x*=M; y*=M
    dx,dy=x-HX,y-HY; d=math.hypot(dx,dy)
    inside= -40<x<M+10 and -40<y<M+10
    if not inside or d<dead: cur=0
    else:
        a=(math.degrees(math.atan2(dx,-dy))+360)%360
        nf=1+round(a/45)%8
        if cur>0:
            c=(cur-1)*45; off=abs(((a-c+540)%360)-180)
            if off>=30: cur=nf
        else: cur=nf
    fr=Image.new('RGBA',(M,M),BG+(255,))
    fr.alpha_composite(frames[cur])
    watermark(fr)
    cursor(fr,x,y)
    out.append(fr.convert('RGB'))
# hold front at end/start for loop
out=out+[out[-1]]*8
pal=out[len(out)//2].quantize(colors=64,method=Image.MEDIANCUT)
q=[f.quantize(palette=pal,dither=Image.NONE) for f in out]
q[0].save('/home/user/w89/weirdcat-'+TOK+'-lookback.gif',save_all=True,append_images=q[1:],duration=int(1000/FPS),loop=0,optimize=True,disposal=1)
out[40].save('/home/user/w89/'+TOK+'f40.png'); out[100].save('/home/user/w89/'+TOK+'f100.png')
print('ok')

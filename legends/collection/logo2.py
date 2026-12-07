import sys, math
sys.path.insert(0,'/root/th')
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import legend as LG
src=np.array(Image.open('weird-cats-logo-2026.png').convert('RGBA'))
x0,y0=115,129; U=272/20
G=[[None]*20 for _ in range(17)]
for r in range(17):
    for c in range(20):
        p=src[int(y0+(r+.5)*231/17), int(x0+(c+.5)*U)]
        if p[3]>128:
            R,Gc,B=int(p[0]),int(p[1]),int(p[2])
            G[r][c]='w' if min(R,Gc,B)>200 else ('e' if (R>200 and Gc>200 and B<120 and 4<r<13 and 2<c<9) else 'o')

for r in range(5,13):
    for c in range(2,17):
        G[r][c]=None
for r,c in [(7,5),(7,6),(7,7),(8,4),(9,4),(10,4),(8,8),(9,8),(10,8),(11,5),(11,6),(11,7)]: G[r][c]='o'
for r,c in [(7,11),(7,15),(8,12),(8,14),(9,13),(10,12),(10,14),(11,11),(11,15)]: G[r][c]='w'
for row in G: print(''.join(x or '.' for x in row))
BG=(12,13,15); G1=(255,236,150); G2=(255,196,60); G3=(190,120,20)
def gold(t):
    t=max(0,min(1,t)); a,b=(G1,G2) if t<.5 else (G2,G3); k=t*2 if t<.5 else t*2-2+1-1+ (0)
    k=(t*2) if t<.5 else (t-.5)*2
    return tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))
CROWN=["..#....##....#..",
       ".###...##...###.",
       ".###..####..###.",
       ".##############.",
       ".##############.",
       ".#.##.####.##.#.",
       ".##############."]
def mark(d,ox,oy,u,crown=True,fill=False,shadow=True):
    cells=[]
    if crown:
        for r,row in enumerate(CROWN):
            for c,ch in enumerate(row):
                if ch=='#': cells.append((c+2,r-6,'o'))
    for r in range(17):
        for c in range(20):
            if G[r][c]: cells.append((c,r+ (1 if crown else 0),G[r][c]))
    ys=[r for _,r,_ in cells]; mn,mx=min(ys),max(ys)
    if shadow:
        for c,r,k in cells: d.rectangle((ox+c*u+u*.35,oy+r*u+u*.35,ox+(c+1)*u+u*.35-1,oy+(r+1)*u+u*.35-1),fill=(70,40,0))
    for c,r,k in cells:
        col=(255,255,255) if k=='w' else gold((r-mn)/(mx-mn))
        d.rectangle((ox+c*u,oy+r*u,ox+(c+1)*u-1,oy+(r+1)*u-1),fill=col)
    return mn,mx
def glow(im,strength=90,rad=60):
    g=im.filter(ImageFilter.GaussianBlur(rad)); return Image.blend(im, Image.eval(Image.merge('RGB',[a for a in g.split()]),lambda v:min(255,v*2)), .0) if False else Image.composite(im,im,None)
def base():
    im=Image.new('RGB',(1000,1000),BG); return im
# A: crowned mark + wordmark
A=base(); d=ImageDraw.Draw(A)
# radial gold haze
hz=Image.new('RGB',(1000,1000),BG); hd=ImageDraw.Draw(hz); hd.ellipse((200,120,800,720),fill=(90,58,8)); hz=hz.filter(ImageFilter.GaussianBlur(140)); A=hz; d=ImageDraw.Draw(A)
u=26; mark(d,500-10*u,300-0,u)
A=A.convert('RGBA'); LG.cap(A,'WEIRD',7,760,col=(255,255,255)); LG.cap(A,'LEGENDS',11,830,col=G2); A.convert('RGB').save('col/logo-A.png')
# B: medal: sunburst rays, ring, mark only
B=Image.new('RGB',(1000,1000),BG); d=ImageDraw.Draw(B)
P=20
for i in range(16):
    a0=2*math.pi*i/16; a1=a0+math.pi/16
    pts=[(500,500)]+[(500+900*math.cos(a),500+900*math.sin(a)) for a in (a0,a1)]
    d.polygon(pts,fill=(34,26,8))
B=B.resize((50,50),Image.NEAREST).resize((1000,1000),Image.NEAREST); d=ImageDraw.Draw(B)
def pring(d,r0,r1,col,u=20):
    for y in range(0,1000,u):
        for x in range(0,1000,u):
            q=math.hypot(x+u/2-500,y+u/2-500)
            if r0<=q<r1: d.rectangle((x,y,x+u-1,y+u-1),fill=col(y/1000) if callable(col) else col)
pring(d,0,410,BG); pring(d,410,450,gold); pring(d,370,390,(120,80,14))
u=24; mark(d,500-10*u,500-int(4.5*u),u)
B.save('col/logo-B.png')
# C: shield crest with 7 stars
C=Image.new('RGB',(1000,1000),BG); d=ImageDraw.Draw(C); u=20
def shield(d,inset,col):
    for gy in range(50):
        for gx in range(50):
            x=gx-24.5; y=gy
            top=4+inset; 
            if y<top: continue
            w=20-inset if y<28 else (20-inset)*max(0,1-((y-28)/(19-inset))**1.6)
            if abs(x)<=w and y<=47-inset: d.rectangle((gx*u,gy*u,gx*u+u-1,gy*u+u-1),fill=col(gy/50) if callable(col) else col)
shield(d,0,gold); shield(d,2,(22,18,10)); 
u2=22; mark(d,500-10*u2,330,u2)
C.save('col/logo-C.png')
sheet=Image.new('RGB',(1560,620),(30,30,34))
for i,n in enumerate('ABC'):
    im=Image.open(f'col/logo-{n}.png'); sheet.paste(im.resize((500,500),Image.LANCZOS),(15+i*515,15))
    sm=im.resize((80,80),Image.LANCZOS); sheet.paste(sm,(15+i*515,530))
sheet.save('/tmp/sheet.png')

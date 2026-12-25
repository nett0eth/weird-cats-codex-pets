# Build app sprite packs (SHEETS.md format) from GPT 4x2 sheets: white bg -> transparent (flood from border), shift each sheet so feet sit on a common anchor.
import sys,json,numpy as np
from PIL import Image
from collections import deque
SRC='/home/user/gptfull/'; OUT='/home/user/pack/'
CELL=256; FW=FH=200; AX,AY=100,184
DIRCLIPS=['idle','walk','run']
SINGLE=['sit','lieDown','sleep','wakeUp','leftPaw','bothPaws','spinFall','purrTurn','meow','roll']
SIG={'beanie':'hatPull','rusty':'cupKnock','glitch':'glitchTp'}
FPS={'idle':6,'walk':10,'run':14,'sit':5,'lieDown':6,'sleep':3,'wakeUp':7,'leftPaw':10,'bothPaws':10,'spinFall':8,'purrTurn':7,'meow':7,'roll':8,'sig':7}
LOOP={'idle','walk','run','sleep'}
POCKET=True
def clean(cell):
  a=np.array(cell.convert('RGB')).astype(np.int16)
  white=(a.min(2)>=232)&((a.max(2)-a.min(2))<=18)
  h,w=white.shape; bg=np.zeros_like(white); q=deque()
  for x in range(w):
    for y in (0,h-1):
      if white[y,x] and not bg[y,x]: bg[y,x]=1; q.append((y,x))
  for y in range(h):
    for x in (0,w-1):
      if white[y,x] and not bg[y,x]: bg[y,x]=1; q.append((y,x))
  while q:
    y,x=q.popleft()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
      ny,nx=y+dy,x+dx
      if 0<=ny<h and 0<=nx<w and white[ny,nx] and not bg[ny,nx]: bg[ny,nx]=1; q.append((ny,nx))
  if POCKET:
    from scipy import ndimage
    lab,n=ndimage.label(white&~bg)
    if n:
      sz=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
      for i,z in enumerate(sz):
        if z>120: bg|=(lab==i+1)
  light=(a.min(2)>=170)&((a.max(2)-a.min(2))<=45)
  for _ in range(3):
    nb=np.zeros_like(bg); nb[1:]|=bg[:-1]; nb[:-1]|=bg[1:]; nb[:,1:]|=bg[:,:-1]; nb[:,:-1]|=bg[:,1:]
    bg=bg|(light&nb)
  rgba=np.dstack([a.astype(np.uint8),np.where(bg,0,255).astype(np.uint8)])
  return rgba
SCALE=1.0
TARGET=120
def frames(path,flip=False):
  im=Image.open(path).convert('RGB').resize((1024,512),Image.NEAREST)
  fr=[clean(im.crop(((i%4)*CELL,(i//4)*CELL,(i%4+1)*CELL,(i//4+1)*CELL))) for i in range(8)]
  if abs(SCALE-1)>0.04:
    fr=[np.array(Image.fromarray(f).resize((round(CELL*SCALE),)*2,Image.LANCZOS)) for f in fr]
    for f in fr: f[:,:,3]=np.where(f[:,:,3]>=128,255,0)
  if flip: fr=[f[:,::-1] for f in fr]
  bots=[];cxs=[]
  for f in fr:
    ys,xs=np.nonzero(f[:,:,3])
    if len(ys)==0: continue
    bots.append(ys.max()); cxs.append((xs.min()+xs.max())/2)
  by=int(np.median(bots)); cx=int(np.median(cxs))
  out=[]
  for f in fr:
    c=Image.new('RGBA',(FW,FH),(0,0,0,0)); c.paste(Image.fromarray(f),(AX-cx,AY-by)); out.append(c)
  return out
def build(cat):
  rows=[];clips={};r=0
  for cl in DIRCLIPS:
    v={k:frames(f'{SRC}{cat}-{cl}-{k}.png') for k in ('s','se','e','ne','n')}
    m={k:frames(f'{SRC}{cat}-{cl}-{k}.png',True) for k in ('se','e','ne')}
    order=[v['s'],v['se'],v['e'],v['ne'],v['n'],m['ne'],m['e'],m['se']]
    rows+=order; clips[cl]={'row':r,'frames':8,'fps':FPS[cl],'dirs':8}; r+=8
    if cl in LOOP: clips[cl]['loop']=True
  for cl in SINGLE+['sig']:
    name=SIG[cat] if cl=='sig' else cl
    rows.append(frames(f'{SRC}{cat}-{name}-se.png')); clips[cl if cl!='sig' else 'signature']={'row':r,'frames':8,'fps':FPS[cl]}; r+=1
    if cl in LOOP: clips[cl]['loop']=True
  sh=Image.new('RGBA',(FW*8,FH*len(rows)),(0,0,0,0))
  for j,row in enumerate(rows):
    for i,f in enumerate(row): sh.paste(f,(i*FW,j*FH))
  sh.save(f'{OUT}{cat}.png'); return clips
cats=sys.argv[1:]
clips=None
for c in cats:
  POCKET=(c!='glitch'); SCALE=1.0
  hs=[]
  for f in frames(f'{SRC}{c}-idle-s.png'):
    ys=np.nonzero(np.array(f)[:,:,3])[0]; hs.append(ys.max()-ys.min())
  SCALE=TARGET/float(np.median(hs)); print(c,'scale',round(SCALE,3))
  clips=build(c); print(c,'ok')
json.dump({'engine':'sheet','frameW':FW,'frameH':FH,'anchor':[AX,AY],'cats':[{'id':c,'name':c.capitalize(),'sheet':c+'.png','signature':SIG[c]} for c in cats],'clips':clips},open(OUT+'pack.json','w'),indent=1)

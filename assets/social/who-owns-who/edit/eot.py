import sys, math; sys.argv=['x']
import numpy as np, cv2
import film5, weirdo, pet
from film import *
from film4 import put
from PIL import Image
S2=1024; N=48; fr=[]
names=['02',None,'05']
for i in range(N):
    t=i/15; HEADS_local=None
    img=np.zeros((S2,S2,3),np.float32)+np.array([38,19,11],np.float32)
    cx=-80+(S2+160)*((t*0.45)%1.0); cy=430
    for j,n in enumerate(names):
        if n is None: continue
        x=S2*(.5+(j-1)*.335); lx=max(-1,min(1,(cx-x)/260))
        put(img, weirdo.get(n,t,lx,0,500), x, 760)
    y=745; img[y:]=(60,36,22); img[y:y+10]=(120,80,50); img[y+10:y+16]=(12,14,20)
    px,py,sc=S2*.5,y+12,2.6
    li=look_idx(px,py-120*sc,cx,cy)
    pet.draw(img,10,pet.LOOK[li] if li in pet.SAFE else pet.LOOK[8],px,py,sc,glow=0,shadow=.7)
    cursor(img,cx,cy,7)
    paste_rgba(img,text_layer('END OF THREAD',100,YEL),S2/2,S2*.085)
    paste_rgba(img,text_layer('THE CAT SAID SO',58,WHITE),S2/2,S2*.925)
    L=logo_w(S2*.23); paste_rgba(img,L,S2*.14,S2*.17)
    fr.append(Image.fromarray(cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)))
p=fr[0].quantize(96,method=Image.MEDIANCUT,dither=0)
out=[f.quantize(palette=p,dither=0) for f in fr]
out[0].save('/home/user/wow/out/eot-who-owns-who.gif',save_all=True,append_images=out[1:],duration=66,loop=0,optimize=True)
cv2.imwrite('/tmp/eot.jpg',np.hstack([cv2.cvtColor(np.array(fr[k]),cv2.COLOR_RGB2BGR) for k in (6,20,34)])[::2,::2])

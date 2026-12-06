import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user/95c0901b-1c93-51bb-a0fd-cb8cc09723d1/scratchpad/'
W,H=1344,768
p=np.array(Image.open(S+'src/portal.webp').convert('RGBA')).astype(np.float32)
rgb=p[...,:3]; a=p[...,3:]/255
hsv=cv2.cvtColor(rgb.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
emis=((hsv[...,1]>110)&(hsv[...,2]>150)&~((hsv[...,0]>35)&(hsv[...,0]<85)&(hsv[...,2]<235)))  # rainbow + lanterns, not foliage green
emis=cv2.GaussianBlur(emis.astype(np.float32),(0,0),1.2)[...,None]
night=rgb*np.array([0.42,0.48,0.66])
out=night*(1-emis)+rgb*emis
# sky
yy=np.linspace(0,1,H)[:,None,None]
sky=(np.array([10,22,48])*(1-yy)+np.array([12,13,15])*yy)*np.ones((H,W,3))
rng=np.random.default_rng(3)
for i in range(260):
    x,y=rng.integers(0,W),rng.integers(0,int(H*.6)); b=rng.uniform(80,230); s=1 if rng.random()<.85 else 2
    sky[y:y+s,x:x+s]=b
cv2.circle(sky,(1120,120),38,(232,236,220),-1); cv2.circle(sky,(1104,110),34,(10,22,48),-1)
# ground: dark grass band bottom
g=np.zeros((H,W,3)); g[:]=np.array([14,30,24]); gy=np.broadcast_to(yy[...,0]>0.72,(H,W))
sky[gy]=sky[gy]*0.2+g[gy]*0.8
sc=W/p.shape[1]; nw,nh=W,int(p.shape[0]*sc); y0=H-nh
o=cv2.resize(out,(nw,nh),interpolation=cv2.INTER_NEAREST); aa=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_NEAREST)[...,None]
x0=0; can=sky.copy()
can[y0:,:]=can[y0:,:]*(1-aa)+o*aa
# lantern glow halos
for cx,cy in [(298,463),(955,463)]:
    X=int(x0+cx*sc);Y=int(y0+cy*sc); m=np.zeros((H,W),np.float32); cv2.circle(m,(X,Y),90,1,-1); m=cv2.GaussianBlur(m,(0,0),40)[...,None]
    can=can+m*np.array([255,170,60])*0.35
can=np.clip(can,0,255).astype(np.uint8)
Image.fromarray(can).save(S+'kf/approach.png')
# knock close-up: doors region
x1,y1,x2,y2=[int(v) for v in (x0+470*sc,y0+140*sc,x0+790*sc,y0+590*sc)]
crop=can[y1:y2,x1:x2]; ch=crop.shape[0]; cw=int(ch*W/H); cx=(x1+x2)//2
crop=can[y1:y2,max(0,cx-cw//2):cx+cw//2]
Image.fromarray(cv2.resize(crop,(W,H),interpolation=cv2.INTER_NEAREST)).save(S+'kf/knock.png')
print(x0,sc)

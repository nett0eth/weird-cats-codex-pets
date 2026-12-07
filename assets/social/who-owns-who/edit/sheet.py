import cv2,sys,numpy as np
# contact sheet: each take = row of 5 frames
rows=[]
for p in sys.argv[2:]:
    c=cv2.VideoCapture(p); n=int(c.get(7)); fr=[]
    for k in (0.03,.25,.5,.75,.97):
        c.set(1,int(n*k)); ok,f=c.read(); f=cv2.resize(f,(480,270)); fr.append(f)
    r=np.hstack(fr); cv2.putText(r,p.split('/')[-1]+' %dx%d n=%d'%(c.get(3),c.get(4),n),(8,24),0,.7,(0,255,255),2); rows.append(r)
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,80])

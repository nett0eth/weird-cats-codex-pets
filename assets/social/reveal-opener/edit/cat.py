import json, numpy as np
from PIL import Image
R='/home/user/rv/reveal/reveal-1011/'
_c={}
def load(n):
    if n in _c: return _c[n]
    s=Image.open(R+f'strips/{n}.png').convert('RGBA')
    w=s.width//9
    fr=[np.array(s.crop((i*w,0,(i+1)*w,s.height))) for i in range(9)]
    im=np.array(Image.open(R+f'images/{n}.png').convert('RGB'))
    a=np.array(Image.fromarray(fr[0][...,3]).resize((800,800),Image.NEAREST))
    out=im[a==0]
    bg=np.median(out,axis=0); flat=float(np.abs(out-bg).mean())
    _c[n]=dict(fr=fr,w=w,bg=tuple(int(x) for x in bg),flat=flat,img=im)
    return _c[n]
def frame_for(dx,dy,dead=0.08):
    """dx,dy look vector (screen coords, y down). returns frame idx"""
    d=(dx*dx+dy*dy)**.5
    if d<dead: return 0
    a=(np.degrees(np.arctan2(dx,-dy))+360)%360
    return 1+int(round(a/45))%8
def sprite(n,f,size):
    c=load(n); im=Image.fromarray(c['fr'][f])
    k=size/c['w']
    if abs(k-round(k))<1e-6: return np.array(im.resize((size,size),Image.NEAREST))
    big=im.resize((c['w']*max(1,int(np.ceil(k))),)*2,Image.NEAREST)
    return np.array(big.resize((size,size),Image.LANCZOS))
def meta(n):
    m=json.load(open(R+f'metadata/{n}'))
    return {a['trait_type']:a['value'] for a in m['attributes']}

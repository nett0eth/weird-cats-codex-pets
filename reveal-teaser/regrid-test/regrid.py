import numpy as np, json
from PIL import Image
R='/home/user/wc/reveal-1011'
B={b['id']:b for b in json.load(open(f'{R}/tools/build.json'))}
def regrid(fr, n=100):
    """fr: RGBA frame (w,w) mapping onto token 800 frame -> n x n cells; per cell majority colour"""
    w=fr.shape[0]; c=w/n
    best=None
    for ox in np.linspace(0,c,5,endpoint=False):
      for oy in np.linspace(0,c,5,endpoint=False):
        # variance score sampling cell centres region
        xs=(np.arange(n)*c+ox+c/2).astype(int).clip(0,w-1); ys=(np.arange(n)*c+oy+c/2).astype(int).clip(0,w-1)
        sc=0
        for d in (-1,1):
            a=fr[np.ix_(ys,(xs+d).clip(0,w-1))].astype(int); b=fr[np.ix_(ys,xs)].astype(int)
            sc+=np.abs(a-b).sum()
            a=fr[np.ix_((ys+d).clip(0,w-1),xs)].astype(int); sc+=np.abs(a-b).sum()
        if best is None or sc<best[0]: best=(sc,ox,oy)
    _,ox,oy=best
    out=np.zeros((n,n,4),np.uint8)
    for j in range(n):
        y0=int(round(j*c+oy)); y1=max(y0+1,int(round((j+1)*c+oy)))
        for i in range(n):
            x0=int(round(i*c+ox)); x1=max(x0+1,int(round((i+1)*c+ox)))
            blk=fr[y0+1:y1-1 if y1-y0>3 else y1, x0+1:x1-1 if x1-x0>3 else x1].reshape(-1,4)
            if len(blk)==0: continue
            q=(blk//16).astype(np.int32); key=q[:,0]*4096+q[:,1]*256+q[:,2]*16+(blk[:,3]>127)
            vals,cnt=np.unique(key,return_counts=True); k=vals[cnt.argmax()]
            sel=blk[key==k]; col=sel.mean(0)
            out[j,i,:3]=col[:3]; out[j,i,3]=255 if (k%16)==1 else 0
    return out
if __name__=='__main__':
    import sys
    for cid in map(int,sys.argv[1:]):
        st=np.array(Image.open(f'{R}/strips/{cid}.png').convert('RGBA')); w=st.shape[0]
        fr=[regrid(st[:,k*w:(k+1)*w]) for k in range(9)]
        Image.fromarray(np.concatenate(fr,1)).save(f'/home/user/work/rg/{cid}.png')

def palette(cid):
    im=np.array(Image.open(f'{R}/images/{cid}.png').convert('RGB')).reshape(-1,3)
    v,c=np.unique(im,axis=0,return_counts=True)
    return v[c>=64].astype(np.float32)  # colours covering >= 1 token cell
def snap(fr, pal):
    a=fr[...,3]>0; rgb=fr[...,:3].astype(np.float32)
    d=((rgb[:,:,None,:]-pal[None,None])**2).sum(-1); idx=d.argmin(-1)
    out=fr.copy(); out[...,:3]=np.where(a[...,None],pal[idx],0).astype(np.uint8); return out

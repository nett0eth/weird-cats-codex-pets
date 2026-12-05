import sys, json, numpy as np
from PIL import Image
sys.path.insert(0,'/home/user/work')
import regrid as G
R=G.R
def build(cid):
    tok=np.array(Image.open(f'{R}/images/{cid}.png').convert('RGB'))
    t100=tok[4::8,4::8]
    bg=np.array(G.B[cid]['bg'].lstrip('#') and tuple(int(G.B[cid]['bg'][i:i+2],16) for i in (1,3,5)))
    # bg = most common colour of the token border
    border=np.concatenate([t100[0],t100[-1],t100[:,0],t100[:,-1]])
    v,c=np.unique(border,axis=0,return_counts=True); bgc=v[c.argmax()]
    tm=(t100!=bgc).any(-1)
    pal=G.palette(cid)
    st=np.array(Image.open(f'{R}/strips/{cid}.png').convert('RGBA')); w=st.shape[0]
    fr=[G.snap(G.regrid(st[:,k*w:(k+1)*w]),pal) for k in range(9)]
    m0=fr[0][...,3]>0
    best=(1e9,0,0)
    for dy in range(-3,4):
        for dx in range(-3,4):
            s=np.count_nonzero(np.roll(m0,(dy,dx),(0,1))^tm)
            if s<best[0]: best=(s,dy,dx)
    _,dy,dx=best
    fr=[np.roll(f,(dy,dx),(0,1)) for f in fr]
    f0=np.zeros((100,100,4),np.uint8); f0[...,:3]=t100; f0[...,3]=tm*255; fr[0]=f0
    Image.fromarray(np.concatenate(fr,1)).save(f'/home/user/work/px/{cid}.png')
    return cid,best[0],dy,dx
if __name__=='__main__':
    import os
    from multiprocessing import Pool
    os.makedirs('/home/user/work/px',exist_ok=True)
    ids=[int(x) for x in open(sys.argv[1]).read().split()]
    with Pool(4) as p:
        for r in p.imap_unordered(build,ids): print(*r,flush=True)

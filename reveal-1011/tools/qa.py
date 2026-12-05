import json, numpy as np
from PIL import Image
from multiprocessing import Pool
b={o['id']:o for o in json.load(open('final/build.json'))}
def q(i):
    st=np.asarray(Image.open(f'final/{i}-strip.png').convert('RGBA')); box=b[i]['box']
    fr=[st[:,k*box:(k+1)*box] for k in range(9)]
    al=[f[...,3]>128 for f in fr]
    a0=al[0].sum(); areas=[a.sum()/a0 for a in al]
    def top(a):
        ys=np.where(a.any(1))[0]; return ys.min()/box if len(ys) else 1
    tops=[top(a) for a in al]
    # head-region colour sets (quantised) present in front but missing in a frame
    def cols(f,a):
        y0=int(tops[0]*box); y1=y0+int(0.45*(box-y0))
        c=(f[y0:y1][a[y0:y1]][:,:3]//32); u,n=np.unique(c,axis=0,return_counts=True)
        return {tuple(x) for x,k in zip(u,n) if k>0.004*a[y0:y1].sum()}
    c0=cols(fr[0],al[0]); miss=max(len(c0-cols(fr[k],al[k])) for k in range(1,9))
    # token vs frame0 agreement
    tok=np.asarray(Image.open(f'out-v2/images/{i}.png').convert('RGBA').resize((box,box),Image.NEAREST))[...,3]>128
    iou=(tok&al[0]).sum()/max(1,(tok|al[0]).sum())
    return {'id':i,'amin':round(min(areas),3),'amax':round(max(areas),3),'tdev':round(max(abs(t-tops[0]) for t in tops),3),'miss':miss,'iou':round(float(iou),3),'seam':b[i]['seam']}
with Pool() as p: r=p.map(q,range(1,1012))
json.dump(r,open('final/qa2.json','w'))
import statistics
for k in ('amin','amax','tdev','miss','iou'):
    v=sorted(x[k] for x in r); print(k,'p1',v[10],'p50',v[505],'p99',v[1000])

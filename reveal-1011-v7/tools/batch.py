import json, sys, numpy as np
from multiprocessing import Pool
from PIL import Image
import v7
OUT = v7.Path('/home/user/out7'); (OUT / 'strips').mkdir(parents=True, exist_ok=True)
def job(i):
    try:
        fr, st = v7.build(i)
        Image.fromarray(np.concatenate(fr, 1), 'RGBA').save(OUT / f'strips/{i}.png', optimize=True)
        return st
    except Exception as e:
        return {'id': i, 'error': repr(e)}
if __name__ == '__main__':
    ids = list(range(29, 1012))
    with Pool(4) as p: r = p.map(job, ids, chunksize=4)
    json.dump(r, open(OUT / 'qa.json', 'w'))
    print(sum('error' in x for x in r), 'errors', [x for x in r if 'error' in x][:5])

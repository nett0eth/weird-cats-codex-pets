"""Upload the reveal to Pinata (stdlib only). Run from reveal-1011/: python tools/reveal_upload.py <jwt_file>
1) uploads images/ + html/ as folder weirdcats-reveal-assets -> ASSETS_CID
2) writes metadata with ipfs://ASSETS_CID and uploads it as folder weirdcats-reveal-metadata -> META_CID
3) prints both CIDs and the base URI ipfs://META_CID/ and saves them to reveal-cids.json"""
import sys, os, json, uuid, urllib.request
jwt = open(sys.argv[1]).read().strip()
here = os.path.dirname(os.path.abspath(__file__)); pkg = os.path.dirname(here)

def pin(name, entries):  # entries: list of (relative path, bytes)
    b = uuid.uuid4().hex; out = []
    for rel, data in entries:
        out += [f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}/{rel}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode(), data, b'\r\n']
    for k, v in (('pinataMetadata', json.dumps({'name': name})), ('pinataOptions', json.dumps({'cidVersion': 1}))):
        out += [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()]
    out.append(f'--{b}--\r\n'.encode())
    req = urllib.request.Request('https://api.pinata.cloud/pinning/pinFileToIPFS', data=b''.join(out), method='POST',
                                 headers={'Authorization': 'Bearer ' + jwt, 'Content-Type': f'multipart/form-data; boundary={b}'})
    r = json.load(urllib.request.urlopen(req, timeout=1800)); print(name, r); return r['IpfsHash']

assets = [(f'{d}/{f}', open(os.path.join(pkg, d, f), 'rb').read()) for d in ('images', 'html') for f in sorted(os.listdir(os.path.join(pkg, d)))]
print('assets files', len(assets)); a = pin('weirdcats-reveal-assets', assets)
meta = [(f, open(os.path.join(pkg, 'metadata', f)).read().replace('IMAGES_CID', a).encode()) for f in sorted(os.listdir(os.path.join(pkg, 'metadata')))]
assert len(meta) == 1011 and all(b'IMAGES_CID' not in m for _, m in meta)
m = pin('weirdcats-reveal-metadata', meta)
res = {'assets_cid': a, 'metadata_cid': m, 'base_uri': f'ipfs://{m}/'}
json.dump(res, open(os.path.join(pkg, 'reveal-cids.json'), 'w'), indent=1); print(res)

"""After uploading the assets folder (images/ + html/) to IPFS, write the final metadata with its CID.
usage: set_cid.py <ASSETS_CID> <out_dir>   -> out_dir/1 .. out_dir/1011 (no extension), upload out_dir as the metadata folder;
then setBaseURI("ipfs://<METADATA_CID>/")."""
import sys, os
cid, out = sys.argv[1], sys.argv[2]
src = os.path.join(os.path.dirname(__file__), '..', 'metadata')
os.makedirs(out, exist_ok=True)
for f in os.listdir(src):
    open(os.path.join(out, f), 'w').write(open(os.path.join(src, f)).read().replace('IMAGES_CID', cid))
print('ok', len(os.listdir(out)))

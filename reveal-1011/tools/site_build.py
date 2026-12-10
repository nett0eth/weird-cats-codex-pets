"""Build the weirdcats.xyz reveal folder. Run from reveal-1011/: python tools/site_build.py <out_dir> [base_url]
base_url default https://weirdcats.xyz/reveal  -> out_dir/{images,html,metadata,.htaccess}
setBaseURI("<base_url>/metadata/")"""
import sys, os, shutil
out = sys.argv[1]; base = (sys.argv[2] if len(sys.argv) > 2 else 'https://weirdcats.xyz/reveal').rstrip('/')
pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('images', 'html'):
    shutil.copytree(os.path.join(pkg, d), os.path.join(out, d), dirs_exist_ok=True)
os.makedirs(os.path.join(out, 'metadata'), exist_ok=True)
for f in os.listdir(os.path.join(pkg, 'metadata')):
    t = open(os.path.join(pkg, 'metadata', f), encoding='utf-8').read().replace('ipfs://IMAGES_CID', base)
    open(os.path.join(out, 'metadata', f), 'w', encoding='utf-8', newline='\n').write(t)
open(os.path.join(out, '.htaccess'), 'w', newline='\n').write(
    'Options -Indexes\n<IfModule mod_headers.c>\nHeader set Access-Control-Allow-Origin "*"\n</IfModule>\n')
open(os.path.join(out, 'metadata', '.htaccess'), 'w', newline='\n').write(
    'ForceType application/json\n<IfModule mod_headers.c>\nHeader set Access-Control-Allow-Origin "*"\n</IfModule>\n')
print('ok', {d: len(os.listdir(os.path.join(out, d))) for d in ('images', 'html', 'metadata')}, 'base URI:', base + '/metadata/')

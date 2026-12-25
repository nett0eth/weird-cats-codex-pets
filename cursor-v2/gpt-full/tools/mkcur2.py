import glob, io, struct, os, plistlib, zipfile, base64
from PIL import Image
ARROW = ['1...........','11..........','121.........','1221........','12221.......','122221......','1222221.....','12222221....','122222221...','1222222221..','12222222221.','122222211111','1222121.....','122112 1....'.replace(' ','1'),'121.1221....','11..1221....','1....1221...','.....1221...','......11....']
def arrow():
    im = Image.new('RGBA', (12, len(ARROW)), (0,0,0,0)); px = im.load()
    for y, row in enumerate(ARROW):
        for x, ch in enumerate(row[:12]):
            if ch == '1': px[x, y] = (0,0,0,255)
            elif ch == '2': px[x, y] = (255,255,255,255)
    return im
AR = arrow()
CROP = (35, 26, 99, 92)  # 64x66 cat region
def frame96(src):
    cat = Image.open(src).convert('RGBA').crop(CROP)
    im = Image.new('RGBA', (96, 96), (0,0,0,0))
    im.alpha_composite(cat, (30, 28))
    im.alpha_composite(AR, (0, 0))
    return im

import json, numpy as np
PK=json.load(open('/home/user/pack/pack.json')); FW=PK['frameW']; AX,AY=PK['anchor']
SHEETS={c:Image.open(f'/home/user/pack/{c}.png').convert('RGBA') for c in ['beanie','rusty','glitch']}
def gframe(cat,row,i,scale):
    f=SHEETS[cat].crop((i*FW,row*FW,(i+1)*FW,(row+1)*FW))
    n=round(FW*scale); f=f.resize((n,n),Image.LANCZOS)
    a=np.array(f); a[:,:,3]=np.where(a[:,:,3]>=110,255,0); return Image.fromarray(a), AX*scale, AY*scale
def frame96(spec):
    cat,row,i=spec; f,ax,ay=gframe(cat,row,i,0.55)
    im=Image.new('RGBA',(96,96),(0,0,0,0)); im.alpha_composite(f,(round(58-ax),round(94-ay))); im.alpha_composite(AR,(0,0)); return im
ROWS={'idle':(1,8),'busy':(PK['clips']['purrTurn']['row'],8),'link':(PK['clips']['leftPaw']['row'],8),'help':(PK['clips']['meow']['row'],8)}
def frames_of(cat,k):
    r,n=ROWS[k]; return [(cat,r,i) for i in range(n)]
SIZES = [32, 48, 64, 96, 128]
def scaled(im96, s):
    if s == 96: return im96
    if s > 96: return im96.resize((s, s), Image.NEAREST)
    return im96.resize((s, s), Image.LANCZOS)
def cur_bytes(im96):
    imgs = []
    for s in SIZES:
        b = io.BytesIO(); scaled(im96, s).save(b, 'PNG'); imgs.append((s, b.getvalue()))
    hdr = struct.pack('<HHH', 0, 2, len(imgs)); off = 6 + 16 * len(imgs); ent = b''; data = b''
    for s, d in imgs:
        ent += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 0, 0, len(d), off + len(data)); data += d  # hotspot 0,0
    return hdr + ent + data
def chunk(cid, data):
    pad = b'\0' if len(data) % 2 else b''
    return cid + struct.pack('<I', len(data)) + data + pad
def ani(frames, rate_jiffies):
    anih = struct.pack('<9I', 36, len(frames), len(frames), 0, 0, 0, 0, rate_jiffies, 1)
    fram = b'fram' + b''.join(chunk(b'icon', cur_bytes(f)) for f in frames)
    body = b'ACON' + chunk(b'anih', anih) + chunk(b'LIST', fram)
    return b'RIFF' + struct.pack('<I', len(body)) + body
RATES = {'idle': 9, 'busy': 6, 'link': 3, 'help': 4}
ROLES = {'idle': ('Arrow', 'Normal Select'), 'busy': ('Wait', 'Busy'), 'link': ('Link', 'Link Select'), 'help': ('Help', 'Help Select')}
OUT = '/home/user/wc2/cursors'
names = {'beanie':'Beanie','rusty':'Rusty','glitch':'Glitch'}
for s, N in names.items():
    win = io.BytesIO(); z = zipfile.ZipFile(win, 'w', zipfile.ZIP_DEFLATED)
    files = {}
    cape = {}
    for k in RATES:
        frs = [frame96(f) for f in frames_of(s,k)]
        fn = f'weird-cursor-{s}-{k}.ani'; z.writestr(f'Weird Cursor {N}/{fn}', ani(frs, RATES[k])); files[k] = fn
        if k == 'idle': z.writestr(f'Weird Cursor {N}/weird-cursor-{s}-working.ani', ani([frame96(f) for f in frames_of(s,'busy')], 6)); files['working'] = f'weird-cursor-{s}-working.ani'
        # mac strip (2x for retina: 64pt cursor drawn at 128px)
        strip = Image.new('RGBA', (128, 128 * len(frs)))
        for i, f in enumerate(frs): strip.alpha_composite(f.resize((128, 128), Image.LANCZOS), (0, 128 * i))
        b = io.BytesIO(); strip.save(b, 'PNG')
        macid = {'idle': ['com.apple.coregraphics.Arrow', 'com.apple.coregraphics.ArrowCtx'], 'busy': ['com.apple.cursor.4', 'com.apple.coregraphics.Wait'], 'link': ['com.apple.coregraphics.PointingHand' if False else 'com.apple.cursor.13'], 'help': ['com.apple.cursor.40']}[k]
        for mid in macid:
            cape[mid] = {'FrameCount': len(frs), 'FrameDuration': RATES[k] / 60, 'HotSpotX': 0.0, 'HotSpotY': 0.0, 'PointsHigh': 64.0, 'PointsWide': 64.0, 'Representations': [b.getvalue()]}
    inf = f'''; Weird Cursor ({N}) by Weird Cats. Right-click this file and choose Install.
[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Cur
AddReg    = Scheme.Reg

[DestinationDirs]
Scheme.Cur = 10,"%CUR_DIR%"

[Scheme.Reg]
HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"%10%\\%CUR_DIR%\\%idle%,,,%10%\\%CUR_DIR%\\%help%,%10%\\%CUR_DIR%\\%working%,%10%\\%CUR_DIR%\\%busy%,,,,,,,,,,%10%\\%CUR_DIR%\\%link%"

[Scheme.Cur]
{files['idle']}
{files['help']}
{files['working']}
{files['busy']}
{files['link']}

[Strings]
CUR_DIR      = "Cursors\\Weird Cursor {N}"
SCHEME_NAME  = "Weird Cursor {N}"
idle    = "{files['idle']}"
help    = "{files['help']}"
working = "{files['working']}"
busy    = "{files['busy']}"
link    = "{files['link']}"
'''
    z.writestr(f'Weird Cursor {N}/install.inf', inf.replace('\n', '\r\n'))
    z.writestr(f'Weird Cursor {N}/README.txt', f'Weird Cursor {N} for Windows\r\n\r\n1. Unzip this folder.\r\n2. Right-click install.inf and choose Install (on Windows 11: Show more options > Install).\r\n3. Open Settings > Bluetooth & devices > Mouse > Additional mouse settings > Pointers, pick "Weird Cursor {N}" and press OK.\r\n4. Bigger cat: Settings > Accessibility > Mouse pointer and touch > Size.\r\n\r\nweirdcats.xyz\r\n')
    z.close(); open(f'{OUT}/weird-cursor-{s}-windows.zip', 'wb').write(win.getvalue())
    capeplist = {'Author': 'Weird Cats', 'CapeName': f'Weird Cursor {N}', 'CapeVersion': 1.0, 'Cloud': False, 'Cursors': cape, 'HiDPI': True, 'Identifier': f'xyz.weirdcats.cursor.{s}', 'MinimumVersion': 2.0, 'Version': 2.0}
    plistlib.dump(capeplist, open(f'{OUT}/weird-cursor-{s}.cape', 'wb'))
    pv=Image.new('RGBA',(192,192),(0,0,0,0)); f,ax,ay=gframe(s,0,0,1.0); pv.alpha_composite(f,(round(100-ax),round(176-ay))); pv.alpha_composite(AR.resize((24,38),Image.NEAREST),(4,4)); pv.save(f'{OUT}/preview-{s}.png')
print(sorted(os.listdir(OUT)))

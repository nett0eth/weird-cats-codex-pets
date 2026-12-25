import glob
fps={'idle':6,'walk':10,'run':14,'sit':5,'lieDown':6,'sleep':3,'wakeUp':7,'leftPaw':10,'bothPaws':10,'spinFall':8,'purrTurn':7,'meow':7,'roll':8,'hatPull':7,'cupKnock':7,'glitchTp':9}
names={'idle':'Parado','walk':'Andando','run':'Correndo','sit':'Sentando','lieDown':'Deitando','sleep':'Dormindo','wakeUp':'Acordando','leftPaw':'Tapa','bothPaws':'Tapa duplo','spinFall':'Tontura','purrTurn':'Volta feliz','meow':'Miau','roll':'Rolando','hatPull':'Especial: puxa o gorro','cupKnock':'Especial: derruba a caneca','glitchTp':'Especial: teleporte glitch'}
views={'s':'frente','se':'3/4 frente','e':'lado','ne':'3/4 costas','n':'costas'}
html=['''<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Weird Cursor, set completo GPT</title><style>
body{margin:0;background:#0c0d0f;color:#eee;font-family:system-ui,sans-serif;padding:16px}h1{font-size:20px}h2{font-size:16px;margin:24px 0 8px;color:#ffd84a}
.g{display:flex;flex-wrap:wrap;gap:10px}.c{background:#e9e9e9;border-radius:10px;padding:6px;text-align:center;color:#222;font-size:12px}
.s{width:160px;height:160px;background-size:640px 320px;image-rendering:pixelated;margin:auto}
.dir{display:flex;gap:10px;flex-wrap:wrap}.note{color:#aaa;font-size:13px;max-width:760px;margin-top:8px}</style></head><body>
<h1>Weird Cursor: set completo no GPT</h1><p class=note>Cada quadro anima uma sheet de 8 frames. Parado, andando e correndo têm 5 direções; o app espelha para o lado esquerdo.</p>''']
for cat in ['beanie','rusty','glitch']:
  fs=sorted(glob.glob(cat+'-*.png'))
  if not fs: continue
  html.append(f'<h2>{cat.capitalize()}</h2>')
  for clip in ['idle','walk','run']:
    html.append(f'<div class=note>{names[clip]}</div><div class=dir>')
    for v in ['s','se','e','ne','n']:
      f=f'{cat}-{clip}-{v}.png'
      if f in fs: html.append(f'<div class=c><div class=s data-f="{fps[clip]}" style="background-image:url({f})"></div>{views[v]}</div>')
    html.append('</div>')
  html.append('<div class=note>Movimentos</div><div class=g>')
  for f in fs:
    clip=f.split('-')[1]
    if clip in ('idle','walk','run'): continue
    html.append(f'<div class=c><div class=s data-f="{fps.get(clip,8)}" style="background-image:url({f})"></div>{names.get(clip,clip)}</div>')
  html.append('</div>')
html.append('''<script>const t0=performance.now();function L(t){for(const e of document.querySelectorAll('.s')){const f=Math.floor((t-t0)/1000*e.dataset.f)%8;e.style.backgroundPosition=(-(f%4)*160)+'px '+(-Math.floor(f/4)*160)+'px'}requestAnimationFrame(L)}requestAnimationFrame(L)</script></body></html>''')
open('index.html','w').write('\n'.join(html))

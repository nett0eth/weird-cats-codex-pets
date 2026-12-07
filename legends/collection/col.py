import sys, json, os
sys.path.insert(0,'/root/th')
from PIL import Image, ImageDraw, ImageFilter
import legend as LG
GOLD=(255,214,90)
# logo 1000
src=Image.open('gpt/throne.png').convert('RGB')
z=820; im=src.crop((596-z//2,640-z//2,596+z//2,640+z//2)).resize((1024,1024),Image.BICUBIC).convert('RGBA')
LG.cap(im,'WEIRD',13,90,col=GOLD); LG.cap(im,'LEGENDS',13,820,col=GOLD)
im.convert('RGB').resize((1000,1000),Image.LANCZOS).save('col/weird-legends-logo-1000.png')
# banner 2800x800: 7 slices
names=['throne','wave','launch','rooftop','peak','volcano','abyss']
B=Image.new('RGB',(2800,800))
for i,n in enumerate(names):
    L=LG.L[i+1]; s=Image.open(f'gpt/{n}.png').convert('RGB')
    cx,cy=L[4],L[5]-120
    x0=max(0,min(1254-420,cx-210)); y0=max(0,min(1254-840,cy-420))
    B.paste(s.crop((x0,y0,x0+420,y0+840)).resize((400,800),Image.BICUBIC),(i*400,0))
d=ImageDraw.Draw(B)
for i in range(1,7): d.rectangle((i*400-3,0,i*400+2,800),fill=(12,13,15))
ov=Image.new('RGBA',B.size,(0,0,0,0)); ImageDraw.Draw(ov).rectangle((0,270,2800,530),fill=(12,13,15,150))
B=Image.alpha_composite(B.convert('RGBA'),ov.filter(ImageFilter.GaussianBlur(40)))
T=Image.new('RGBA',(1024,300),(0,0,0,0)); LG.cap(T,'WEIRD LEGENDS',10,90,col=GOLD)
T=T.resize((2048,600),Image.NEAREST); B.alpha_composite(T,(376,100))
B.convert('RGB').save('col/weird-legends-banner-2800x800.png')
# metadata
D={1:'The first to climb the gold stairs and sit down. Nobody has asked it to move since.',
2:'It did not learn to surf. The wave learned to carry it.',
3:'Sat on the nose of the rocket and called it a window seat.',
4:'Above the neon, under the rain, watching a city that never looks up.',
5:'Climbed the whole mountain to find out the view was mostly snow. Stayed anyway.',
6:'The lava is rising. The cat has decided this is not its problem.',
7:'Deep enough that the light gave up. The cat did not.'}
os.makedirs('col/metadata',exist_ok=True)
for n,L in LG.L.items():
    key,title,cat=L[0],L[1],L[2]
    cm=json.load(open(f'/root/rv/reveal-1011/metadata/{cat}.json')) if os.path.exists(f'/root/rv/reveal-1011/metadata/{cat}.json') else None
    m={'name':f'Weird Legend {n}/7: {title.title()}',
       'description':D[n]+f' Weird Legends is a 1/1 special edition of seven scenes, awarded to the top Weird Cats holders at the snapshot of December 6, 2026. This one stars Weird Cat #{cat}.',
       'image':f'ipfs://LEGENDS_CID/weird-legend-{n}-{key}.gif',
       'animation_url':f'ipfs://LEGENDS_CID/weird-legend-{n}-{key}.mp4',
       'external_url':'https://weirdcats.xyz',
       'attributes':[{'trait_type':'Scene','value':title.title()},{'trait_type':'Edition','value':f'{n} of 7'},
         {'trait_type':'Weird Cat','value':f'#{cat}'},{'trait_type':'Snapshot Rank','value':('Top 5 (tie)' if n>=5 else f'#{n}')},{'trait_type':'Type','value':'1/1'}]}
    json.dump(m,open(f'col/metadata/{n}.json','w'),indent=1)
    print(n, cm is not None)
json.dump({'name':'Weird Legends','description':'A special edition for the top Weird Cats holders. Their cat, redrawn into its own epic scene. Pre-reveal: the throne is taken, the art is not out yet.','image':'ipfs://LEGENDS_CID/weird-legends-pre-reveal.gif','attributes':[{'trait_type':'Status','value':'Unrevealed'}]},open('col/metadata/pre-reveal.json','w'),indent=1)

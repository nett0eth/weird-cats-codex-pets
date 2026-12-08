from PIL import Image, ImageDraw
import json
out={}
S=Image.new('RGB',(7*220,4*220),(20,20,24))
for i in range(1,29):
    na=Image.open(f'/root/mk/kit/files/cats/no-aura/weirdcats-{i:02d}-no-aura.png').convert('RGBA')
    a=na.split()[3].point(lambda v:255 if v>128 else 0)
    l,t,r,b=a.getbbox(); H=b-t
    px=a.load()
    ws=[]
    cx=(l+r)//2-40
    for y in range(t+int(H*.15), t+int(H*.50)):
        # find run containing a column near the left-center
        x0=cx
        while x0<r and px[x0,y]==0: x0+=1
        L=x0
        while L>l and px[L-1,y]: L-=1
        R=x0
        while R<r and px[R+1,y]: R+=1
        ws.append((L,R))
    Ls=sorted(w[0] for w in ws); Rs=sorted(w[1] for w in ws)
    hl=Ls[len(Ls)//5]; hr=Rs[len(Rs)*4//5]
    hw=hr-hl; D=hw/0.78*1.08; hx=(hl+hr)/2
    top=t-0.06*D
    box=[round(hx-D/2),round(top),round(D)]
    out[i]=box
    im=Image.open(f'/root/mk/kit/files/cats/aura/weirdcats-{i:02d}-aura.png').convert('RGBA')
    c=Image.new('RGBA',(box[2],box[2]),(47,72,114,255))
    c.alpha_composite(im,(-box[0],-box[1])) if box[0]>=0 and box[1]>=0 else None
    if box[0]<0 or box[1]<0:
        c=Image.new('RGBA',(box[2],box[2]),(47,72,114,255)); tmp=Image.new('RGBA',(box[2],box[2]),(0,0,0,0)); tmp.paste(im,(-box[0],-box[1])); c.alpha_composite(tmp)
    c=c.resize((200,200),Image.NEAREST)
    m=Image.new('L',(200,200),0); ImageDraw.Draw(m).ellipse((0,0,199,199),fill=255)
    S.paste(c,(((i-1)%7)*220+10,((i-1)//7)*220+10),m)
json.dump(out,open('/root/mk/crops.json','w'))
print(out)
S.save('/tmp/pfp.png')

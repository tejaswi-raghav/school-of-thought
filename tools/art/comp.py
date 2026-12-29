from PIL import Image,ImageOps
import json
P=json.load(open('pos.json')); M=json.load(open('cut/meta.json'))
# head width in source px, per sheet row
HW=dict(soc=(215,163),nie=(180,140),kri=(185,134),mar=(195,152),lao=(172,138),viv=(173,135))
SPX={'viv':1}
def put(im,w,pose,cx,by,hw,flip=False):
    c=Image.open(f'cut/{w}-{pose}.png'); k=hw/((HW[w][0] if pose in('front','three','side') else HW[w][1])*3); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS)
    if flip: c=ImageOps.mirror(c)
    im.alpha_composite(c,(int(cx-c.width/2),int(by-c.height))) if cx-c.width/2>=0 and by-c.height>=0 else im.paste(c,(int(cx-c.width/2),int(by-c.height)),c)
def seated(n,hs,drop,poses):
    im=Image.open(f'plates/{n}.webp').convert('RGBA'); W,H=im.size; p=P[n]['seats']
    for w in sorted(p,key=lambda w:-p[w][3]):
        x,y,s,z=p[w]; m=s*W/1.0  # px per metre
        put(im,w,poses[w][0],x*W,y*H+drop*m,hs*m,poses[w][1])
    im.alpha_composite(Image.open(f'plates/{n}T.webp').convert('RGBA')); return im
ps=dict(soc=('three',0),nie=('three',0),kri=('front',0),mar=('front',0),lao=('three',1),viv=('three',1))
if __name__=='__main__':
    a=seated('pov',.46,.17,ps); b=seated('povm',.56,.17,ps); c=seated('wide',.46,.17,ps)
    s=Image.new('RGB',(1500,1240)); s.paste(a.resize((1000,562)).convert('RGB'),(0,0)); s.paste(b.resize((480,624)).convert('RGB'),(1010,0)); s.paste(c.resize((900,506)).convert('RGB'),(0,640)); s.paste(Image.open('plates/over.webp').resize((590,442)).convert('RGB'),(905,640)); s.save('t.png')

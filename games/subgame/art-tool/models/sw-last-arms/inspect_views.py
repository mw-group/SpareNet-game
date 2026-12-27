from PIL import Image,ImageDraw,ImageFont
import json
from pathlib import Path
def plates():
    img=Image.open('tmp/views.png').convert('RGBA')
    layout=json.loads(Path('tmp/layout.json').read_text())
    return {k:img.crop(v['box']) for k,v in layout.items()},layout
def crop(im):
    b=im.getbbox()
    return im.crop(b) if b else im
def scaled(im,ratio):
    return im.resize(tuple(max(1,round(q*ratio)) for q in im.size),Image.Resampling.LANCZOS)
def paste(bg,im,x,y):
    bg.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)
def proof():
    p,m=plates()
    for k,v in p.items():
        if not v.getbbox(): print('blank',k)
    card=Image.new('RGB',(1710,1330),'#777371')
    d=ImageDraw.Draw(card)
    x=15
    for i in range(8):
        k='s'+str(i*45);im=scaled(p[k],620/m[k]['ppm'])
        x+=50
        paste(card,im,x,665)
        x+=50
    for i in range(8):
        k='a'+str(i*45);im=scaled(p[k],505/m[k]['ppm'])
        paste(card,im,927+213*(i%4),335+650*(i//4))
    card.save('tmp/turn.png')
    card=Image.new('RGB',(1840,1100),'#bdb9b2')
    d=ImageDraw.Draw(card)
    for i in range(2):
        for j in range(4):
            x=460*j
            d.rectangle((x,i*550,x+460,(i+1)*550),fill=['#171615','#85827e','#e3dfd6','#a29f99'][j])
            im=p[f'hero{i}{j}']
            paste(card,scaled(im,min(437/im.width,510/im.height)),x+230,275+550*i)
    card.save('tmp/hands.png')
    card=Image.new('RGB',(1670,1190),'#898580')
    paste(card,p['socket'].crop((0,0,p['socket'].width,960)),520,490)
    paste(card,p['eye'].crop((530,3040,1137,4120)),1350,590)
    card.save('tmp/detail.png')
if __name__=='__main__':proof()

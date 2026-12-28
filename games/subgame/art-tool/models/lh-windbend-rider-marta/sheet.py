from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=1600,1216
# match the team's specification sheet, with Marta's racing colours
ink='#231739';accent='#742fb6';muted='#514669';line='#c9c4da'
img=Image.new('RGB',(W,H),'#f6f6fa')
g=ImageDraw.Draw(img)
for y in range(545):
    t=y/544
    g.line((0,y,W,y),fill=tuple(round(255-a*t) for a in (20,21,11)))
def label(x,y,t,size,color,tracking,skew=0,left=False):
    k=4
    font=ImageFont.load_default(size*k)
    layer=Image.new('RGBA',(k*min(1000,round(len(t)*(size+tracking)+50)),k*(size*2)),(0,0,0,0))
    d=ImageDraw.Draw(layer)
    xx=k*20
    for c in t:
        d.text((round(xx),int(k*size*.22)),c,font=font,fill=color)
        xx+=d.textlength(c,font=font)+k*tracking
    if skew:layer=layer.transform(layer.size,Image.Transform.AFFINE,(1,skew,0,0,1,0),Image.Resampling.BICUBIC)
    layer=layer.crop(layer.getbbox())
    layer=layer.resize(tuple(round(v/k) for v in layer.size),Image.Resampling.LANCZOS)
    img.paste(layer,(round(x if left else x-layer.width/2),round(y-layer.height/2)),layer)
    return layer.width
def model(fn,x,y,w,h):
    m=Image.open('tmp/'+fn+'.png').convert('RGBA')
    m=m.crop(m.getchannel('A').point(lambda a:255 if a>5 else 0).getbbox())
    r=min(w/m.width,h/m.height)
    m=m.resize((round(r*m.width),round(r*m.height)),Image.Resampling.LANCZOS)
    img.paste(m,(round(x-m.width/2),round(y-m.height/2)),m)
for i,c in enumerate(['#ff9613',accent,accent]):
    x=38+17*i
    g.polygon([(x,58),(x+10,27),(x+22,27),(x+12,58)],fill=c)
ww=label(105,43,'MARTA',45,ink,2,.21,True)
label(128+ww,43,'WINDBEND',45,accent,2,.21,True)
label(1477,46,'RIDER   /   M',19,muted,3)
g.line((40,77,1560,77),fill=line,width=2)
for x,fn,w,t in [(153,'new0',257,'FRONT'),(574,'new1',542,'PROFILE'),(972,'new2',257,'REAR'),(1340,'new4',446,'THREE QUARTERS')]:
    model(fn,x,292,w,374)
    label(x,510,t,16,muted,2)
for y in [544,876]:g.line((0 if y==544 else 18,y,1600 if y==544 else 1582,y),fill=line,width=2)
for x in (533,1067):
    for a,b in [(567,854),(899,1186)]:g.line((x,a,x,b),fill='#dcd9e6',width=1)
for i,name in enumerate(['WAIT','LEAN','AIR','STUNT','FALL','CHEER']):
    x=267+533*(i%3);y=692+332*(i//3)
    model('act'+str(i),x,y,494,253)
    label(x,y+159,name,17,accent,2.2)
img.save('out/sheet.png')

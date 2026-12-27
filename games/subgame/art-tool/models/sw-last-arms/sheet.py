"""Lay out the Blender emission plates at a common physical scale."""
from inspect_views import plates,scaled,crop,paste
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np

views,data=plates()
dark='#282725';paper='#eeeae1';text='#232221'
W,H=1600,2790
board=Image.new('RGB',(W,H),'#aaa59e')
draw=ImageDraw.Draw(board)
def rect(x,y,w,h,color):
    draw.rectangle([x,y,x+w-1,y+h-1],fill=color)
def ground(x,y,w,h,tone):
    # The comparison panels stay at solid values. A faint paper tooth on
    # the catalogue stock stays behind all of the unlit renders.
    from PIL import ImageColor
    rng=np.random.default_rng(x+y)
    rgb=np.array(ImageColor.getrgb(tone))
    grain=rng.normal(0,.92,(h,w))
    for scale,depth in [(6,.68),(47,.54)]:
        grain+=np.array(Image.fromarray(rng.normal(0,depth,(h//scale,w//scale)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
    board.paste(Image.fromarray(np.uint8(np.rint(rgb+grain[:,:,None]))),(x,y))
def label(x,y,msg,size=16,color=text,space=2,face=5,anchor='l'):
    font=ImageFont.truetype('Avenir Next.ttc',size*3,face)
    pos=0
    total=round(sum(font.getlength(c)+3*space for c in msg))
    im=Image.new('RGBA',(total+10,5*size))
    d=ImageDraw.Draw(im)
    for c in msg:
        d.text((pos+4,2.5*size),c,font=font,fill=color,anchor='lm')
        pos+=font.getlength(c)+space*3
    im=scaled(crop(im),1/3)
    paste(board,im,x+{'l':im.width*.5,'m':0,'r':-im.width*.5}[anchor],y)
def model(key,x,y,ppm,black=False):
    im=scaled(crop(views[key]),ppm/data[key]['ppm'])
    if black:
        solid=Image.new('RGBA',im.size,(0,0,0,255));solid.putalpha(im.getchannel('A'));im=solid
    paste(board,im,x,y-im.height*.5)
    return im.size
def detail(key,x,y,w,h,size,ox,oy):
    im=views[key]
    f=size/data[key]['ppm']
    section=im.crop((ox,oy,ox+round(w/f),oy+round(h/f)))
    paste(board,section.resize((w,h),Image.Resampling.LANCZOS),x+w/2,y+h/2)

# Contact plate, a close view of both working ends above the shorter tool.
rect(0,0,W,82,dark)
label(37,40,'sw-spareneedle',34,paper,.5,2)
label(921,41,'1.98 M',19,'#d0cbc1',3,5,'r')
label(997,40,'sw-glassaxe',34,paper,.5,2)
label(1562,41,'1.20 M',19,'#d0cbc1',3,5,'r')
rect(959,0,1,82,'#615f5a')
ground(0,82,W,1262,'#b6b1a9')
rect(548,82,1,1262,'#8f8a83')
ground(360,82,1240,429,'#66635f')
detail('eye',360,82,301,429,1560,469,2447)
detail('eye',662,82,294,429,1560,793,3590)
detail('socket',917,82,680,429,1560,-120,-30)

for x,k,lab in [(83,'s0','FACE'),(193,'s90','EDGE'),(302,'s180','BACK'),(458,'regular','sw-sword'),
               (686,'a0','FACE'),(877,'a90','EDGE'),(1069,'a180','BACK'),(1291,'a315','45°'),(1500,'regular','sw-sword')]:
    model(k,x,1272,580)
    label(x,1311,lab,16 if lab!='sw-sword' else 18,text,1.8 if lab!='sw-sword' else .7,5,'m')

# Full-size comparisons above, then a value check at game distance.
rect(0,1344,W,62,dark)
label(38,1375,'IN HAND',21,paper,3,2)
label(1562,1375,'sw-hero     /     1.80 M',19,paper,1.6,5,'r')
for col,bg in enumerate(['#000000','#807e7b','#eeeae2']):
    x=[0,533,1066][col]
    rect(x,1406,534,770,bg)
    rect(x+25,1790,483,1,['#3b3937','#a9a6a1','#cbc7c1'][col])
    for row in range(2):
        bottom=1756+385*row
        axes=[(37,'s0'),(79,'s180'),(131,'regular')] if not row else [(53,'a0'),(130,'a180'),(194,'regular')]
        for xx,key in axes:model(key,x+xx,bottom,164)
        hx=[338,337,336][col] if not row else 366
        model('hero'+str(row)+str(col),x+hx,bottom,164)
rect(0,2176,1600,62,dark)
label(38,2207,'SILHOUETTES',21,paper,3,2)
label(1562,2207,'SAME SCALE',16,'#d8d4cc',2,5,'r')
ground(0,2238,1600,H-2238,'#d7d2c9')
for i,(k,name) in enumerate([('minute','sw-minutehand'),('s0','sw-spareneedle'),('rule','sw-greatrule'),('a0','sw-glassaxe'),('hook','sw-hookaxe')]):
    cx=160+i*320
    model(k,cx,2718,226,True)
    label(cx,2753,name,19,text,1.3,5,'m')
board.save('out/sheet.png')
scaled(board,.59).save('tmp/sheet-small.png')
Path('out/notes.md').write_text('''# Spare Needle and Glass Axe

| File | Mesh | Length | Triangles | Base colour | Connected shells | Loose shells |
| --- | --- | --- | ---: | --- | ---: | ---: |
| sw-spareneedle.glb | great | 1.98 m | 518 | 512 × 512 JPEG | 1 | 0 |
| sw-glassaxe.glb | axe | 1.20 m | 530 | 512 × 512 JPEG | 1 | 0 |

Each mesh has one closed surface and its own unlit texture. The right hand sits at the origin. The left hand sits 24 cm below it on the needle and 26 cm below it on the axe.

The thinnest part of the needle loses its short marks at distance. The cut string is painted against the shaft, so it has no silhouette in profile.

For the sheet I posed the reference hero’s arms to put both hands on the grips. The upper inset enlarges the marks, eye and axe head.
''')

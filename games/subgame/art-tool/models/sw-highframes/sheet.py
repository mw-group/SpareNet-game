"""Lay out the Blender proof frames at 2:1 supersampling and typeset the sheet."""
from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
TMP=ROOT/'tmp'
INK='#37322f'
SECOND='#746c63'
PAPER='#f3efe8'
RULE='#b1a79c'
W=1600
def frame(key):
    with Image.open(TMP/(key+'.png')) as pic:
        return pic.resize((pic.width//2,pic.height//2),Image.Resampling.LANCZOS)
def put(x,y,text,sz=18,color=INK,anchor='lm'):
    draw.text((x,y),text,font=ImageFont.truetype('Helvetica.ttc',sz),fill=color,anchor=anchor)
def rule(x,y,w):
    draw.line([x,y,x+w,y],fill=RULE,width=1)
def header(y,number,title):
    draw.rectangle([0,y,W,y+71],fill='#e8e3da')
    rule(32,y+13,W-64)
    put(36,y+43,number,19,SECOND)
    put(101,y+43,title,24)
    put(W-36,y+43,'THE HIGH PAN   /   VII',15,SECOND,'rm')
    return y+72
def label(x,y,w,name):
    size=int(6.7*len(name)+19)
    rule(x+24,y,w//2-size-24)
    rule(x+w//2+size,y,w//2-size-24)
    put(x+w//2,y,name,18,INK,'mm')
if __name__=='__main__':
    sheet=Image.new('RGB',(W,3560),PAPER)
    draw=ImageDraw.Draw(sheet)
    y=header(0,'01','The upper hall')
    sheet.paste(frame('hall'),(0,y))
    y=header(y+856,'02','Stone frames')
    keys=['arch','round','blind']
    for ix,kind in enumerate(keys):
        for j,x in enumerate([273,800,1327]):
            sheet.paste(frame(kind+str(j)),(x-256,y))
        label(12,y+562,1576,'sw-high'+kind)
        y+=600
    y=header(y,'03','Distance models   /   45 m')
    for ix,kind in enumerate(keys):
        cx=273+527*ix
        for j in range(2):
            pic=frame(kind+'Far'+str(j))
            sheet.paste(pic.crop((67,0,333,300)),(cx-266+266*j,y))
        label(cx-263,y+301,526,'sw-high'+kind+'-far')
    y+=348
    sheet.crop((0,0,W,y)).save(ROOT/'out/sheet.png')
    # Working comparison of the same cameras at the switch, not for delivery.
    test=Image.new('RGB',(1600,1800),PAPER)
    for i,k in enumerate(keys):
        for j,s in enumerate(['Near0','Far0','Near1','Far1']):
            test.paste(frame(k+s),(j*400,i*300))
    test.crop((0,0,1600,900)).save(TMP/'comparison.png')
    sheet.crop((0,72,1600,928)).save(TMP/'room.png')

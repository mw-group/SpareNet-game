"""Composite alpha renders over the two colours of the studio reference sheet."""
import json
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import math
from pathlib import Path
def compose():
    rows=json.loads(Path('tmp/feet.json').read_text())
    art=Image.open('tmp/pair.png')
    page=Image.new('RGB',(3200,3*924))
    font=ImageFont.load_default(size=52)
    rng=np.random.default_rng(210)
    for i,(name,feet,scale) in enumerate(rows):
        x=i%4*800;y=i//4*924
        paper=np.array([[255,251,241],[248,242,222]] if i//4!=1 else [[232,247,239],[212,234,222]])
        s=np.linspace(0,1,924)[:,None,None]
        bg=paper[0]+s*(paper[1]-paper[0])+rng.normal(size=(924,800,1))*1.35
        tile=Image.fromarray(np.clip(bg,0,255).astype('uint8'))
        foot=[(round(800*x1),round(800*y1)) for x1,y1 in feet]
        if name=='x-pond':
            cx,cy=np.mean(foot,axis=0)
            foot.sort(key=lambda a:math.atan2(a[1]-cy,a[0]-cx))
        for spread,opacity,r in [(33,33,29),(11,44,9)]:
            mask=Image.new('L',tile.size)
            draw=ImageDraw.Draw(mask)
            if name=='x-pond': draw.polygon(foot,fill=opacity)
            for a,b in foot:draw.ellipse((a-r,b-.24*r,a+r,b+.24*r),fill=opacity)
            tile.paste((100,69,45),(0,0,*tile.size),mask.filter(ImageFilter.GaussianBlur((spread,spread*.42))))
        ob=art.crop((x,800*(i//4),x+800,800*(i//4+1)))
        tile.paste(ob,(0,7),ob)
        page.paste(tile,(x,y))
        if i%2==1:
            d=ImageDraw.Draw(page)
            spacing=4
            w=sum(font.getlength(c)+spacing for c in name)-spacing
            m=x-w/2;h=y+845
            for c in name:
                d.text((m,h),c,anchor='lm',fill=(57,86,79),font=font)
                m+=font.getlength(c)+spacing
            for e in [-1,1]:
                xx=x+(w/2+41)*e
                d.polygon([(xx-7,h+2),(xx,h-7),(xx+7,h+2),(xx,h+11)],fill='#d99a39')
    page.resize((1600,1386),Image.Resampling.LANCZOS).save('out/sheet.png',optimize=True)
if __name__=='__main__':compose()

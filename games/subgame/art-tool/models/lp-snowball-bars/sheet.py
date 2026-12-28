"""Lay out the two unlit turntable views of each exported model at 1600 px."""
from PIL import Image, ImageFilter, ImageFont, ImageDraw
from audit import limits
import numpy as np
src=Image.open('tmp/turns.png').convert('RGBA')
S=2
cw,ch=src.width//4,src.height//4
assert cw==400*S
heights=[376,314,340,307]
canvas=Image.new('RGB',(S*1600,S*sum(heights)))
try:font=ImageFont.truetype('Arial Rounded Bold.ttf',S*24)
except OSError:font=ImageFont.load_default(S*24)
top=0
for r,h in enumerate(heights):
    y,x=np.mgrid[0:1:h*S*1j,0:1:1600*S*1j]
    # Four seamless snowy shelves. Shadows on the ground only.
    f=(1+np.cos(y*np.pi))*.5
    q=(1-(x*4%2-1)**2)*.025
    a=np.asarray([245,251,255])+np.clip(f-q,0,1)[:,:,None]*np.asarray([-74,-44,-20])
    page=Image.fromarray(np.uint8(a))
    label=ImageDraw.Draw(page)
    for col in [0,1]:
        name=list(limits)[r*2+col]
        xx=S*(400+col*800)
        yy=S*(h-34)
        label.text((xx,yy),name,font=font,fill=(37,61,96),anchor='mm')
        w=label.textlength(name,font=font)
        for d in [-1,1]:
            px=int(xx+d*(w/2+S*18))
            label.line((px+d*S*9,yy,px+d*S*73,yy),fill=(170,201,220),width=2)
            label.polygon([(px-S*5,yy),(px,yy-S*4),(px+S*5,yy),(px,yy+S*4)],fill=(94,151,190))
    for c in range(4):
        mask=src.crop((c*cw,r*ch,(c+1)*cw,(r+1)*ch))
        mask=mask.crop(mask.getbbox())
        boxw=365 if r else 342
        bh=h-97
        a=min(S*boxw/mask.width,S*bh/mask.height)
        obj=mask.resize(tuple(round(t*a) for t in mask.size),Image.Resampling.LANCZOS)
        x0=round((c+.5)*cw-obj.width/2)+(12 if c%2==0 else -12)*S
        y0=round(S*(h-52)/2-obj.height/2)
        # Follow the bottom silhouette for the soft, receding contact shadow
        alpha=np.asarray(obj.getchannel('A'))
        ground=Image.new('L',obj.size)
        gd=ImageDraw.Draw(ground)
        last=np.where(alpha.max(axis=0)>144,obj.height-1-np.argmax(alpha[::-1]>144,axis=0),0)
        if r==1:
            slope=(.076 if c%2==0 else .147)
            z=last+slope*np.arange(len(last))
            last=np.where(z>=np.max(z)-S*16,last,0)
        for u,v in enumerate(last):
            if v>obj.height*(.52 if r!=3 or c<2 else .59):
                gd.line((u,v-11,u,v+14),fill=110,width=1)
        shadow=Image.new('L',page.size)
        shadow.paste(ground,(x0,y0+3))
        shadow=shadow.filter(ImageFilter.GaussianBlur(S*6))
        page.paste((34,75,141),mask=shadow)
        page.paste(obj,(x0,y0),obj)
    canvas.paste(page,(0,top))
    top+=h*S
canvas.resize((1600,sum(heights)),Image.Resampling.LANCZOS).save('out/sheet.png',optimize=True)

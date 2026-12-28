"""Lay out the three unlit Workbench views. Only the paper carries a drop shadow."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from math import *
S=2
paper=(248,243,232);navy=(45,68,108);gold=(222,153,45)
def font(sz):return ImageFont.load_default(size=sz*S)
def place(pos,msg,sz,ink=navy,anchor='lm',tracking=0):
    x,y=pos
    f=font(sz)
    if not tracking:
        pen.text((x*S,y*S),msg,fill=ink,font=f,anchor=anchor)
    else:
        lens=[f.getlength(c)+tracking*S for c in msg]
        if anchor[0]=='r':x-=sum(lens)/S
        for c,w in zip(msg,lens):
            pen.text((x*S,y*S),c,fill=ink,font=f,anchor='lm')
            x+=w/S
def rect(x,y,w,h,ink):
    pen.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),fill=ink)
def badge(x,y,r):
    for a,b,d in [(0,0,.53),(-.78,.66,.225),(.78,.66,.225),(.78,-.66,.225),(-.78,-.66,.225)]:
        pen.ellipse(((x+(a-d)*r)*S,(y+(b-d)*r)*S,(x+(a+d)*r)*S,(y+(b+d)*r)*S),fill=navy)
def load(n):return Image.open('tmp/'+n+'.png')
overview=load('overview')
overview=overview.crop(overview.getbbox())
w=S*1440
h=round(w*overview.height/overview.width)
overview=overview.resize((w,h),Image.Resampling.LANCZOS)
y2=ceil(h/S)+190
page=Image.new('RGB',(1600*S,(y2+591)*S),paper);pen=ImageDraw.Draw(page)
rect(0,0,1600,10,navy)
rect(0,10,1600,4,gold)
badge(69,53,20)
place((108,51),'Winter Bathhouse',43)
rect(509,40,2,27,(216,197,163))
place((533,54),'room1',29)
place((1555,54),'TABLE TENNIS     /     ENVIRONMENT',18,anchor='rm',tracking=2.05)
rect(48,90,1504,1.5,(215,205,184))
# Soft contact of the cutaway on the warm paper
shadow=overview.getchannel('A')
layer=Image.new('L',page.size)
layer.paste(shadow,(80*S,146*S))
layer=layer.filter(ImageFilter.GaussianBlur(S*15)).point(lambda x: x*.19)
page.paste((40,51,77),(0,0,*page.size),layer)
page.paste(overview,(80*S,120*S),shadow)
rect(0,y2-22,1600,620,(227,236,233))
rect(0,y2-22,1600,2,(197,210,208))
page.paste(load('game').convert('RGB'),(40*S,y2*S))
page.paste(load('detail').convert('RGB'),(1068*S,y2*S))
for x,title in [(544,'Courtside'),(1314,'Stone lantern')]:
    place((x,y2+553),title,23,anchor='mm')
    rect(x-100,y2+553,18,2.5,gold)
    rect(x+82,y2+553,18,2.5,gold)
page.resize((1600,page.height//2),Image.Resampling.LANCZOS).save('out/sheet.png')

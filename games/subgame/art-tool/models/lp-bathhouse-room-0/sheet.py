"""Typeset the presentation sheet from the round-tripped GLB renders."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json
from pathlib import Path
import numpy as np
def read(name):return Image.open('tmp/'+name+'.png').convert('RGBA')
def font(n,i=5):return ImageFont.truetype('Avenir Next.ttc',n,index=i)
def ground(size,top,bottom):
    a=Image.new('RGB',(1,2));a.putdata([top,bottom])
    return a.resize(size,Image.Resampling.BILINEAR)
def place(name,x,y,width,height):
    im=read(name)
    bg=ground(im.size,(191,216,219),(255,246,221))
    bg.paste(im,(0,0),im.getchannel('A'))
    dst.paste(bg.resize((width,height),Image.Resampling.LANCZOS),(x,y))
def letters(text,x,y,sz,spacing=2,right=False,color='#304a71',i=5):
    f=font(sz,i)
    if right:x-=sum(f.getlength(s) for s in text)+spacing*(len(text)-1)
    for s in text:
        draw.text((round(x),y),s,color,f,anchor='lm')
        x+=f.getlength(s)+spacing
blue='#2f4974';amber='#df962e';rule='#d8d1bf'
hero=read('full')
w,h=hero.size
a,b,c,d=hero.getbbox()
H=round((d-b)*1600/w)
top=110
mid=top+H+44
row=mid+630
bottom=row+385
dst=ground((1600,bottom),(251,248,239),(242,236,220))
draw=ImageDraw.Draw(dst)
draw.rectangle([0,0,1600,10],blue)
draw.rectangle([0,10,1600,13],amber)
draw.line([44,88,1556,88],rule,2)
# Match the guest sheet's family crest
mark=Image.new('RGBA',(188,156))
mm=ImageDraw.Draw(mark)
for i,j,r in [(0,0,10),(-16,-11,4),(16,-11,4),(-16,11,4),(16,11,4)]:
    mm.ellipse((94+4*(i-r),78+4*(j-r),94+4*(i+r),78+4*(j+r)),blue)
dst.paste((m:=mark.resize((47,39),Image.Resampling.LANCZOS)),(42,31),m)
draw.text((103,51),'Bathhouse Hall',blue,font(43),anchor='lm')
draw.line([450,53,479,53],amber,3)
draw.text((497,53),'room0',blue,font(29),anchor='lm')
letters('TABLE TENNIS     /     ENVIRONMENT STUDY',1555,54,18,2,True)
# The sole non-model shadow is on the blank sheet, beneath the footprint.
poly=[(round(x*1600),round(y*1050-b*1600/w+top)) for x,y in json.load(open('tmp/render.json'))['outline']]
for blur,dy,tint in ((26,10,42),(8,5,72)):
    sh=Image.new('L',dst.size)
    ImageDraw.Draw(sh).polygon([(x,y+dy) for x,y in poly],tint)
    dst.paste((85,56,34),(0,0,*dst.size),sh.filter(ImageFilter.GaussianBlur(blur)))
thumb=hero.crop((0,b,w,d)).resize((1600,H),Image.Resampling.LANCZOS)
dst.paste(thumb,(0,top),thumb)
draw.rectangle([0,mid-10,1599,bottom],'#e1ece8')
draw.line([0,mid-10,1599,mid-10],'#cddad5',2)
place('reverse',44,mid+12,1512,612)
for col,label in enumerate(['milk','chaya','bucket']):
    x=44+511*col
    place(label,x,row+13,490,324)
    draw.line([x,bottom-22,x+24,bottom-22],amber,3)
    letters(['MILK COUNTER','TATAMI ALCOVE','BATH BENCH'][col],x+38,bottom-23,16,2)
dst.save('out/sheet.png')
dst.resize((1000,round(bottom*1000/1600)),Image.Resampling.LANCZOS).save('tmp/reduced.png')

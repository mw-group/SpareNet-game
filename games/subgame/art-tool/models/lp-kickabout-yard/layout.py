# Assemble the unlit contact sheet. The only shadows added here fall on the paper.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
def load(name):
    a=Image.open('tmp/'+name+'.png').convert('RGBA')
    return a.crop(a.getbbox())
def fit(im,w):
    return im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
def paper(w,h,color):
    y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
    v=4-5*(x**2+y**2)
    return Image.fromarray(np.uint8(np.array(color)+v[...,None]))
def tag(canvas,x,y,title):
    font=ImageFont.load_default(size=48)
    text=Image.new('RGBA',(450,96))
    d=ImageDraw.Draw(text)
    dx=0
    for char in title:
        d.text((dx,0),char,font=font,fill=(65,80,78))
        dx+=d.textlength(char,font=font)+10
    text=text.crop(text.getbbox())
    text=text.resize((text.width//2,text.height//2),Image.Resampling.LANCZOS)
    canvas.paste(text,(x-text.width//2,y-text.height//2),text)
def shadow(canvas,x,y,w,h,amt):
    a=Image.new('L',canvas.size)
    ImageDraw.Draw(a).ellipse((x-w//2,y-h//2,x+w//2,y+h//2),fill=amt)
    canvas.paste((64,51,39),mask=a.filter(ImageFilter.GaussianBlur(h*.57)))
def compose():
    hero=fit(load('show'),1514)
    other=fit(load('play03'),837)
    height=hero.height+111
    h=height+other.height+110
    pic=Image.new('RGB',(1600,h))
    pic.paste(paper(1600,height,(241,239,230)))
    pic.paste(paper(1600,h-height,(217,227,215)),(0,height))
    pic.paste((178,183,170),(0,height-1,1600,height))
    shadowmask=Image.new('L',pic.size)
    shadowmask.paste(hero.getchannel('A'),(44,51))
    pic.paste((64,46,41),mask=shadowmask.filter(ImageFilter.GaussianBlur(14)).point(lambda a:a*.24))
    pic.paste(hero,(43,36),hero)
    pic.paste(other,(40,height+36),other)
    tag(pic,800,height-37,'YARD')
    tag(pic,458,h-37,'YARD')
    for i,x in enumerate([1065,1401]):
        b=fit(load('ball'+str(i+1)),287)
        y=height+112
        shadow(pic,x,y+284,298,28,45)
        shadow(pic,x,y+285,159,18,83)
        shadow(pic,x,y+284,97,13,152)
        pic.paste(b,(x-143,y),b)
    tag(pic,1232,h-37,'BALL')
    pic.save('out/sheet.png')
if __name__=='__main__':compose()

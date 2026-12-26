"""Make the whole unlit plate from the two finished GLBs in one pass."""
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from panfile import ROOT, OUT, NAMES
from render import Renderer,INSIDE,OUTSIDE

W,H = 1600,3940
INK = (50,43,40)
MUTED = (102,86,74)


def paper(height):
    # A quiet, warm paper ground. Haze is a straight 60% paper blend
    # in display space, identical in both perspective views.
    rng=np.random.default_rng(178)
    tooth=rng.standard_normal((height,W),dtype='f')*.92
    for step,weight in ((3,.58),(10,.58),(60,.62),(187,.55)):
        coarse=rng.standard_normal((1+height//step,1+W//step),dtype='f')
        tooth+=np.asarray(Image.fromarray(coarse).resize((W,height),Image.Resampling.BICUBIC))*weight
    return Image.fromarray(np.uint8(np.clip(tooth[:,:,None]+np.array([247.5,241,236.5],'f'),0,255)))


def compose():
    near,far=[Renderer(n) for n in NAMES]
    sheet=paper(H)
    draft=ImageDraw.Draw(sheet)
    def place(im,x,y,haze=False):
        alpha=im.getchannel('A')
        if haze:
            alpha=alpha.point(lambda a:round(a*.4))
        sheet.paste(im,(x,y),alpha)
    def label(x,y,text,size,align='ls',color=INK):
        draft.text((x,y),text,font=ImageFont.load_default(size=size),fill=color,anchor=align)
    def line(y,lo=64,hi=1536):
        draft.line((lo,y,hi,y),fill=(165,146,131),width=1)

    # The comparison inset is cut from the finished mist view itself.
    # Same camera, texture sampling, grain and contrast.
    place(near.draw(W,810,-81,35,aa=3,**OUTSIDE),0,0,True)
    detail=sheet.crop((240,157,1350,567))
    label(64,728,'The High Pan',77)
    label(1536,686,'40 m outside the rim',32,'rs')
    label(1536,728,'178 m below the rim     ·     35° up     ·     60% haze',23,'rs',MUTED)
    line(783)
    label(64,843,'field-pan.jpg',28)
    label(784,843,'Reference',22,'rs',MUTED)
    label(816,843,'sw-highpan',28)
    label(1536,843,'Ground view detail     ·     60% haze',22,'rs',MUTED)
    ref=Image.open(ROOT/'refs'/'field-pan.jpg').convert('RGB')
    for x,tile in [(64,ref),(816,detail)]:
        sheet.paste(tile.resize((720,266),Image.Resampling.LANCZOS),(x,869))

    line(1190)
    label(64,1266,'sw-highpan',38)
    label(1536,1263,'Below the city     /     Unlit',24,'rs',MUTED)
    place(near.draw(W,890,-88,24,span=326,focus=39,aa=3),0,1274)
    for x,model,name in [(0,near,'sw-highpan'),(800,far,'sw-highpan-far')]:
        line(2192,x+64,x+736)
        label(x+64,2262,name,34)
        label(x+736,2260,f'{len(model.tris)} triangles',23,'rs',MUTED)
        place(model.draw(800,290,-88,2.5,span=348,focus=44,aa=3),x,2293)
        place(model.draw(800,672,-88,65,span=348,focus=21,aa=3),x,2572)

    line(3275,0,W)
    place(near.draw(W,664,90,25,aa=3,**INSIDE),0,3276,True)
    label(64,3870,'60 m inside the rim',32)
    label(1536,3870,'25° up     ·     60% haze',23,'rs',MUTED)
    sheet.save(OUT/'sheet.png')


if __name__=='__main__':
    compose()

import sys
from PIL import Image
def thumb(img,w,h):
    img.thumbnail((w,h),Image.Resampling.LANCZOS)
    return img
def ref(name):
    return Image.open('refs/'+name+'.jpg')
for name in sys.argv[1:]:
    img=Image.open('tmp/'+name+'.png').convert('RGBA')
    img=thumb(img,1450,1590)
    w,h=img.size
    bg=Image.new('RGB',(w+354,max(995,h)),(217,214,205) if name not in ['relics','memory'] else (47,44,42))
    bg.paste(img,(0,0),img)
    y=0
    for k,box in [('foundry',None),('ink-a',None),('style-ink',(0,395,1260,1090)),('sheet',(0,775,1090,1397)),('foundry',(990,100,1660,470))]:
        r=ref(k)
        if box:r=r.crop(box)
        r=thumb(r,354,260)
        bg.paste(r,(w,y))
        y+=r.height+2
    bg.save('tmp/check-'+name+'.jpg',quality=93)

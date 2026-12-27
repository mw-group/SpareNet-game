"""Lay out the unlit Blender renders. This script never modifies a material or texture."""
from audit import *
from PIL import ImageFont
paper=(233,228,219)
ink=(51,46,43)
mute=(102,92,84)
rules=(164,151,137)
width=1600
def font(sz):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',sz)
pages=[]
def header(n,title):
    im=Image.new('RGB',(width,82),paper)
    d=ImageDraw.Draw(im)
    d.line([35,16,1565,16],rules)
    d.text((36,48),n,font=font(18),fill=mute,anchor='lm')
    d.text((101,48),title,font=font(24),fill=ink,anchor='lm')
    d.text((1563,48),'THE HIGH PAN    /    VII',font=font(15),fill=mute,anchor='rm')
    pages.append(im)
def scene(file,color):
    image=Image.open('tmp/'+file+'.png')
    dest=Image.new('RGB',image.size,color)
    dest.paste(image,mask=image.getchannel(3))
    pages.append(dest)
def grid(far):
    source=Image.open('tmp/'+('distant' if far else 'close')+'.png')
    rows=[['robe-a','robe-b'],['window-shut','mat'],['knot-taut','knot-slack','lamphook']]
    if not far:rows=[['robe-a'],['robe-b']]+rows[1:]
    rowHeight=264 if far else 400
    rw=1515 if far else 1548
    h=source.height/len(rows)
    color=(225,219,210) if far else paper
    for i,labels in enumerate(rows):
        region=source.crop((0,round(i*h),source.width,round((i+1)*h)))
        region=region.resize((rw,rowHeight),Image.Resampling.LANCZOS)
        im=Image.new('RGB',(width,rowHeight+61),color)
        im.paste(region,((width-rw)//2,0),region)
        d=ImageDraw.Draw(im)
        for j,tag in enumerate(labels):
            face=font(16 if far else 19)
            word='sw-'+tag+('-far' if far else '')
            center=width*.5+rw*((j+.5)/len(labels)-.5)
            w=rw/len(labels)*.5-19
            margin=d.textlength(word,font=face)*.5+25
            y=rowHeight+23
            d.text((center,y),word,anchor='mm',font=face,fill=ink)
            for k in [-1,1]:
                d.line([center+k*margin,y,center+k*w,y],(187,176,163))
        pages.append(im)
header('01','The tethered street')
scene('street',(243,237,229))
header('02','The shuttered room')
scene('room',paper)
header('03','Close views')
grid(False)
header('04','Distance models')
grid(True)
full=Image.new('RGB',(width,sum(im.height for im in pages)),paper)
top=0
for im in pages:
    full.paste(im,(0,top))
    top+=im.height
full.save(out/'sheet.png',compress_level=6)
full.resize((800,round(full.height/2)),Image.Resampling.LANCZOS).save('tmp/proof.png')
# Place the supplied images beside the render proofs without altering the originals.
proof=Image.new('RGB',(1600,full.height//2),paper)
proof.paste(Image.open('tmp/proof.png'))
def beside(file,rect,y):
    im=Image.open('refs/'+file+'.jpg')
    if rect:im=im.crop(rect)
    im.thumbnail((800,600))
    proof.paste(im,(800,y))
beside('highpan',None,41)
beside('highpan-2',None,550)
beside('highpan',(0,0,778,376),1030)
beside('sheet',(0,1830,1600,2780),1490)
beside('sheet',(0,3480,1600,4107),2024)
proof.save('tmp/comparison.jpg',quality=94)
print(full.size)

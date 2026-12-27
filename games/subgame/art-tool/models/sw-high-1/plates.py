from sheet import *
import hashlib
from collections import defaultdict
base=Path('tmp')
def compare(name,im):
    w=1440
    c=Image.new('RGB',(w,215+int(w*im.height/im.width)),paper)
    c.paste(reference(w,215),(0,0))
    c.paste(im.resize((w,c.height-215),Image.Resampling.LANCZOS),(0,215))
    c.save(base/(name+'-proof.jpg'),quality=94)
def title(d,x,y,s,size,fill=ink,anchor='lm'):
    d.text((x,y),s,font=ImageFont.load_default(size=size),fill=fill,anchor=anchor)
def head(d,y,n,label):
    d.line((33,y+11,1567,y+11),fill=(160,150,142),width=1)
    title(d,36,y+40,n,19,(120,107,94))
    title(d,100,y+40,label,23)
    title(d,1561,y+39,'THE HIGH PAN    /    VII',15,(104,93,83),'rm')
def caption(d,x,y,width,name):
    title(d,x+width/2,y,name,19)
def items(doc,d,y,n,x,w,h,far=False):
    angles={'winch':[(23,10),(235,18)],'basket':[(18,18),(202,34)],
        'high-door':[(18,-10),(212,11)],'high-leaf':[(19,10),(206,13)],
        'ring':[(18,19),(228,22)],'broom':[(14,12),(212,16)],
        'rimrail':[(20,12),(214,19)],'rimgap':[(18,21),(213,24)]}
    id=n+('-far' if far else '')
    for k,(a,e) in enumerate(angles[n]):
        pic=single(id,a,e,w//2,h,2,paper,.90 if far else .925)
        doc.paste(pic,(x+k*(w//2),y))
    yy=y+h+16
    title(d,x+w*.5,yy,'sw-'+id,16 if far else 19,anchor='mm')
    length=65+len(id)*3.45
    for a,b in [(x+12,x+w*.5-length),(x+w*.5+length,x+w-12)]:
        if b>a:d.line((a,yy,b,yy),fill=(191,183,171))
def assemble():
    doc=Image.new('RGB',(1600,4750),paper)
    d=ImageDraw.Draw(doc)
    head(d,3,'01','The winding room')
    doc.paste(Image.open(base/'room.png'),(0,72))
    head(d,922,'02','The rim')
    doc.paste(Image.open(base/'rim.png'),(0,992))
    head(d,1773,'03','Close views')
    y=1841
    for i,(l,r,h,w) in enumerate([('winch','basket',370,948),('high-door','high-leaf',424,796),('ring','broom',366,818),('rimrail','rimgap',288,781)]):
        items(doc,d,y,l,22,w,h)
        items(doc,d,y,r,22+w,1556-w,h)
        y+=h+62
        print('close pair',i,flush=True)
    head(d,y,'04','Distance models')
    y+=72
    for row in range(2):
        for col in range(4):
            items(doc,d,y,names[row*4+col],20+col*390,390,184,True)
        y+=248
    doc=doc.crop((0,0,1600,y+2))
    doc.save('out/sheet.png',compress_level=3)
    doc.thumbnail((950,2600))
    compare('sheet',doc)
def scenes(ss):
    room_maps()
    for fn in room,rim:
        now=time.time()
        im=fn(ss);im.save(base/(fn.__name__+'.png'),compress_level=2)
        compare(fn.__name__,im)
        print(fn.__name__,time.time()-now,flush=True)
if __name__=='__main__':
    read()
    if 'parts' not in sys.argv:scenes(1 if 'draft' in sys.argv else 2)
    if not 'draft' in sys.argv: assemble()
    if not "draft" in sys.argv:
        from check import notes
        notes()

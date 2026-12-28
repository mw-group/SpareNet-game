"""Assemble the Blender renders, with type and ground shadows at sheet resolution."""
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np
import json,sys
aa=2
W,H=1600,1024
def rect(box):return tuple(round(f*aa) for f in box)
ink='#142b49'
red='#ea3531'
honey='#ffb827'
paper='#fbf5e7'
def palette(colors,axis):
    c=np.array([x[1] for x in colors])
    return np.stack([np.interp(axis,[x[0] for x in colors],chan) for chan in c.T],axis=-1)
def base():
    y,x=np.mgrid[:H,:W]
    bg=palette([(0,[246,243,233]),(315,[255,253,244]),(535,[247,242,230]),(645,[234,226,210]),(646,[30,50,78]),(1024,[14,28,49])],y)
    bg-=((x-800)**2/800**2)[:,:,None]*np.array([3,3,1])
    return Image.fromarray(bg.astype('uint8')).resize((W*aa,H*aa),Image.Resampling.BICUBIC).convert('RGBA')
im=base()
def label(x,y,text,sz,color,tracking,align='center'):
    font=ImageFont.load_default(size=int(sz*aa))
    w=sum(font.getlength(ch) for ch in text)+(len(text)-1)*tracking*aa
    x=x*aa-{'center':w*.5,'right':w,'left':0}[align]
    d=ImageDraw.Draw(im)
    for ch in text:
        if ch=='×':
            c=x+font.getlength(ch)/2
            for s in [-1,1]:d.line((c-4*aa,(y-4*s)*aa,c+4*aa,(y+4*s)*aa),fill=color,width=3)
        else:d.text((x,(y-sz*.66)*aa),ch,font=font,fill=color)
        x+=font.getlength(ch)+tracking*aa
def logo():
    d=ImageDraw.Draw(im)
    for i in range(3):
        d.rounded_rectangle(rect((40+11*i,56+10*i,95,62+10*i)),3*aa,fill=red)
    d.ellipse(rect((66,34,136,104)),fill=ink)
    d.ellipse(rect((72,40,130,98)),fill=honey)
    d.polygon([rect(p) for p in [(91,51),(111,51),(111,56),(108,59),(109,69),(114,73),(114,76),(103,76),(101,93),(99,76),(88,76),(88,73),(93,69),(94,59),(91,56)]],fill=ink)
    def racing(coords,fill=ink):
        d.polygon([rect((146+u+(44-v)*.21,46+v)) for u,v in coords],fill=fill)
    racing([(0,0),(36,0),(42,6),(42,24),(35,31),(16,31),(16,46),(0,46)])
    racing([(16,11),(26,11),(28,13),(28,18),(26,20),(16,20)],'#f6f3e9')
    racing([(47,0),(63,0),(63,46),(47,46)])
    racing([(69,0),(89,0),(98,17),(107,0),(127,0),(127,46),(112,46),(112,20),(102,39),(94,39),(84,20),(84,46),(69,46)])
def shadow(x,y,w,height,power,soft,shade):
    c=Image.new('RGBA',(int((w+soft*8)*aa),int((height+soft*8)*aa)))
    d=ImageDraw.Draw(c)
    d.ellipse(rect((soft*4,soft*4,w+soft*4,height+soft*4)),fill=shade+(round(power*255),))
    c=c.filter(ImageFilter.GaussianBlur(soft*aa))
    im.alpha_composite(c,(int(aa*x-c.width/2),int(aa*y-c.height/2)))
def place(tile,x,baseline,h,sw,power):
    clip=tile.crop(tile.getbbox())
    w=int(h*clip.width/clip.height)
    clip=clip.resize((w*aa,h*aa),Image.Resampling.LANCZOS)
    if baseline>660:
        shadow(x,895,sw,14,power*.86,8,(4,11,21))
    else:
        shadow(x,baseline+2,sw,21,.21,12,(90,61,44))
        shadow(x,baseline+1,sw*.75,6,power,4.5,(53,42,34))
    im.alpha_composite(clip,rect((x-w*.5,baseline-h)))
def tiles(name,n,m):
    strip=Image.open('tmp/'+name+'.png').convert('RGBA')
    w,h=strip.width//n,strip.height//m
    for i in range(n*m):
        x,y=i%n*w,i//n*h
        yield strip.crop((x,y,x+w,y+h))
def compose(ntri):
    d=ImageDraw.Draw(im)
    logo()
    d.line(rect((320,69,937,69)),fill='#c1b89e',width=aa)
    label(1550,69,f'{ntri:,} TRIANGLES     /     1024 × 1024 RGB     /     UNLIT',17,ink,2,'right')
    columns=[(175,402,260),(557,402,398),(942,402,261),(1320,416,356)]
    for j,(tile,(x,h,sw),text) in enumerate(zip(tiles('turn',2,2),columns,['FRONT','SIDE','BACK','THREE QUARTERS'])):
        place(tile,x,552,h,sw,.25 if j!=3 else .18)
        label(x,599,text,17,'#35485a',3.2)
    for x,w,color in [(0,1600,red),(0,283,honey),(283,24,ink)]:
        d.rectangle(rect((x,643,x+w,650)),fill=color)
    moments=json.load(open('tmp/moments.json'))
    for j,(tile,(clip,f,_,_)) in enumerate(zip(tiles('motions',3,2),moments)):
        x=149+j*260
        place(tile,x,895 if j!=2 else 880,212 if j!=2 else 207,184,.63 if j!=2 else .35)
        label(x,937,clip.upper(),19,'#fff6e2',3.1)
        label(x,968,f'{f/24:.2f} s',15,'#ffca61',1.4)
    im.resize((W,H),Image.Resampling.LANCZOS).convert('RGB').save('out/sheet.png')
compose(int(sys.argv[1]))
proof=Image.new('RGB',(3*576,416))
for i in range(3):
    proof.paste(Image.open('tmp/chase'+str(3+i)+'.png'),(i*576,0))
proof.save('tmp/distance.png')

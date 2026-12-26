"""Lay out one sheet in a single run, entirely from the two written GLBs."""
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from studio import Studio
from robe_glb import OUTPUT

WIDTH=1600
DARK=(42,40,38)
INK=(56,53,50)
WHITE=(243,240,233)
HEIGHT=3054

def paper(tone):
    return (tone+3,tone,tone-6)

def text(page,word,x,y,size=15,color=INK,tracking=2,align='center',weight=5):
    try:
        font=ImageFont.truetype('Avenir Next.ttc',size,index=weight)
    except OSError:
        font=ImageFont.load_default(size)
    length=sum(font.getlength(g) for g in word)+tracking*(len(word)-1)
    if align=='center':
        x-=length/2
    elif align=='right':
        x-=length
    draw=ImageDraw.Draw(page)
    for g in word:
        draw.text((round(x),round(y)),g,fill=color,font=font,anchor='lm')
        x+=font.getlength(g)+tracking

def place(page,image,x,y,contact=False):
    w,h=image.size
    left=x-w//2
    if contact:
        # Small non-directional contact wash on the background only.
        alpha=np.asarray(image.getchannel('A'))
        floor=np.flatnonzero(np.max(alpha,axis=1)>96)[-1]
        p=np.flatnonzero(np.max(alpha[floor-int(.018*h):floor+1],axis=0)>149)
        mid=(p.min()+p.max())*.5
        radius=max(h*.075,(p.max()-p.min())*.5)
        hh=int(.033*h)
        v,u=np.mgrid[-hh:hh,-w//2:w//2]
        blur=np.exp(-((u+w/2-mid)/(radius*1.26))**2-(v/(.0108*h))**2)
        core=np.exp(-((u+w/2-mid)/(radius*1.2))**4-(v/(.0037*h))**2)
        shadow=Image.fromarray((blur*29+core*33).astype('u1'))
        page.paste((28,26,23),(left,y+floor-hh,left+w,y+floor+hh),shadow)
    page.paste(image,(left,y),image)

def show(target='out/sheet.png',aa=3):
    studio=Studio(OUTPUT)
    page=Image.new('RGB',(WIDTH,HEIGHT),paper(201))
    def ground(x,y,w,h,color):
        page.paste(color,(x,y,x+w,y+h))
    ground(0,0,1600,66,DARK)
    text(page,'THE READER',38,34,30,WHITE,4,'left')
    text(page,'SW   /   ROBE',1562,34,17,WHITE,3,'right')
    # Five matched views, from straight ahead to straight behind.
    for j,(angle,label) in enumerate(zip((0,45,90,135,180),('FRONT','45°','90°','135°','BACK'))):
        x=160+320*j
        im=studio.view(320,676,angle,4,1.944,aa=aa)
        place(page,im,x,72,True)
        text(page,label,x,759,15,INK,2.2)
    # 5 m, 20 degrees down, focal length 46 mm on a 27 mm high gate.
    # Same lens, aim, resolution and pose across the entire row.
    top=786
    for j,(angle,name,bg,fg) in enumerate([
          (180,'BLACK',(0,0,0),WHITE),(180,'GREY',(129,128,126),DARK),
          (180,'PAPER',(240,238,232),INK),(-135,'135°',paper(167),INK),
          (-90,'90°',paper(167),INK),(-45,'45°',paper(167),INK)]):
        x=round(j*1600/6)
        w=round((j+1)*1600/6)-x
        ground(x,top,w,387,bg)
        im=studio.view(264,390,angle,20,5*27/46,(0,.94,0),distance=5,aa=aa)
        place(page,im,x+w//2,top-12)
        text(page,name+'   /   5 m',x+w//2,top+351,14,fg,1.65)
    # Turned portrait, worn back and build-up under the cloth shoe.
    top=1173
    for x,width,bg,angle,elev,span,center in [
      (0,528,paper(142),-11,4,.517,(0,1.593,.045)),
      (528,576,paper(114),174,10,.749,(0,1.13,-.14)),
      (1104,496,paper(152),147,7,.403,(.028,.147,.026))]:
        ground(x,top,width,364,bg)
        im=studio.view(width,364,angle,elev,span,center,aa=aa)
        place(page,im,x+width//2,top)
    # Poses are sampled directly from the reference, including the cloth tracks.
    top=1537
    ground(0,top,1600,712,paper(179))
    clips=[('ready',18,-36,7),('run',16,-59,8),('roll',8,62,13),
           ('heavy',23,-54,6),('climb',9,149,10),('sit-down',37,47,10)]
    for j,(clip,frame,angle,elev) in enumerate(clips):
        studio.pose(clip,frame)
        x=267+533*(j%3)
        y=top+356*(j//3)
        im=studio.view(500,317,angle,elev,margin=1.13,aa=aa)
        place(page,im,x,y+3)
        text(page,clip.upper().replace('-',' '),x,y+330)
    top=2249
    ground(0,top,1600,424,paper(210))
    names=['HEAD','BODY','ARMS','LEGS']
    for j,(name,angle) in enumerate(zip(names,(14,159,-19,36))):
        studio.pose(swap=j)
        x=200+400*j
        im=studio.view(392,376,angle,3,1.957,aa=aa)
        place(page,im,x,top+4,True)
        text(page,'HERO   +   '+name,x,top+394)
    top=2673
    ground(0,top,1600,HEIGHT-top,paper(113))
    for j,(name,angle) in enumerate(zip(names,(-24,162,64,151))):
        studio.pose(solo=j)
        x=200+400*j
        im=studio.view(382,318,angle,6,margin=1.145,aa=aa)
        place(page,im,x,top+9)
        text(page,'ROBE-'+name,x,top+346,15,WHITE,2.2)
    page.save(target)
    print('Rendered',target,page.size)
if __name__=='__main__':
    show()

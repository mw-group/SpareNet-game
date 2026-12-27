"""Camera proofs at two distances with a constant focal length. The prints use sRGB straight from the GLB."""
from proof import view,Image,ImageDraw,ImageFont
import numpy as np
from functools import lru_cache
@lru_cache(None)
def font(family,size,index):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+family+'.ttc',size,index)
def type_at(text,x,y,size=16,ink=36,tracking=1.45,align=.5,weight=0,family='GillSans'):
    f=font(family,size,weight)
    lens=[f.getlength(c)+tracking for c in text]
    x-=align*(sum(lens)-tracking)
    for c,w in zip(text,lens):
        pen.text((round(x),int(y)),c,font=f,fill=ink,anchor='ls')
        x+=w
def rect(x,y,x2,y2,c):
    pen.rectangle((int(x),y,int(x2)-1,y2-1),fill=c)
def strip(y,title,info):
    rect(0,y,1600,y+44,34)
    type_at(title,29,y+28,17,245,2.5,0,4)
    type_at(info,1571,y+28,16,214,1.45,1)
def paste(x,y,im):
    paper.paste(im.convert('L'),(round(x-im.width/2),round(y-im.height)),im.getchannel('A'))
def stamp(x,y,w,h,im):
    if w<im.width or h<im.height:
        
        im.thumbnail((w,h),Image.Resampling.LANCZOS)
    paste(x,y,im)
def man(x,y,h,tone):
    # outline on the same plane as the actor's origin, adult proportions
    side=[(0,0),(12,1),(20,8),(23,18),(22,29),(24,29),(23,36),(19,40),(17,45),(13,48),(13,56),
    (23,62),(41,67),(49,74),(53,89),(55,111),(61,132),(66,144),(69,168),(73,178),(74,195),
    (71,204),(66,205),(62,191),(59,194),(58,188),(59,174),(46,148),(43,132),(37,120),(32,105),
    (30,129),(34,151),(37,177),(36,203),(31,240),(30,256),(33,267),(33,290),(27,322),(27,343),
    (33,352),(34,359),(27,360),(13,360),(11,355),(12,330),(8,296),(9,277),(9,257),(3,228),(0,204)]
    body=side+[(-a,b) for a,b in reversed(side)]
    k=4;w=round(h*.46)
    mask=Image.new('L',(w*k,(h+6)*k),0)
    line=ImageDraw.Draw(mask)
    line.line([(round(k*(w/2+a*h/360)),round(k*(3+b*h/360))) for a,b in body],fill=255,width=round(k*(1.25+.004*h)),joint='curve')
    mask=mask.resize((w,h+6),Image.Resampling.LANCZOS)
    paper.paste(tone,(round(x-w/2),int(y-h-3),round(x-w/2)+w,int(y+3)),mask)
def layout():
    global paper,pen
    paper=Image.new('L',(1600,2884),186);pen=ImageDraw.Draw(paper)
    rect(0,0,1600,89,26)
    type_at('THE SWEEPER',31,62,51,248,4,0,0,'Baskerville')
    type_at('WHITE CITY     /     THE HIGH ROAD',1567,35,17,240,2.2,1,4)
    type_at('2.60 m      •      2,381 TRIANGLES      •      1,024²      /      UNLIT',1567,66,15,194,1.52,1)
    for az,x,word in [(0,221,'FRONT'),(90,580,'PROFILE'),(180,940,'BACK'),(318,1364,'THREE QUARTERS')]:
        im=view(az,5,ppm=211,ss=4)
        paste(x,679,im)
        type_at(word,x,716,16,39,2.3)
    strip(740,'DISTANCE    /    FRONT AND BACK','3 m    +    10 m      •      HUMAN OUTLINE    1.80 m')
    for j,(bg,ink,caption) in enumerate([(0,211,'INK'),(128,235,'GREY'),(249,57,'PAPER')]):
        x=[0,533,1067][j]
        rect(x,784,x+534,1548,bg)
        for row,angle in enumerate([0,180]):
            y=809+371*row;floor=y+327
            for dist,pos,ref in [(3,166,356),(10,453,512)]:
                ppm=314/dist
                im=view(angle,0,ppm=ppm,distance=dist,ss=5)
                paste(x+pos,floor,im)
                man(x+ref,floor,round(ppm*1.80),[140,191,137][j])
                type_at(str(dist)+' m',x+pos,floor+25,15,ink,1)
        type_at(caption,x+450,824,15,ink,2.1)
    strip(1548,'SILHOUETTE','BELL     /     WRIST     /     TAPES')
    rect(0,1592,1600,1867,231)
    for az,x in [(0,103),(45,298),(90,467),(135,638),(180,831)]:
        im=view(az,5,ppm=92,ss=4)
        paper.paste(0,(x-im.width//2,1729-im.height//2,x-im.width//2+im.width,1729-im.height//2+im.height),im.getchannel('A'))
    for i,(angle,el,pix,dx,dy,background) in enumerate([(0,1,390,0,0,143),(-11,4,503,-31,675,86),(178,4,345,0,197,177)]):
        im=view(angle,el,ppm=pix,ss=3)
        w=[224,226,222][i]
        x=[928,1152,1378][i]
        rect(x,1592,x+w,1867,background)
        left=im.width//2-w//2+dx
        detail=im.crop((left,dy,left+w,dy+275))
        paper.paste(detail.convert('L'),(x,1592),detail.getchannel('A'))
    strip(1867,'RANGE OF MOTION','BOARD     1.90    ×    0.30    ×    0.14 m')
    rect(0,1911,1600,2210,198)
    for act,az,x,w,desc in [('draw',59,103,192,'DRAW IN'),('lean',84,307,207,'LEAN BACK'),('push',84,612,390,'REACH    3.40 m   /   60°'),('lift',45,955,263,'LIFT'),('bow',70,1213,248,'BOW    70°'),('seat',62,1467,243,'SEATED')]:
        im=view(az,7,act,0,ppm=94,ss=4)
        stamp(x,2160,w,240,im)
        type_at(desc,x,2191,15,43,1.7)
    rect(0,2210,1600,2409,158)
    type_at('LEVEL TURN',24,2293,16,25,1.4,0,4)
    type_at('360°',24,2327,25,25,1.2,0)
    for j in range(9):
        im=view(28,24,'lift',j*45,ppm=53,ss=4)
        stamp(218+j*161,2389,154,163,im)
    for j,(act,title,info,az,ts) in enumerate([
        ('waits','WAITS','4.00 s     /     120 FRAMES     /     30 FPS',36,[0,10,22,32,47,62,73,84,94,108]),
        ('sweeps','SWEEPS','1.60 s     /     48 FRAMES     /     30 FPS     •     1.60 m/s',80,[0,5,10,14,19,24,29,34,38,43])]):
        y=2409+238*j
        strip(y,title,info)
        rect(0,y+44,1600,y+238,210 if j==0 else 179)
        for i,t in enumerate(ts):
            x=81+160*i
            im=view(az,6,act,t,ppm=56,ss=5)
            stamp(x,y+208,155,157,im)
            type_at('%02d'%t,x,y+230,14,53,1.2)
    paper.save('out/sheet.png',optimize=True)

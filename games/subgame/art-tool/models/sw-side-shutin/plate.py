"""Mount flat Workbench renders and annotate the actual floor contacts."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from pathlib import Path
import json
ink='#262522';paper='#e4dfd3';light='#f6f1e6';tan='#c9c0b0'
umber='#95462b';green='#386260';copper='#e0aa7f'
width=1600
head=112;cover=632;row=376;foot=head+cover+row*3
canvas=Image.new('RGB',(width,foot+274),paper)
draw=ImageDraw.Draw(canvas)
def rect(x,y,w,h,c):draw.rectangle((x,y,x+w-1,y+h-1),fill=c)
@lru_cache(None)
def font(face,size,style=0):
    for sub in ('','Supplemental/'):
        try:return ImageFont.truetype('/System/Library/Fonts/'+sub+face+'.ttc',size,index=style)
        except OSError:pass
    return ImageFont.load_default(size)
def typeat(x,y,msg,size,c=ink,anchor='lm',face='Avenir Next',style=2,space=0):
    f=font(face,size,style)
    if not space:
        draw.text((x,y),msg,font=f,fill=c,anchor=anchor)
        return
    lengths=[f.getlength(ch)+space for ch in msg]
    x-=(sum(lengths)-space)*{'l':0,'m':.5,'r':1}[anchor[0]]
    for ch,w in zip(msg,lengths):
        draw.text((round(x),y),ch,font=f,fill=c,anchor='lm');x+=w
def label(x,y,msg,c=ink,align='m',size=14,space=2):
    typeat(x,y,msg,size,c,align+'m',space=space)
def mount(name,x,y,ss=3,dark=False):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    im=im.resize((im.width//ss,im.height//ss),Image.Resampling.LANCZOS)
    if dark:canvas.paste('black',(x,y,x+im.width,y+im.height),im.getchannel('A'))
    else:canvas.paste(im,(x,y),im)
def ground(x,y,r,depth=7,opacity=100):
    shadow=Image.new('L',(int(2*r+8*depth),int(8*depth)))
    d=ImageDraw.Draw(shadow);cx,cy=shadow.width//2,shadow.height//2
    d.ellipse((cx-r,cy-depth*.6,cx+r,cy+depth*.6),opacity)
    shadow=shadow.filter(ImageFilter.GaussianBlur(depth*.76))
    x,y=int(x-cx),int(y-cy)
    canvas.paste(ink,(x,y,x+2*cx,y+2*cy),shadow)
rect(0,0,width,head,ink)
typeat(49,59,'The Shut-in',72,light,'lm','Baskerville',0)
label(1551,40,'LOCOMOTION   /   03 LOOPS',light,'r',18,3.2)
label(1551,76,'1.30 S      ·      39 FRAMES      ·      30 FPS',copper,'r',14,1.8)
for x,name in [(169,'FRONT'),(472,'SIDE'),(751,'BACK'),(1060,'THREE QUARTERS')]:
    label(x,head+606,name)
for x,w in [(105,32),(286,35),(398,48),(548,48),(707,33),(778,33),(969,38),(1121,42)]:
    ground(x,head+575,w,7,110)
mount('turn',0,head,2)
rect(1260,head,340,cover,'#c2bdaf')
mount('detail',1260,head)
mount('range',1260,head+348)
label(1517,head+394,'GAME VIEW',ink,'m',14,1.6)
label(1517,head+418,'UNLIT',ink,'m',12,1.8)
label(1370,head+606,'4.15 M',ink,'m',14,1.3)
label(1517,head+606,'8 M',ink,'m',14,1.3)
contacts=json.loads(Path('tmp/contacts.json').read_text())
for j,(action,orient,speed,length) in enumerate([('walk-left','+X','0.90','1.17'),('walk-right','−X','0.90','1.17'),('walk','+Z','1.20','1.56')]):
    y=head+cover+row*j
    rect(0,y,1600,64,ink)
    label(51,y+34,'0'+str(j+1),copper,'l',15)
    typeat(105,y+34,action,40,light,'lm','Baskerville',2)
    label(1548,y+34,f'{orient}        /        {speed} M/S        /        {length} M PER LOOP',light,'r',15,1.5)
    rect(0,y+64,1600,row-64,['#ece8de','#ded8cb','#ece8de'][j])
    for i in range(12):
        x=118+124*i
        ground(x,y+301,44,3,80)
    mount('film'+str(j),0,y+64)
    # Each thumbnail sits at the midpoint of 1/12 of a cycle.
    for i in range(13):
        x=56+124*i
        rect(x,y+310,1,8 if i%3==0 else 4,'#948879')
    for a,k in enumerate('LR'):
        yy=y+327+a*20
        hue=[umber,green][a]
        label(33,yy,k,hue,'m',14,0)
        rect(56,yy-1,1488,2,'#c4bdad')
        for start,end in contacts[action][k]:
            left=56+round(1488*start/39);right=56+round(1488*end/39)
            rect(left,yy-4,right-left,8,hue)
rect(0,foot,1600,54,ink)
label(52,foot+28,'MOVING SILHOUETTES',light,'l',15,2)
label(1548,foot+28,'NO HELD WARNINGS',copper,'r',14,2)
rect(0,foot+54,1600,220,'#c9c2b4')
for x in (544,1056):rect(x,foot+73,1,181,'#a49d8e')
mount('shadow',0,foot+54,dark=True)
for i,n in enumerate(contacts):
    typeat(288+i*512,foot+248,n,23,ink,'mm','Baskerville',2)
canvas.save('out/sheet.png')

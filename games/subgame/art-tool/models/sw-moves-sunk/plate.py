"""The delivery sheet. Everything shown, including the warning mattes,
is rasterised from the exported animation tracks and embedded texture."""
from review import *
from PIL import ImageOps
ink=(25,30,32);paper=(229,226,216);grey=(159,167,166);gold=(228,180,103)
W=1600;top=824;step=190
sheet=Image.new('RGB',(W,top+9*step+48),ink)
draw=ImageDraw.Draw(sheet)
def rect(x,y,w,h,fill):
    draw.rectangle((x,y,x+w-1,y+h-1),fill=fill)
def label(x,y,s,sz=16,c=paper,anchor='lm',style='sc',spacing=0):
    if not spacing:
        text(sheet,x,y,s,sz,c,anchor,style)
        return
    f=font(sz,style);adv=[f.getlength(ch)+spacing for ch in s]
    x-={'l':0,'m':.5,'r':1}[anchor[0]]*(sum(adv)-spacing)
    for ch,d in zip(s,adv):
        draw.text((round(x),y),ch,font=f,fill=c,anchor='lm')
        x+=d
def frame(key,t,x,y,w,h,ppm,center,az=0,el=0,aa=2,bg=101,dist=0,matte=False,person=False):
    p,_=play(key,t)
    image=renderframe(p,w,h,ppm,center,az,el,bg=bg,black=matte,aa=aa,
        show='body' if matte or not key else 'wave wake body',ground=None if not key else -.000005,dist=dist)
    if person:hero(image,ppm,center[1],center[2],el,front=az,dist=dist)
    if matte:image=ImageOps.colorize(image,(17,20,20),paper)
    sheet.paste(image,(x,y))
rect(0,0,1600,94,ink)
label(29,50,'THE SUNK',54,paper,style='classic',spacing=5)
label(1570,36,'MOTION STUDY    /    LEAD',21,paper,'rm',spacing=3)
label(1570,66,'09 ACTIONS     •     30 FPS     •     1 996 TRIANGLES     •     UNLIT',14,grey,'rm',spacing=1.8)
# In-game eye line, and the complete reference model for context.
frame('peep',22,0,94,779,411,820,(0,-.538,.081),az=3,el=21,aa=2)
label(22,120,'04    /    PEEP',15,paper,spacing=2)
for i,(w,az,title) in enumerate([(225,0,'FRONT'),(157,90,'SIDE'),(225,180,'BACK'),(214,40,'THREE QUARTER')]):
    x=(779,1004,1161,1386)[i]
    frame(None,0,x,94,w,411,199,(0,-.042 if az==90 else 0,.795),az,bg=187,aa=3)
    label(x+w//2,481,title,13,ink,'mm',spacing=1.5)
rect(0,505,W,43,ink)
label(24,528,'HELD WARNINGS',18,paper,spacing=2.5)
label(1574,528,'SILHOUETTES    /    6 M OVER THE SHOULDER',15,grey,'rm',spacing=1.7)
rect(0,548,W,276,paper)
for i,(name,t) in enumerate([('reach',12),('pull',11)]):
    x=544*i
    frame(name,t,x,548,544,232,293,(0,0,.273 if i else .19),0,19,aa=3,bg=255,dist=6,matte=True)
    label(x+272,796,'0%d     /     %s      +      %.2f S'%(i+1,name.upper(),t/30),15,ink,'mm',spacing=1.7)
rect(544,567,1,235,(179,179,174))
for i,name in enumerate(('reach','pull')):
    frame(name,12-i,1088+i*256,548,256,276,117,(0,-.22,.064),5,39,aa=4,dist=6,person=True)
    label(1104+256*i,571,'0%d'%(i+1),14,paper,style='numbers')
rect(1343,548,1,276,(87,87,87))
# Each row is on one time scale. The short brass marks indicate the hit window.
views={
 'reach':(69,(0,-.018,.145),-6,26),
 'pull':(81,(0,-.015,.226),3,26),
 'hauled':(51,(0,.318,.122),60,36),
 'peep':(153,(0,-.553,.061),0,24),
 'hurt':(85,(0,0,.196),-5,24),
 'open':(57,(.103,-.167,.303),30,49),
 'killed':(66,(0,-.111,-.024),-26,51),
 'rise':(62,(.054,-.143,-.075),28,49),
 'die':(121,(0,-.025,.246),-11,19)}
for j,(name,duration) in enumerate(lengths.items()):
    y=top+j*step
    rect(0,y,W,step,ink)
    label(25,y+22,'%02d'%(j+1),15,grey,style='numbers')
    label(76,y+22,name.upper(),20,paper,spacing=2.8)
    label(1574,y+22,'%.2f S     /     %03d F'%(duration/30,duration),15,paper,'rm',spacing=1.4)
    if j<2:
        a,b=[(.6,.76),(.50,.60)][j]
        label(291,y+22,'HIT     %.2f – %.2f S'%(a,b),14,gold,spacing=1.4)
        rect(0,y+40,W,3,(67,72,72))
        rect(round(W*a*30/duration),y+40,round((b-a)*30/duration*W),3,gold)
    ppm,center,az,el=views[name]
    for i,t in enumerate(np.linspace(0,duration,12)):
        x=round(i*W/12);w=round((i+1)*W/12)-x
        frame(name,t,x,y+43,w,147,ppm,center,az,el,aa=3)
        if i:rect(x,y+43,1,147,(87,87,87))
        rect(x,y+172,w,18,(74,77,77))
        label(x+w//2,y+181,'%.2f'%(t/30),12,(219,219,219),'mm','numbers')
    print('sheet',name,flush=True)
label(24,sheet.height-23,'SW   /   SUNK',14,paper,spacing=2.5)
label(1575,sheet.height-23,'12 SAMPLES PER ACTION      /      TIME IN SECONDS',13,grey,'rm',spacing=1.8)
sheet.save(out/'sheet.png')
sheet.resize((1000,round(sheet.height*.625)),Image.Resampling.LANCZOS).save(tmp/'preview.png')

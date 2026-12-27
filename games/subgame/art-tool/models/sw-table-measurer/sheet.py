"""Assemble unlit contact prints at double resolution."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

s=2
W=1600
start=1344
section=574
bottom=start+3*section
H=bottom+208
ink='#262b2a'
paper='#eeeae0'
smoke='#d5d0c5'
dim='#555952'
ochre='#ab512f'
light='#e8a879'
page=Image.new('RGB',(W*s,H*s),paper)
draw=ImageDraw.Draw(page)
@lru_cache(maxsize=None)
def font(n):
    return ImageFont.load_default(size=int(n*s))
def label(x,y,words,sz=17,color=ink,anchor='l',spacing=1.6,weight=0):
    f=font(sz)
    widths=[f.getlength(c) for c in words]
    length=sum(widths)+spacing*s*(len(words)-1)
    x=x*s-length*{'l':0,'r':1,'m':.5}[anchor]
    for ch,w in zip(words,widths):
        draw.text((round(x),round(s*y)),ch,font=f,anchor='lm',fill=color,stroke_width=weight,stroke_fill=color)
        x+=w+s*spacing
def rect(x,y,w,h,c):
    draw.rectangle((x*s,y*s,(x+w)*s-1,(y+h)*s-1),fill=c)
def get(tag):
    return Image.open('tmp/'+tag+'.png').convert('RGBA')
def image(a,x,y,w,h,crop=False):
    if isinstance(a,str):a=get(a)
    r=(max if crop else min)(w*s/a.width,h*s/a.height)
    a=a.resize((round(a.width*r),round(a.height*r)),Image.Resampling.LANCZOS)
    left=round((a.width-w*s)/2);top=round((a.height-h*s)/2)
    a=a.crop((left,top,left+w*s,top+h*s))
    page.paste(a,(x*s,y*s),a)
def rule(x,y,n,step,c):
    for i in range(n):
        ht=15 if i%10==0 else 10 if i%5==0 else 5
        rect(x+i*step,y,1,ht,c)

# Cover
rect(0,0,W,112,ink)
label(38,56,'THE MEASURER',45,paper,spacing=4,weight=1)
label(1562,56,'table    /    6.00 s    /    30 fps    /    loop',21,paper,'r',1.4)
rule(550,49,35,11,light)
rect(0,112,872,792,smoke)
rect(872,112,728,418,'#98a8a2')
rect(872,530,728,374,'#b9b2a4')
image('portrait',0,112,872,792)
image('gaze',872,112,728,418,True)
image('lap',872,530,728,374,True)
rect(871,112,2,792,paper)
rect(872,529,728,2,paper)

# Turnaround
for x,w,key,title in [(0,383,'front','FRONT'),(383,420,'side','PROFILE'),(803,377,'rear','BACK'),(1180,420,'turn','THREE QUARTERS')]:
    image(key,x,917,w,372)
    label(x+w/2,1305,title,15,dim,'m',2.45)
# Three film strips, wrapped at 3 seconds
film=get('strip')
for k,(view,background) in enumerate([('FRONT','#dfdbd1'),('PROFILE','#c4cec8'),('ABOVE THE PLAYER','#d4cfc3')]):
    y=start+k*section
    rect(0,y,W,58,ink)
    label(34,y+29,'table',26,paper,spacing=1,weight=1)
    label(148,y+30,view,16,light,spacing=2.2)
    right='2.50 m   /   PLAYER HEIGHT  1.80 m' if k==2 else '12 FRAMES   /   0.50 s INTERVAL'
    label(1568,y+30,right,15,paper,'r',1.65)
    rect(0,y+58,W,section-58,background)
    rect(27,y+315,1546,1,paper)
    for i in range(12):
        a=i%6
        j=k*2+i//6
        frame=film.crop((a*383,j*361,(a+1)*383,(j+1)*361))
        x=20+260*a
        top=y+58+(i//6)*258
        image(frame,x,top+2,260,230)
        label(x+130,top+241,f'{i*15:03d}',14,ochre if i==7 else dim,'m',1.9,1 if i==7 else 0)
# This loop has no attack anticipation. Show the unoccluded profile at each sample.
rect(0,bottom,W,208,paper)
rect(0,bottom,W,2,ink)
label(32,bottom+40,'table    /    IDLE SILHOUETTES',17,ink,spacing=1.85)
label(1136,bottom+40,'NO HELD WARNINGS',14,dim,'r')
black=get('black')
mask=black.getchannel('A')
black=Image.new('RGBA',black.size,'black')
black.putalpha(mask)
image(black,21,bottom+55,1128,113)
rule(32,bottom+181,111,10,dim)
rect(1170,bottom,430,208,'#a6b7af')
image('game',1180,bottom+28,410,182)
label(1385,bottom+23,'UNLIT    /    3.50 m',15,ink,'m',2.3)
page.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')

"""Arrange the actual unlit PNG passes, without grading the asset."""
from PIL import Image,ImageDraw,ImageFont
from sequence import selection
import sys
import numpy as np
page=Image.new('RGB',(1600,2972),(200,196,188))
def field(x,y,w,h,color,grain=1.65):
    seed=np.random.default_rng(x+y+46)
    q=np.broadcast_to(np.asarray(color),(h,w,3))+seed.normal(0,grain,(h,w,1))
    page.paste(Image.fromarray(q.clip(0,255).astype('uint8')),(x,y))
def place(name,x,y,w,h,crop=False):
    i=Image.open('tmp/'+name+'.png').convert('RGBA')
    if crop:i=i.crop(i.getbbox())
    i=i.resize((w,h),Image.Resampling.LANCZOS)
    page.paste(i,(x,y),i)
dark=(38,37,35);pale=(239,236,228);label=(63,59,54)
def text(x,y,string,size=15,tracking=2,ink=label,align='left'):
    # supersample lettering, including the widely spaced small capitals
    font=ImageFont.load_default(size=3*size)
    gaps=[round(font.getlength(ch))+tracking*3 for ch in string]
    w=sum(gaps)+4;h=round(1.6*size*3)
    a=Image.new('L',(w,h));d=ImageDraw.Draw(a)
    u=1
    for ch,step in zip(string,gaps):
        d.text((u,3*size),ch,fill=255,font=font,anchor='ls')
        u+=step
    a=a.crop(a.getbbox())
    a=a.resize((round(a.width/3),round(a.height/3)),Image.Resampling.LANCZOS)
    xx=round(x-a.width*{'left':0,'center':.5,'right':1}[align])
    page.paste(ink,(xx,round(y-a.height/2),xx+a.width,round(y-a.height/2)+a.height),a)
def bar(y,title,detail,h=42):
    field(0,y,1600,h,dark,.65)
    text(30,y+h/2,title,17,3,pale)
    text(1570,y+h/2,detail,14,2,pale,'right')
field(0,0,1600,76,dark,.8)
text(31,38,'THE BOWL SETTER',32,4,pale)
triangles=int(sys.argv[1]) if len(sys.argv)>1 else 3500
text(1568,38,f'THE FIRST LAMP     /     {triangles:,} TRIANGLES     /     1024 PX',15,2,pale,'right')
field(0,76,980,730,(199,195,187))
field(980,76,620,730,(154,151,145))
place('three',0,76,980,730)
place('portrait',980,76,620,730)
field(0,806,1600,411,(220,216,207))
for i,(key,k) in enumerate(zip(['front','side','back'],['FRONT','PROFILE','BACK'])):
    x=round((i+.5)*1600/3)
    w,h=[(496,361),(462,372),(478,364)][i]
    place(key,x-w//2,815+(372-h)//2,w,h)
    text(x,1190,k,14,2,label,'center')
bar(1217,'PLAYER VIEW','UNLIT     /     2.5 M     /     EYE HEIGHT  1.58 M')
for x,w,c in [(0,533,(0,0,0)),(533,534,(127,126,124)),(1067,533,(233,230,222))]:
    field(x,1259,w,382,c,0 if x==0 else 1.3)
    # use the same lens and the same framing for all three value tests
    im=Image.open('tmp/meeting.png').convert('RGBA')
    im=im.resize((w,432),Image.Resampling.LANCZOS).crop((0,41,w,423))
    page.paste(im,(x,1259),im)
field(0,1641,1600,311,(157,153,146))
field(0,1641,800,311,(103,102,99))
for x,fn in [(0,'wiping'),(800,'offering')]:
    i=Image.open('tmp/'+fn+'.png').convert('RGBA')
    i=i.resize((800,497),Image.Resampling.LANCZOS).crop((0,104,800,415))
    page.paste(i,(x,1641),i)
for j,(n,frames) in enumerate(selection.items()):
    y=1952+255*j
    detail=['6.0 S    /    LOOP','4.0 S    /    LOOP','2.4 S','1.2 S'][j]
    bar(y,n.upper(),detail+'     /     30 FPS',35)
    field(0,y+35,1600,220,[(187,183,176),(211,207,198)][j%2])
    for i,t in enumerate(frames):
        x=i*200
        im=Image.open('tmp/'+n+str(t)+'.png').convert('RGBA').resize((200,225),Image.Resampling.LANCZOS)
        im=im.crop((0,1,200,221))
        page.paste(im,(x,y+35),im)
        if i:ImageDraw.Draw(page).line((x-1,y+35,x-1,y+254),fill=(158,154,147))
        text(x+9,y+48,str(t).zfill(3),10,1)
page.save('out/sheet.png')


from PIL import Image,ImageDraw,ImageFont
import numpy as np
import json
# Paper, type and the separate contact prints. The renders themselves are unlit.
S=2
W,H=1600,2540
ink=(36,35,33);ivory=(231,227,217);mid=(131,129,125)
page=Image.new("RGB",(W*S,H*S),ivory)
d=ImageDraw.Draw(page)
def box(x,y,w,h,c):d.rectangle((S*x,S*y,S*(x+w)-1,S*(y+h)-1),fill=c)
def label(x,y,txt,sz=16,c=ink,anchor='l',spacing=2):
    font=ImageFont.load_default(size=round(sz*S))
    w=sum(font.getlength(a) for a in txt)+spacing*S*(len(txt)-1)
    x=x*S-{'l':0,'r':w,'m':w/2}[anchor]
    for a in txt:
        d.text((round(x),S*y),a,font=font,fill=c,anchor='lm')
        x+=font.getlength(a)+spacing*S
def render(tag,x,y,w,h,limit=True):
    a=Image.open('tmp/'+tag+'.png').convert('RGBA')
    if limit:
        scale=min(w*S/a.width,h*S/a.height)
        size=(round(a.width*scale),round(a.height*scale))
    else:size=(int(w*S),int(h*S))
    a=a.resize(size,Image.Resampling.LANCZOS)
    page.paste(a,(round((x+w/2)*S-size[0]/2),round((y+h/2)*S-size[1]/2)),a)
def paper(x,y,w,h,value):
    n=np.random.default_rng(15).normal(size=(h*S,w*S,1))
    a=np.array(value)+n*2.15
    page.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(x*S,y*S))
box(0,0,W,82,ink)
label(37,41,'THE MEASURER',36,ivory,spacing=5)
label(1565,42,'sw-measurer    /    3 386 TRIANGLES',16,ivory,'r',2)
paper(0,82,W,688,(211,207,198))
render('hero',26,82,525,639)
render('turn',491,96,618,620)
render('back',1071,78,530,648)
for x,txt in [(254,'FRONT   /   THREE QUARTER'),(800,'PROFILE'),(1334,'BACK')]:label(x,740,txt,14,ink,'m',2.8)
box(0,770,W,162,(82,81,78))
label(32,803,'sw-rope',25,ivory,spacing=2)
label(32,845,'2.00 m',15,ivory)
label(32,878,'120 TRIANGLES',14,ivory)
render('yarn',224,784,970,129)
render('knot',1221,770,379,162,False)
box(0,932,W,51,ink)
label(32,958,'AT ROAD LEVEL',17,ivory)
label(1567,958,'2.50 m    /    EYE HEIGHT   1.60 m    /    UNLIT',15,ivory,'r')
for j,col in enumerate([(0,0,0),mid,(241,238,231)]):
    box(j*370,983,370,442,col)
    render('player',j*370,983,370,442)
box(1110,983,490,442,(153,149,142))
render('portrait',1110,983,490,442,False)
seq=json.load(open('tmp/frames.json'))
for i,(key,frames) in enumerate(seq.items()):
    top=1425+i*278
    box(0,top,1600,40,ink)
    label(32,top+20,key,19,ivory,spacing=3)
    label(1566,top+21,['6.0 s     LOOP','4.0 s     LOOP','2.2 s','1.2 s'][i]+'      /      30 FPS',14,ivory,'r')
    box(0,top+40,1600,238,[(178,174,167),(197,193,185),(146,143,139),(187,183,175)][i])
    render(key,0,top+36,1600,245,False)
    for j,t in enumerate(frames):
        label(13+200*j,top+61,'%03d'%t,12,(69,67,64),spacing=1)
box(0,H-4,W,4,ink)
page.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')

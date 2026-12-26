"""Typeset the proof sheet from unlit Workbench views. No relighting or painted retouching."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
width,height=1600,3474
ink=(40,39,37);paper=(211,207,198);cream=(232,229,220);mid=(136,132,126);pale=(199,195,188)
out=Image.new('RGB',(width,height),paper)
draw=ImageDraw.Draw(out)
def block(x,y,w,h,c):
    draw.rectangle((x,y,x+w-1,y+h-1),c)
def rule(y,color=(140,136,129)):
    draw.line((0,y,width,y),fill=color)
def label(x,y,text,size=14,color=ink,tracking=2,align='center'):
    f=ImageFont.load_default(size=size)
    span=sum(f.getlength(c)+tracking for c in text)-tracking
    x-=span*{'left':0,'center':.5,'right':1}[align]
    for c in text:
        draw.text((round(x),y),c,fill=color,font=f,anchor='lm')
        x+=f.getlength(c)+tracking
def view(name,x,y,w,h,trim=True,bottom=False):
    pic=Image.open('tmp/'+name+'.png').convert('RGBA')
    if trim:pic=pic.crop(pic.getbbox())
    sc=min(w/pic.width,h/pic.height)
    pic=pic.resize((round(sc*pic.width),round(sc*pic.height)),Image.Resampling.LANCZOS)
    out.paste(pic,(round(x-pic.width*.5),round(y-pic.height*(1 if bottom else .5))),pic)
def heading(y,text,right):
    block(0,y,1600,42,ink)
    label(26,y+21,text,16,cream,2,'left')
    label(1574,y+21,right,14,cream,2,'right')
block(0,0,1600,67,ink)
label(32,32,'THE CATCHER',29,cream,4,'left')
label(1568,32,'THE DROPFIELDS    /    1.95 M    /    2 990 TRIANGLES',16,cream,2,'right')
for i,x,t in [(0,238,'FRONT'),(1,568,'PROFILE'),(3,904,'BACK'),(4,1344,'THREE QUARTERS')]:
    view('turn'+str(i),x,588,406,499,bottom=True)
    label(x,612,t)
for i,c in enumerate([(0,0,0),(128,128,128),(240,238,232)]):
    x=round(1600*i/3)
    block(x,636,534,376,c)
    for d,center in [(3,186),(10,422)]:
        view('distance'+str(d),x+center,815 if d==3 else 750,355,365,False)
        label(x+center,991 if d==3 else 817,f'{d} M',14,cream if i<2 else ink)
    view('high',x+422,906,151,101)
    label(x+422,976,'6 M ABOVE',13,cream if i<2 else ink)
block(0,1012,1600,370,(98,96,92))
view('portrait',185,1197,370,370,False)
view('high',708,1189,583,301)
view('highwalk',1150,1183,264,313)
block(1300,1012,300,370,(65,63,60))
pic=Image.open('tmp/palms.png').crop((116,0,748,780)).resize((300,370),Image.Resampling.LANCZOS)
out.paste(pic,(1300,1012),pic)
label(708,1355,'FROM 6 M ABOVE    /    REST',14,cream)
label(1150,1355,'WALK',14,cream)
heading(1382,'RANGE OF MOTION','UNLIT    /    BASE COLOR')
poses=['reach','hug','leap','look','prone']
centres=[130,412,786,1153,1441]
sizes=[226,302,414,268,280]
for n,t,x,w in zip(poses,['REACH','EMBRACE','LEAP','NECK   100°','PRONE'],centres,sizes):
    view(n,x,1589,w,289)
    label(x,1755,t,14)
block(0,1777,1600,208,(172,169,162))
for n,x,w in zip(poses,centres,sizes):
    view(n+'up',x,1871,w,154)
label(800,1967,'FROM 6 M ABOVE',12,ink)
for name,y0,L in [('idle',1985,120),('walk',2366,30)]:
    heading(y0,name.upper()+'    /    '+('4.0 S' if L==120 else '1.0 S    /    2.0 M/S'),str(L)+' FRAMES    /    30 FPS')
    block(0,y0+42,1600,213,pale)
    block(0,y0+255,1600,126 if name=='idle' else 191,(154,151,145))
    for i in range(10):
        x=86+i*158.7
        view(name+str(i),x,y0+135,160,193,False)
        view(name+'up'+str(i),x,y0+(309 if name=='idle' else 341),155,98 if name=='idle' else 175,False)
        label(x,y0+237,str(i*L//10).zfill(3),13,ink,1)
    label(800,y0+(364 if name=='idle' else 428),'FROM 6 M ABOVE',12,ink)
heading(2812,'BOTH SIDES    /    3 M','UNLIT    /    45°   90°   135°')
block(0,2854,1600,461,(193,189,181))
block(0,3315,1600,159,(110,107,102))
for i,angle in enumerate((45,90,135,-45,-90,-135)):
    x=round((i+.5)*1600/6)
    for d,y in [(3,3068),(10,3380)]:
        pic=Image.open('tmp/orbit_%d_%d.png'%(angle,d))
        box=pic.getbbox()
        assert box[1]>0 and box[3]<pic.height
        pic=pic.crop(box)
        pic=pic.resize((round(pic.width*.355),round(pic.height*.355)),Image.Resampling.LANCZOS)
        out.paste(pic,(x-pic.width//2,y-pic.height//2),pic)
    label(x,3292,('LEFT' if angle>0 else 'RIGHT')+'   '+str(abs(angle))+'°')
label(800,3456,'10 M',13,cream)
out.save('out/sheet.png')
out.resize((960,2084),Image.Resampling.LANCZOS).save('tmp/layout.png')

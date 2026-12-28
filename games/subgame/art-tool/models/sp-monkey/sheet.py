"""Lay out unlit, transparent Blender renders for the studio contact sheet."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math,random,json
from pathlib import Path
rng=random.Random(58)
W,H=1600,1616
teal=(17,76,83);ink=(95,70,87);red=(194,60,44);straw=(229,161,109)
def ramp(t,a,b):
    return np.asarray(a)+(np.asarray(b)-a)*np.clip(t,0,1)
rows=[(0,622,551),(622,1100,1017),(1100,1568,1486)]
y,x=np.mgrid[:H,:W];x=x.astype('f');y=y.astype('f')
img=np.empty((H,W,3),'f'); img[:]=(255,239,218)
for i,(top,bot,floor) in enumerate(rows):
    q=np.s_[top:bot,:]
    a=(y[q]-top)/(floor-top)
    on=(255,244,224) if i!=1 else (255,241,224)
    low=(255,212,184) if i!=1 else (253,220,192)
    col=ramp((a**1.5)[:,:,None],on,low)
    col=ramp(np.exp(-((a-.98)/.175)**2)[:,:,None]*.85,col,(228,197,213) if i!=1 else (238,193,187))
    col=ramp(np.maximum(0,(a-.98)*6)[:,:,None],col,(255,237,222))
    img[q]=col+np.sin(x[q]*.007+a*5)[:,:,None]*1.9
    for j in range(4):
        cx=215+390*j
        offset=[0,0,0,0,0,-4,0,-10,0,-7,-6,0][4*i+j]
        strength=.87 if 4*i+j not in (5,6,7,9) else .55
        d=((x[q]-cx)/132)**2+((y[q]-floor-offset)/16)**2
        img[q]=ramp((np.exp(-d)*strength*.57+np.exp(-d*.19)*strength*.22)[:,:,None],img[q],(109,69,112))
img+=np.random.default_rng(56).normal(0,1.37,(H,W,1))
page=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
draw=ImageDraw.Draw(page,'RGBA')
def txt(x,y,string,size,col,anchor='mm',stroke=0):
    font=ImageFont.load_default(size*3)
    bb=font.getbbox(string)
    layer=Image.new('RGBA',(bb[2]-bb[0]+26,bb[3]-bb[1]+26))
    ImageDraw.Draw(layer).text((13-bb[0],13-bb[1]),string,font=font,fill=col,stroke_width=round(stroke*3),stroke_fill=col)
    layer=layer.resize((layer.width//3,layer.height//3),Image.Resampling.LANCZOS)
    page.paste(layer,(int(x-{'m':.5,'l':0,'r':1}[anchor[0]]*layer.width),int(y-layer.height/2)),layer)
def flake(cx,cy,r,col):
    for i in range(6):
        a=math.pi*i/3
        def point(f,g=0):return (cx+r*(math.sin(a)*f+math.cos(a)*g),cy+r*(math.cos(a)*f-math.sin(a)*g))
        for f in (.43,.72):
            for s in (-1,1):draw.line([point(f),point(f+.17,.16*s)],fill=col,width=max(1,round(r*.085)))
        draw.line([point(0),point(1)],fill=col,width=max(1,round(r*.1)))
def star(x,y,r):
    pts=[]
    for i in range(8):
        a=i*math.pi/4;s=r*(.23 if i%2 else 1.)
        pts.append((x+.76*s*math.cos(a),y+s*math.sin(a)))
    draw.polygon(pts,fill=(255,254,237,220))
for i,(top,bot,floor) in enumerate(rows):
    for _ in range(140):
        a=rng.randrange(7,W-8);b=rng.randrange(top+(108 if not i else 38),floor+10)
        r=rng.uniform(.6,2.35);draw.ellipse((a-r,b-r,a+r,b+r),(255,252,243,rng.randint(130,255)))
    for j in range(22):
        star(rng.randrange(5,W-6),rng.randrange(floor-180,floor+17),rng.randrange(4,12))
    if i:
        for q in range(34,W-34,20):draw.line([(q,top+4),(q+10,top+4)],fill=ink+(69,),width=2)
flake(70,56,29,red)
txt(114,54,'Snowball Fight',54,teal,'lm',1.9)
txt(1559,41,'CINNAMON    /    MONKEY',27,teal,'rm',1.)
txt(1559,77,'SHARED RIG     /     21 MOTIONS     /     30 FPS',16,ink,'rm',.45)
takes=json.loads(Path('tmp/takes.json').read_text())
for i,(a,fr,az,el) in enumerate(takes):
    cx=215+i%4*390;row=i//4;floor=rows[row][2]
    pic=Image.open('tmp/show%d.png'%i).convert('RGBA')
    pic=pic.crop(pic.getchannel('A').getbbox())
    # one scale for the four views, then use a little more room for jumps
    maxw=378 if i!=1 else 355;maxh=432 if row==0 else 356
    s=min(maxw/pic.width,maxh/pic.height)
    if i in (4,6,7,9):s=min(s,361/pic.width)
    pic=pic.resize((int(pic.width*s),int(pic.height*s)),Image.Resampling.LANCZOS)
    base=floor+3
    if i>=4:base-=int((maxh-pic.height)*.46)
    page.paste(pic,(cx-pic.width//2,base-pic.height),pic)
    if row==0:
        txt(cx,floor+39,['FRONT','SIDE','BACK','THREE-QUARTER'][i],18,teal,'mm',.6)
    else:
        txt(cx,floor+33,a,26,teal,'mm',.8)
        txt(cx,floor+60,'F%02d'%fr,15,ink,'mm',.45)
draw.line([(40,1569),(1560,1569)],fill=ink+(73,),width=1)
txt(44,1592,'SP-MONKEY',17,teal,'lm',.5)
txt(1557,1592,'UNLIT     /     RED TEAM PREVIEW',16,ink,'rm',.5)
page.save('out/sheet.png',compress_level=6)

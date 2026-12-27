"""Unlit contact print of the delivered binary. Rebuild with python3 sheet.py."""
from proof import *
from PIL import ImageFont
from functools import lru_cache
from math import floor
@lru_cache(None)
def font(face,size):
    return ImageFont.truetype(face+'.ttc',size)
def typeat(x,y,txt,size=16,color='#262521',space=1.5,face='Avenir',align='left'):
    f=font(face,size)
    widths=[f.getlength(a)+space for a in txt]
    width=sum(widths)-space
    if align=='right':x-=width
    if align=='center':x-=width*.5
    for a,w in zip(txt,widths):
        art.text((x,y),a,font=f,fill=color,anchor='ls')
        x+=w
def block(y,bg,h,x=0,w=1600):
    art.rectangle((x,y,x+w-1,y+h-1),fill=bg)
def head(y,title,detail):
    block(y,ink,46)
    typeat(30,y+30,title,17,paper,2.2)
    typeat(1568,y+30,detail,15,paper,1.45,align='right')
def label(x,y,title,color='#383632',size=14):
    typeat(x,y,title,size,color,2,'Avenir','center')
def imprint(p,cx,y,width,height,yaw=0,el=0,s=None,focus=None,black=False,bottom=None,dist=None,aa=3):
    im=r.show(p,(width,height),yaw,el,s,focus,aa,bottom,dist)
    if black:
        frame.paste('#030303',(cx-width//2,y,cx-width//2+width,y+height),im.getchannel('A'))
    else:frame.paste(im,(cx-width//2,y),im)
def sample(name,j):
    ts=g.clips[name][0]
    return g.pose(name,np.argmin(abs(ts*30-j)))[0]
def man(x,y,scale,line):
    # measured outline, crown 1.80m, elbow 1.12m, hip .92m
    edge=[(0,1800),(50,1790),(71,1761),(77,1710),(86,1700),(81,1669),(69,1664),(58,1635),(53,1586),(80,1569),(176,1535),(213,1511),(233,1469),(242,1397),(258,1316),(267,1231),(292,1147),(306,1023),(322,962),(324,899),(300,858),(281,856),(279,929),(269,905),(259,910),(264,963),(250,1003),(221,1089),(207,1150),(203,1207),(175,1273),(163,1338),(142,1215),(146,1144),(159,1083),(175,992),(177,905),(169,827),(155,685),(146,560),(147,504),(159,416),(158,345),(147,244),(147,126),(158,86),(193,33),(194,0),(94,0),(80,27),(85,93),(67,225),(55,307),(56,401),(65,458),(54,526),(33,665),(17,798),(0,844)]
    pol=edge+[(-i,j) for i,j in edge[-2::-1]]
    aa=4;w=int((scale*.81+8));h=int(1.8*scale)+8
    pat=Image.new('RGBA',(aa*w,aa*h));a=ImageDraw.Draw(pat)
    a.line([((w*.5+i*scale*.001)*aa,(h-4-j*scale*.001)*aa) for i,j in pol],fill=line,width=max(4,int(aa*scale*.01)),joint='curve')
    im=pat.resize((w,h),Image.Resampling.LANCZOS)
    frame.paste(im,(x-w//2,y-h+4),im)

ink='#232321';paper='#ece8de'
g=File('out/sw-unsettled.glb')
r=Renderer(g)
P=g.pose()[0]
frame=Image.new('RGB',(1600,3730),paper)
art=ImageDraw.Draw(frame)
block(0,ink,83)
typeat(32,57,'THE UNSETTLED',43,paper,4,'Didot')
typeat(1567,37,'1.75 M    /    2 798 TRIANGLES    /    1 024²',16,paper,1.9,align='right')
typeat(1567,61,'DRIED CLAY     +     WET EARTH',14,'#c1bdae',2.1,align='right')
block(83,'#d8d4cb',680)
for x,w,yaw,cap in [(230,448,0,'FRONT'),(583,240,-90,'PROFILE'),(950,440,180,'BACK'),(1374,444,-38,'THREE QUARTERS')]:
    imprint(P,x,100,w,619,yaw,0,346,aa=3,bottom=614)
    label(x,747,cap)
# Three portraits, from the identical mesh and the same embedded JPEG.
for j,(angle,bg) in enumerate([(0,'#8b877f'),(90,'#a09c94'),(-42,'#77736d')]):
    cx=[267,800,1333][j]
    w=[534,532,534][j]
    block(763,bg,480,cx-w//2,w)
    imprint(P,cx,763,w,480,angle,3,1315,v(-.013,-.107,1.589),aa=4)
block(1243,'#a49e95',331)
block(1243,'#d2cdc2',331,430,743)
block(1243,'#948f87',331,1173,427)
imprint(P,215,1243,430,331,8,3,703,v(-.044,-.045,1.191))
imprint(sample('lies',26),803,1264,702,290,1,17,442)
imprint(P,1387,1243,426,331,158,15,646,v(-.002,.054,1.255))
head(1574,'VALUE AT DISTANCE','3 M   /   10 M                     REFERENCE FIGURE   1.80 M')
for j,(bg,pen,manpen) in enumerate([('#000000','#e1ded8','#a7a7a5'),('#878787','#171716','#3a3a3a'),('#faf8f0','#343330','#8a8987')]):
    offset=j*533
    block(1620,bg,455,offset,534)
    for k,(dist,sc,h) in enumerate([(3,143,1903),(10,42.9,2031)]):
        for ang,cx in zip((0,180),((108,310) if not k else (203,266))):
            imprint(P,cx+offset,h-(278 if not k else 90),190 if not k else 62,278 if not k else 90,ang,0,sc,v(0,0,.875),False,278 if not k else 90,dist,aa=4 if k else 6)
        man(offset+(463 if not k else 318),h,sc,manpen)
        label(offset+266,h+28,str(dist)+' M',pen,13)
block(2075,'#e3e0d8',235)
for x,w,p,ang,el in [(90,148,P,0,0),(250,130,P,-90,0),(409,151,P,180,0),(663,321,sample('lies',55),9,38),(1020,323,sample('floats',65),-4,16),(1304,173,sample('walks',1),-65,5),(1490,168,sample('walks',14),-35,4)]:
    imprint(p,x,2094,w,193,ang,el,black=True)
head(2310,'RANGE OF MOTION','SKIN TESTS     /     STATIC POSES')
block(2356,'#b4b0a7',360)
for j,(name,yaw,el,cap) in enumerate([('rise',-35,18,'SIT UP'),('hold',-64,6,'HOLD'),('hang',123,13,'HANG'),('sink',-101,0,'SINK'),('still',19,63,'RELEASE')]):
    p=r.skin(stress(name,r.m))
    imprint(p,160+320*j,2370,300,300,yaw,el)
    label(160+320*j,2700,cap)
for y0,n,cap,detail,view,el,scale in [(2716,'lies','LIES','LEFT SIDE     /     5.0 S',0,26,180),(3074,'floats','FLOATS','REACH     /     4.0 S',177,1,155),(3432,'walks','WALKS','0.8 M/S     /     1.8 S',-56,6,106)]:
    head(y0,cap,detail+'                   30 FPS')
    vertical=n=='walks';rows=1 if vertical else 2;cols=10 if vertical else 5
    w=1600//cols;h=243 if vertical else 156
    allframes=[sample(n,round(g.clips[n][0][-1]*30*j/10)) for j in range(10)]
    b=np.concatenate(allframes)@(rx(el)@rz(view)).T
    scale=min(scale,(w-10)/np.ptp(b[:,0]),(h-20)/np.ptp(b[:,2]))
    mid=(rx(el)@rz(view)).T@((b.max(0)+b.min(0))*.5)
    for j,p in enumerate(allframes):
        x=j%cols*w;y=y0+46+j//cols*h
        block(y,'#dad6cd' if (j+j//cols)%2==0 else '#d1cdc4',h,x,w)
        if n=='floats' or vertical:
            horizon=int(y+(h-8)/2+scale*(rx(el)@rz(view)@mid)[2])
            art.line([(x+26,horizon),(x+w-19,horizon)],fill='#b1ada6',width=1)
        imprint(p,x+w//2,y,w,h-8,view,el,scale,mid)
        typeat(x+10,y+h-9,'%02d'%(1+j),11,'#55534c',1)
block(3721,ink,9)
frame.save('out/sheet.png')
frame.resize((960,2238),Image.Resampling.LANCZOS).save('tmp/proof.jpg',quality=94)

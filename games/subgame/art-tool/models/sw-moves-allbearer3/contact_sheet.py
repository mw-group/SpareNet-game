"""Typeset the unlit contact sheet. The render passes are produced together in make.py."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from playback import clips,held
import os
S=2;W=1600
cream='#f2eee4';ink='#19282b';ochre='#b74927';soft='#dcd8cc';paper='#e7e3d9';quiet='#4c5958';chalk='#fffaf0'
surface=Image.new('RGB',(S*W,S*4100),cream)
d=ImageDraw.Draw(surface)
def rect(x,y,w,h,c):d.rectangle((int(x*S),int(y*S),int((x+w)*S)-1,int((y+h)*S)-1),fill=c)
@lru_cache(None)
def font(z):return ImageFont.load_default(size=round(z*S))
def label(x,y,s,size=16,color=ink,spacing=0,align='left',bold=0):
    ft=font(size);width=sum(ft.getlength(ch)+S*spacing for ch in s)-S*spacing
    x=S*x-(width if align=='right' else .5*width if align=='center' else 0)
    for ch in s:
        d.text((round(x),round(S*y)),ch,anchor='lm',font=ft,fill=color,stroke_width=bold,stroke_fill=color)
        x+=ft.getlength(ch)+S*spacing
def source(key):return Image.open('tmp/'+key+'.png').convert('RGBA')
def tile(a,n,i):
    w=a.width//n
    return a.crop((i*w,0,(i+1)*w,a.height))
def put(a,x,y,w,h,ground=False,mask=None,tight=True):
    if tight:a=a.crop(a.getchannel('A').getbbox())
    z=min(S*w/a.width,S*h/a.height);iw,ih=round(a.width*z),round(a.height*z)
    a=a.resize((iw,ih),Image.Resampling.LANCZOS)
    loc=(round(S*(x+.5*w)-.5*iw),round(S*(y+(1 if ground else .5)*h)-(1 if ground else .5)*ih))
    surface.paste(a if mask is None else Image.new('RGB',a.size,mask),loc,a.getchannel('A'))
def band(y,main,info):
    rect(0,y,W,47,ink)
    label(35,y+23,main,16,chalk,2.2,bold=1)
    label(1565,y+23,info,14,soft,1.6,'right')
    return y+47
def top():
    rect(0,0,W,123,ink)
    rect(36,30,6,64,'#df7347')
    label(63,60,'THE BEARER OF ALL',52,chalk,2.9,bold=1)
    label(1565,46,'ATTACKS    /    01 - 05',19,chalk,2.3,'right')
    label(1565,80,'30 FPS      ·      33 JOINTS      ·      UNLIT',14,soft,1.7,'right')
    rect(0,123,W,495,paper)
    large=source('large')
    for i,(caption,f) in enumerate([('THE OPEN PALM','20'),('THE LOW BRACE','21'),('THE DOUBLE BLOW','25')]):
        x=34+i*516
        put(tile(large,3,i),x,141,499,397,True)
        rect(x,556,493,1,'#a39f92')
        label(x,584,caption,15,ink,1.6,bold=1)
        label(x+493,584,'F '+f,14,ochre,1.5,'right')
    y=band(618,'STOOPS    /    TURNAROUND','6 214 TRIANGLES    ·    SUMI    /    1 024 PX')
    a=source('turn')
    for i,s in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
        x=33+316*i
        put(tile(a,4,i),x,y+14,293,294,True)
        label(x+146,y+337,s,14,quiet,1.6,'center')
    rect(1301,y+23,1,312,'#c9c4b8')
    eye=source('press-eye')
    label(1446,y+45,'GAME VIEW',15,ochre,1.6,'center',1)
    put(tile(eye,12,3),1328,y+70,232,180)
    label(1446,y+283,'6 m   /   PRESS',14,ink,1.4,'center')
    label(1446,y+310,'ABOVE THE HERO',12,quiet,1.3,'center')
    y=band(y+369,'WARNING SILHOUETTES','FRONT    /    MATCHED UNTIL 0.94 s')
    a=source('poses')
    for i,name in enumerate(['stoops','press','spare','low-press','low-spare','quake  I','quake  II']):
        x=20+223*i
        put(tile(a,7,i),x+6,y+18,211,155,True,'#000000')
        label(x+111,y+205,name,17,ink,1,'center')
    y+=233
    if os.path.isfile('tmp/wall.png'):
        a=source('wall')
        rect(0,y,W,169,'#c6cabc')
        label(36,y+47,'WALL CROP',17,ink,2,bold=1)
        label(36,y+80,'0 - 2.1 m',21,ochre,.7)
        label(36,y+115,'SAME SCALE',13,quiet,1.6)
        for i in range(5):
            cell=tile(a,5,i)
            row=round(.96*480)
            cell=cell.crop((0,row-round(83*2.1),cell.width,row+4))
            put(cell,224+i*269,y+39,254,84,True,tight=False)
            label(351+i*269,y+140,['stoops','press','low-press','quake  I','quake  II'][i],14,ink,.8,'center')
            rect(224+i*269,y+48,254,1,ochre)
        y+=169
    return y
def strip(n,L,y,index):
    q=n=='quake'
    y=band(y,'0'+str(index)+'     '+n,f'{L/30:.2f} s     /     {L} FRAMES       ·       '+('HITS   1.20 - 1.40    /    2.00 - 2.20 s' if q else 'HIT   1.10 - 1.22 s'))
    w=123;left=102
    rect(0,y,W,32,soft)
    label(28,y+16,'SEC',11,quiet,1.3)
    for i in range(12):
        s=i*L/330
        label(left+(i+.5)*w,y+16,f'{s:.2f}',13,quiet,.5,'center')
    y+=32
    for name,fn in [('FRONT','front'),('SIDE','side'),('HERO','eye')]:
        a=source(n+'-'+fn)
        rect(0,y,W,107,cream if fn!='side' else paper)
        label(28,y+54,name,12,quiet,1.2)
        for i in range(12):
            cell=tile(a,12,i)
            put(cell,left+i*w+2,y+3,w-4,101,False,tight=False)
        y+=107
    rect(0,y,W,20,soft)
    for b,e in ([(.62,1.04),(1.6,55.25/30)] if q else [(.48,.94)]):
        rect(left+w*.5+w*11*b/(L/30),y+7,w*11*(e-b)/(L/30),6,'#446a64')
    for b,e in ([(1.2,1.4),(2,2.2)] if q else [(1.1,1.22)]):
        rect(left+w*.5+w*11*b/(L/30),y+5,w*11*(e-b)/(L/30),10,ochre)
    return y+20
y=top()
rect(0,y,W,69,cream)
label(35,y+34,'MOTION STRIPS',23,ink,2,bold=1)
label(410,y+34,'12 EVEN SAMPLES    /    HERO VIEW FROM ABOVE AND BEHIND',14,quiet,1.35)
for x,s,c in [(1281,'HOLD','#446a64'),(1430,'HIT',ochre)]:
    rect(x,y+30,34,8,c);label(x+46,y+34,s,14,quiet,1.5)
y+=69
for i,(n,L) in enumerate(clips.items(),1):y=strip(n,L,y,i)
rect(0,y,W,15,ink);y+=15
a=surface.crop((0,0,W*S,y*S)).resize((W,y),Image.Resampling.LANCZOS)
a.save('out/sheet.png')
a.resize((810,round(y*810/W)),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=92)
print('sheet',a.size)

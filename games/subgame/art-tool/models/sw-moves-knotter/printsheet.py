"""Contact sheet typesetting. All images are from the unlit Workbench pass."""
from proof import *
from PIL import ImageFilter
ink='#202825';slate='#475650';paper='#eeeae1';wash='#deded4';rust='#9b462e';gold='#f0bd8d'
W=1600;section=778
height=[176,230,202,172,176,184,176,185,205]
H=section+sum(height)+304
out=Image.new('RGB',(W,H),paper)
draw=ImageDraw.Draw(out)
def box(x,y,w,h,c):
    draw.rectangle((x,y,x+w-1,y+h-1),fill=c)
def line(x,y,x1,y1,c=slate,w=1):
    draw.line((x,y,x1,y1),fill=c,width=w)
def label(x,y,s,pt=16,col=ink,anchor='l',spacing=1.3,bold=False):
    font=ImageFont.load_default(size=pt*4)
    w=math.ceil(sum(font.getlength(ch) for ch in s)+(len(s)-1)*spacing*4+24)
    alpha=Image.new('L',(w,pt*8),0);pen=ImageDraw.Draw(alpha)
    start=10
    for ch in s:
        pen.text((start,pt*4),ch,font=font,fill=255,anchor='lm',stroke_width=2 if bold else 0)
        start+=font.getlength(ch)+4*spacing
    alpha=alpha.crop(alpha.getbbox())
    alpha=alpha.resize((max(1,round(alpha.width/4)),max(1,round(alpha.height/4))),Image.Resampling.LANCZOS)
    x=round(x-{'m':.5,'l':0,'r':1}[anchor]*alpha.width);y=round(y-alpha.height/2)
    out.paste(col,(x,y,x+alpha.width,y+alpha.height),alpha)
def stamp(j,x,ground,mx,my,px=999,black=False,shadow=False):
    a=crop(j)
    scale=min(mx/a.width,my/a.height,px/views[j][0])
    if shadow:
        ww=round(a.width*scale*.79);h=38
        layer=Image.new('L',(ww+40,h),0)
        ImageDraw.Draw(layer).ellipse((19,h//2-4,ww+21,h//2+3),fill=68)
        layer=layer.filter(ImageFilter.GaussianBlur(5.4))
        out.paste(ink,(round(x-layer.width*.5),ground-20,round(x-layer.width*.5)+layer.width,ground-20+h),layer)
    put(j,out,x,ground-a.height*scale*.5,scale*views[j][0],black)
box(0,0,W,86,ink)
label(33,46,'THE KNOTTER',40,paper,spacing=3.3,bold=True)
label(1568,45,'MOTION STUDIES     /     09 CLIPS     /     30 FPS',17,gold,'r',2.1)
for j,tag in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
    x=[183,537,890,1242][j]
    stamp(336+j,x,368,335,255,210,shadow=True)
    label(x,398,tag,13,slate,'m',2)
line(1427,135,1427,393,'#c0beb4')
stamp(341,1512,360,123,106,82,shadow=True)
label(1512,397,'6 M',13,slate,'m',1.4)
label(1512,234,'UNLIT',12,slate,'m',1.3)
box(0,424,W,354,wash)
box(940,424,660,354,'#ced4cd')
label(30,452,'SILHOUETTES     /     6 M',16,slate,spacing=2,bold=True)
label(970,452,'CONTACT',16,slate,spacing=2,bold=True)
for i,caption in enumerate(['KNOTS    /    REST','NOOSE    /    0.37 S','SLAP    /    0.50 S','RELEASE    /    1.05 S','HIT    /    0.69 S']):
    x=[152,453,768,1108,1437][i]
    stamp([324,325,327,342,343][i],x,718,290 if i<3 else 307,237,103 if i<3 else 150,i<3)
    label(x,750,caption,14,ink,'m',1.3)
info=[
    (0,'FRONT',''),
    (2,'HERO','RELEASE   1.05 S'),
    (0,'FRONT','HIT   0.60 - 0.74 S'),
    (2,'HERO','LOOP'),
    (0,'FRONT',''),
    (1,'PROFILE',''),
    (1,'PROFILE','THRUST   0.60 S      /      DRAW   1.05 S'),
    (1,'PROFILE',''),
    (2,'HERO','TIE   1.00 - 2.00 S')]
y=section
for n,(name,L) in enumerate(lengths.items()):
    h=height[n];r,ang,note=info[n]
    box(0,y,W,h,paper if n%2==0 else '#e6e4db')
    box(0,y,W,40,ink)
    label(29,y+20,'%02d'%(n+1),15,gold,'l',1.4)
    label(80,y+19,name,23,paper,'l',1,True)
    if note:label(804,y+21,note,14,gold,'m',1.4)
    label(1570,y+20,'%s      /      %02d F      /      %.2f S'%(ang,L,L/30),14,paper,'r',1.35)
    ids=[36*n+r*12+i for i in range(12)]
    widths=[crop(j).width/views[j][0] for j in ids]
    highs=[crop(j).height/views[j][0] for j in ids]
    scale=min(123/max(widths),(h-69)/max(highs))
    centers=[round(85+130*i) for i in range(12)]
    for i,j in enumerate(ids):
        x=centers[i]
        put(j,out,x,y+43+(h-63)*.5+(max(highs)-highs[i])*scale*.43,scale)
        label(x,y+h-12,'%.2f'%(i*L/330),11,slate,'m',.6)
    y+=h
box(0,y,W,304,'#cdd4cc')
box(0,y,W,39,ink)
label(29,y+20,'HELD POSES',15,paper,'l',2,True)
label(1570,y+20,'UNLIT     /     DETAIL VIEWS',14,gold,'r',1.4)
for i,(j,n) in enumerate([(347,'NOTICE'),(346,'OPEN'),(344,'DIE    /    TIE'),(345,'DIE    /    REST')]):
    x=200+400*i
    stamp(j,x,y+253,342,196,shadow=True)
    label(x,y+281,n,14,slate,'m',1.8)
out.save('out/sheet.png')
out.resize((1000,round(H*1000/W)),Image.Resampling.LANCZOS).save('tmp/small.png')
print('Sheet',out.size)

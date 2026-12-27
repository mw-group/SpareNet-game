"""Typeset the unlit Workbench proof and register the scale figures."""
from PIL import Image, ImageDraw, ImageFont,ImageFilter
import numpy as np
import json
from pathlib import Path
meta=json.loads(Path('tmp/layout.json').read_text())
contact=Image.open('tmp/contact.png').convert('RGBA')
d=meta['tile'];cols=meta['cols']
W,H=1600,2136
out=Image.new('L',(W,H),210)
ink=31
white=243
draw=ImageDraw.Draw(out)
def rect(y1,y2,value,x=0,w=W):
    draw.rectangle((x,y1,x+w-1,y2-1),fill=value)
def label(x,y,text,size=15,tone=ink,spacing=2,align='center',bold=0):
    f=ImageFont.load_default(size=size*4)
    w=round(sum(f.getlength(c) for c in text)+(len(text)-1)*spacing*4+12)
    h=size*6
    layer=Image.new('L',(w,h),0)
    pen=ImageDraw.Draw(layer)
    pos=5.
    for c in text:
        pen.text((pos,h*.5),c,font=f,fill=255,anchor='lm',stroke_width=bold)
        pos+=f.getlength(c)+4*spacing
    layer=layer.crop(layer.getbbox());layer=layer.resize((round(layer.width/4),max(1,round(layer.height/4))),Image.Resampling.LANCZOS)
    start=x-{'center':layer.width/2,'left':0,'right':layer.width}[align]
    out.paste(tone,(round(start),round(y-layer.height/2),round(start)+layer.width,round(y-layer.height/2)+layer.height),layer)
def bar(y,t,info):
    rect(y,y+40,35)
    label(26,y+20,t,16,245,2.2,'left')
    label(1574,y+20,info,14,215,1.81,'right')
def tile(i):
    x=(i%cols)*d;y=(i//cols)*d
    return contact.crop((x,y,x+d,y+d))
def stamp(i,x,y,scale,sil=False,shadow=0):
    im=tile(i)
    info=meta['views'][i]
    n=round(scale*d/info['scale'])
    box=im.getbbox()
    box=(max(0,box[0]-4),max(0,box[1]-4),min(d,box[2]+4),min(d,box[3]+4))
    im=im.crop(box)
    width,height=max(1,round(im.width*n/d)),max(1,round(im.height*n/d))
    im=im.resize((width,height),Image.Resampling.LANCZOS)
    if shadow:
        sh=Image.new('L',(round(scale*1.2),round(scale*.095)),0)
        ImageDraw.Draw(sh).ellipse((10,sh.height*.31,sh.width-11,sh.height*.68),fill=shadow)
        sh=sh.filter(ImageFilter.GaussianBlur(max(1,sh.height*.17)))
        x0=round(x-sh.width*.5);y0=round(y-sh.height*.54)
        out.paste(4,(x0,y0,x0+sh.width,y0+sh.height),sh)
    mask=im.getchannel('A')
    out.paste(Image.new('L',im.size,4) if sil else im.convert('L'),(round(x-width*.5),round(y-height+4*n/d)),mask)
def traveller(x,y,px,colour):
    # 1.80 m standing outline, with weight over the right heel
    path=[(-39,0),(-74,15),(-88,67),(-83,144),(-56,185),(-51,217),(-83,236),(-196,269),(-228,309),(-247,439),(-267,552),(-281,680),(-304,763),(-303,839),(-273,875),(-262,830),(-251,776),(-222,726),(-192,606),(-156,483),(-141,598),(-158,719),(-162,887),(-134,1118),(-134,1225),(-153,1330),(-140,1466),(-108,1670),(-118,1727),(-159,1771),(-150,1795),(-35,1795),(-30,1758),(-47,1694),(-48,1514),(-35,1324),(-39,1202),(-6,910),(8,894),(45,1189),(52,1253),(43,1320),(44,1450),(76,1687),(61,1742),(60,1798),(182,1798),(186,1771),(141,1727),(131,1670),(151,1467),(152,1348),(140,1285),(147,1170),(160,974),(164,790),(137,647),(135,589),(165,445),(188,596),(227,724),(238,776),(253,816),(270,875),(298,847),(295,766),(281,714),(272,571),(261,518),(241,403),(228,319),(198,277),(80,239),(53,217),(60,188),(87,135),(87,66),(74,18),(41,0),(-39,0)]
    a=Image.new('L',(400,1880),0)
    ImageDraw.Draw(a).line([(200+.55*u,v+24) for u,v in path],fill=255,width=max(11,round(1300/px)),joint='curve')
    a=a.resize((round(px*.72),round(px*1.88)),Image.Resampling.LANCZOS)
    start=round(x-a.width/2);t=round(y-px*1.824)
    out.paste(colour,(start,t,start+a.width,t+a.height),a)
rect(0,73,ink)
label(28,36,'THE KNOTTER',34,white,4,'left',1)
label(1571,36,'1.15 M     /     2794 TRIANGLES     /     1024 x 1024     /     UNLIT',15,224,1.9,'right')
rect(73,442,209)
for j,tag in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
    x=[191,579,962,1371][j]
    stamp(j,x,383,219,shadow=58)
    label(x,413,tag,14,49,2.5)
bar(442,'SCALE   /   FRONT AND BACK','TRAVELLER   1.80 M       /       CAMERA   3 M   +   10 M')
for j,bg in enumerate([0,128,247]):
    x=533*j
    rect(482,873,bg,x,534)
    line=[149,205,121][j]
    shade=[201,239,52][j]
    # Same focal length in pixels for the two distances
    scale=112
    stamp(8,x+126,713,scale,shadow=18)
    stamp(9,x+414,713,scale,shadow=18)
    traveller(x+280,713,scale,line)
    label(x+269,737,'3 M',13,shade,1.65)
    stamp(10,x+184,835,.3*scale)
    stamp(11,x+350,835,.3*scale)
    traveller(x+267,835,.3*scale,line)
    label(x+268,854,'10 M',13,shade,1.65)
bar(873,'SILHOUETTE','0°      45°      90°      135°      180°      225°')
rect(913,1117,224)
for j,i in enumerate([0,4,1,5,2,6]):
    stamp(i,round((j+.5)*W/6),1094,132,True)
bar(1117,'RANGE OF MOTION','LOOP CAST   /   TENSION   /   FALL')
rect(1157,1466,185)
for j,n in enumerate(('WIND','OVERHEAD','CAST','PULL','FALL','CURL')):
    x=round((j+.5)*W/6)
    k=12+j
    stamp(k,x,1407,min(245*meta['views'][k]['scale']/d,144),shadow=30)
    label(x,1440,n,13,45,2.1)
bar(1466,'KNOTS','3.0 S     /     90 FRAMES     /     30 FPS')
bar(1688,'SHUFFLES','1.7 M/S     /     0.9 S     /     27 FRAMES     /     30 FPS')
rect(1506,1688,215);rect(1728,1890,207)
for j in range(10):
    x=80+160*j
    stamp(18+j,x,1653,107,shadow=29)
    stamp(28+j,x,1852,79,shadow=26)
    label(x,1673,'%.2f S'%(j*.30),11,81,1)
    label(x,1873,'%.2f S'%(j*.09),11,73,1)
# enlarged details from the very same flat pass
rect(1890,H,159)
for i,x,w,region in [(40,0,496,(239,294,600,473)),(2,497,600,(145,156,684,377)),(0,1098,502,(319,480,832,732))]:
    t=tile(i).crop(region).resize((w,246),Image.Resampling.LANCZOS)
    out.paste(t.convert('L'),(x,1890),t.getchannel('A'))
out.save('out/sheet.png')
print('Sheet',out.size)

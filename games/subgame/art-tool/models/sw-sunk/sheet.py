"""Lay out true game views. All surface and motion data come from the GLB.
The five articulation panels apply extra controls to those same bind weights.
"""
from inspect_asset import Asset
from raster import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
a=Asset();a.check()
W,H=1600,2204
plate=Image.new('L',(W,H),188)
draw=ImageDraw.Draw(plate)
@lru_cache(None)
def font(size,style):
    return ImageFont.truetype('/System/Library/Fonts/'+{'sc':'Avenir Next.ttc','classic':'Supplemental/Baskerville.ttc','numbers':'Menlo.ttc'}[style],size,index=0)
def label(x,y,text,size=16,color=35,spacing=2,align='m',style='sc'):
    f=font(size,style)
    advance=[f.getlength(c)+spacing for c in text];w=sum(advance)-spacing
    x-={'l':0,'m':.5,'r':1}[align]*w
    for c,d in zip(text,advance):
        draw.text((round(x),y),c,font=f,fill=color,anchor='lm');x+=d
def rect(x,y,w,h,c):draw.rectangle((x,y,x+w-1,y+h-1),c)
def band(y,h,left,right):
    rect(0,y,W,h,36)
    label(26,y+h//2,left,18,236,2.4,'l')
    label(1574,y+h//2,right,15,206,1.6,'r')
def show(names,x,y,w,h,ppm,P=None,center=(0,0,.875),az=0,el=0,bg=188,ground=None,dist=0,aa=2,black=False):
    if P is None:P={k:m.xyz for k,m in a.mesh.items()}
    items=[(a.mesh[n],P[n]) for n in names.split()]
    p=render(items,a.tex if not black else np.full_like(a.tex,10),w,h,ppm,center=center,az=az,el=el,bg=bg,ground=ground,dist=dist,aa=aa)
    plate.paste(Image.fromarray(p),(x,y))
def man(x,y,height,color):
    # 1.8 m scale outline in relaxed standing posture
    outline=[(0,0),(30,5),(47,19),(51,50),(44,81),(32,98),(33,116),(53,129),(110,146),(128,177),(135,235),(146,278),(149,327),(166,385),(169,434),(184,464),(184,502),(175,510),(160,486),(153,469),(148,484),(141,473),(140,438),(112,376),(103,315),(89,266),(81,313),(88,372),(98,429),(94,504),(84,563),(72,655),(76,721),(64,780),(63,825),(64,884),(75,942),(92,979),(91,1000),(33,1000),(29,981),(36,942),(27,844),(20,773),(26,716),(17,665),(15,612),(6,533),(0,509)]
    line=outline+[(-x,y) for x,y in outline[::-1]]
    g=4;pad=4;ww=round(height*.43+pad*2);hh=round(height+pad*2)
    mask=Image.new('L',(ww*g,hh*g),0)
    pts=[((ww/2+xx*height/1000)*g,(pad+yy*height/1000)*g) for xx,yy in line]
    ImageDraw.Draw(mask).line(pts,fill=255,width=round(g*(1.5 if height>100 else 1.1)),joint='curve')
    plate.paste(color,(round(x-ww/2),round(y-height-pad),round(x-ww/2)+ww,round(y-height-pad)+hh),mask.resize((ww,hh),Image.Resampling.LANCZOS))
rect(0,0,1600,76,28)
label(27,42,'THE SUNK',43,246,5,'l','classic')
label(1574,30,'THE LOWER PAN     /     1.75 M',17,235,2.2,'r')
label(1574,55,'1 996 TRIANGLES      /      512 × 512      /      UNLIT',13,181,1.5,'r')
for x,w,az,txt in [(0,424,0,'FRONT'),(424,328,90,'PROFILE'),(752,424,180,'BACK'),(1176,424,42,'THREE QUARTER')]:
    show('body',x,76,w,657,352,az=az,center=(0,-.045 if az==90 else 0,.875),aa=2)
    label(x+w//2,742,txt,16,47,2.25)
band(770,46,'VALUE STUDY','FRONT     /     1.80 M FIGURE FOR SCALE')
for x,w,bg,ink,line in [(0,533,0,230,139),(533,534,127,246,208),(1067,533,236,46,112)]:
    rect(x,816,w,347,bg)
    for offset,manx,k,d in [(115,259,1,3),(386,455,.3,10)]:
        # Fixed focal length, two distances. The scale man occupies the centre plane.
        h=306 if d==3 else 112
        width=208 if d==3 else 90
        show('body',x+offset-width//2,1125-h,width,h,155*k,dist=d,bg=bg,aa=3 if d==3 else 5)
        man(x+manx,1125-h//2+.875*155*k,1.8*155*k,line)
        label(x+(171 if d==3 else 417),1139,str(d)+' M',15,ink,2)
band(1163,46,'AT THE SURFACE','LEAD     /     DEFORMATION STUDIES')
P=a.stress('face')
show('wave body',0,1209,782,394,732,P,center=(0,-.315,.142),az=3,el=24,bg=101,ground=0)
show('body',782,1209,416,394,963,center=(-.016,-.136,1.568),az=21,el=4,bg=147)
show('body',1198,1209,201,394,195,center=(0,0,.875),az=22,el=36,bg=59)
show('body',1399,1209,201,394,194,az=180,bg=199,black=True)
for x,title in [(391,'HALF FACE   /   PALMS DOWN'),(990,'THE TIDE LINE'),(1298,'FROM ABOVE'),(1499,'SILHOUETTE')]:
    label(x,1626,title,14,36,1.5)
# Hand span relative to the actual rig origin. Clip the body by the lead plane.
p=a.stress('wide')
show('wave body',0,1650,503,210,267,p,(0,0,.048),el=21,bg=101,ground=-.0001)
show('body',503,1650,282,210,326,a.stress('rise'),(0,-.226,.25),az=-6,el=12,bg=73,ground=0)
show('body',785,1650,248,210,523,a.stress('ankle'),(0,0,.145),az=0,el=56,bg=99,ground=0)
show('body',1033,1650,567,210,207,a.stress('prone'),(0,-.208,.16),az=69,el=28,bg=145)
for x,title in [(251,'1.40 M SPAN    /    1.80 M WAVE'),(644,'STRAIGHT UP'),(909,'ANKLE HOLD'),(1317,'PRONE')]:
    label(x,1884,title,14,36,1.6)
for n,y,title,desc in [('still',1908,'STILL','3.0 S     /     90 FRAMES     /     30 FPS'),('ripples',2056,'RIPPLES','2.5 M/S     /     0.9 S     /     27 FRAMES     /     30 FPS')]:
    band(y,40,title,desc)
    for i in range(10):
        f=round(i*(9 if n=='still' else 2.7))
        p=a.pose(n,f)
        if n=='still':
            show('wave wake body',160*i,y+40,160,108,180,p,(0,0,-.018),az=2,el=26,bg=101,ground=-.00001)
        else:
            show('wave wake body',160*i,y+40,160,108,96,p,(0,.347,-.062),az=67,el=36,bg=101,ground=-.00001)
        label(160*i+80,y+132,'%02d'%f,12,214,1.1,style='numbers')
        if i:rect(i*160,y+40,1,108,83)
plate.save('out/sheet.png')

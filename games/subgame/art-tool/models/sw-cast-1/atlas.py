"""Pack the four painted flats and bake local details in trim coordinates.
All distances and boxes in the trim map use pixels from the upper left."""
import json, math
import numpy as np
from PIL import Image, ImageDraw,ImageFilter
from pathlib import Path
root=Path(__file__).resolve().parent
def source(k):
    return Image.open(root/('paint/'+k+'.png')).convert('L')
s,l,i,p,c=map(source,['stone','lead','iron','paper','concept'])
wood,metal=i.crop((0,0,1254,625)),i.crop((0,629,1254,1248))
canvas=np.zeros((1024,1024),float)+72
layout={}
def field(src,w,h,mean,contrast=1):
    a=np.asarray(src.resize((w,h),Image.Resampling.LANCZOS),float)
    return mean+(a-a.mean())*contrast
def put(name,x,y,b):
    h,w=b.shape
    assert x+w+8<=1024 and y+h+8<=1024,(name,w,h)
    canvas[y:y+h+8,x:x+w+8]=np.pad(b,4,mode='edge')
    layout[name]=[x+4,y+4,x+4+w,y+4+h]
def coords(a):
    y,x=np.indices(a.shape)
    return (x+.5)/a.shape[1],(y+.5)/a.shape[0]
def border(a,sides='udlr',width=3,light=180,ink=35,gain=1):
    x,y=coords(a)
    h,w=a.shape
    d=np.minimum.reduce([{'u':y*h,'d':(1-y)*h,'l':x*w,'r':(1-x)*w}[k] for k in sides])
    grit=field(metal,w,h,0,.7)+field(s,w,h,0,.45)
    edge=d+grit*.017*width
    rim=np.clip(1.1-edge/width,0,1)*gain
    a=a*(1-rim)+rim*(light+grit*.44)
    return a*(1-.47*np.clip(1.35-d,0,1))+.47*np.clip(1.35-d,0,1)*ink
def dark(a):return np.maximum(26,a)
def cavity(a,cx,cy,rx,ry,square=2,depth=1):
    x,y=coords(a)
    dx=(x-cx)/rx
    dy=(y-cy)/ry
    d=(abs(dx)**square+abs(dy)**square)**(1/square)
    shade=np.clip(2.2-d*1.45,0,1)
    inner=np.clip((d-.7)*4,0,1)
    col=31+np.clip(1-dy,0,2)*(12+16*inner)+np.clip((d-.75)*2.9,0,1)*(95+np.clip(dy*60,-60,60))
    a+=depth*shade*(col-a)
# Full quarter of black basalt including wall, worn ledge and fascia
a=field(s,504,302,68,1.24)
x,y=coords(a)
a+=field(metal,504,302,0,.54)
put('rock',0,0,border(dark(a),'ud',5))
a=field(s.transpose(Image.Transpose.ROTATE_90),504,84,62,.64)
x,y=coords(a)
for j in range(3):
    d=((x-.25-.30*j)/.105)**2+((y-.46)/.42)**2
    a+=np.clip(1.32-d+field(l,504,84,0,.007),0,1)*64
put('shelf',0,310,border(dark(a),'ud',4))
for y,h,k,m in [(402,32,'lip',73),(442,62,'rim',92)]:
    a=field(s,504,h,m,.79)+field(metal,504,h,0,.46)
    put(k,0,y,border(dark(a),'ud',4.2,211))
a=field(p,504,248,231,.56)
line=a[4].copy()
a[:7]=231
for j in range(2):
    a[j]=a[-1-j]=line+(j*29)
    a[:,j]=a[:,-1-j]=line[100:348]+j*29
put('milk',0,512,a)
a=field(metal,388,248,71,1.14)
put('iron',0,768,dark(a))
a=field(l,108,248,139,.91)+field(metal,108,248,0,.15)
put('ingot',396,768,border(a,'udlr',5,217))
put('wood',512,0,border(dark(field(wood,504,136,62,1.24)),'ud',4))
a=field(l,504,40,145,.86)
a+=field(metal,504,40,0,.12)
a=field(wood,504,40,64,1.17)
a[:6]=field(l,504,6,152,.89)
a[6:18]=field(metal,504,12,65,.98)
put('fascia',512,288,border(a,'ud',2,197))
a=field(l,232,200,129,.77)
x,y=coords(a)
for f in [.114,.245,.285,.516,.578,.759,.937]:
    a+=np.clip(1-abs((y-f-.0*x)*139),0,1)*(-76)+np.clip(1-abs((y-f-.0*x-.008)*136),0,1)*59
a=np.where(y>.884,field(metal,232,200,78,.94)-54,a)
for f in (.885,.977):
    a+=np.clip(1-abs((y-f)*150),0,1)*122
put('cut',512,336,border(dark(a),'ud',3))
# Projected detail from the turnaround, edged by extending the closest paint
a=np.asarray(c.crop((352,883,536,962)),float)
for k in range(36):
    ext=np.minimum.reduce([np.roll(a,j,axis=idx) for idx in (0,1) for j in [1,-1]])
    a=np.where(a>217,ext,a)
put('dog',752,336,np.array(Image.fromarray(a.astype('uint8')).resize((264,113)),float)*.94)
# Turned kerbs with cart ruts
a=field(l,144,140,146,.75)
x,y=coords(a)
for r in [.32,.68]:
    a-=np.clip(1-abs(x-r+.008*np.sin(y*6))/ .063,0,1)*78
    a+=np.clip(1-abs(x-r+.063)/.03,0,1)*35
edge=np.minimum(x,1-x)
a-=np.clip(1-abs(edge-.145)/.024,0,1)*90
a+=np.where(edge<.13, np.sin(edge*23)*53-20,0)
a-=np.where(edge<.14,np.clip(1-abs(((y*7+.07*np.sin(x*22))%1)-.5)*7,0,1)*88,0)
put('lane',752,457,border(a,'lr',3))
a=field(l,112,140,147,.78)
x,y=coords(a)
r=(x*4.5+y**1.35*1.2)%1
a+=np.where((y<.19)|(abs(y-.83)<.032),-43+np.cos(y*116)*18,(r-.5)*86-np.clip(1-r*8,0,1)*50)
put('fold',904,457,border(a,'ud',3))
# Punched stamps. Six mouldings share the same plate on each tier
for row,groups in enumerate([[1],[4],[7],[6,5],[6,6,5]]):
    a=field(l,136,35,164,.63)
    x,y=coords(a)
    for j,n in enumerate(groups):
        for t in range(n):
            rad=[.051,.046,.039,.034,.030][row]
            cavity(a,.5+(t-.5*(n-1))*[.14,.148,.112,.117,.106][row],.5+(j-(len(groups)-1)/2)*.264,rad,rad*3.74)
    put('p'+str(row+1),512,544+row*43,border(a,'udlr',2.2,224))
a=field(l,88,90,138,.61)
for j in range(8):
    for k in range(8):
        cavity(a,.084+.119*k+.018*math.cos(k*25+j*2),.08+.118*j+.019*math.sin(k*13+j*7),.047,.045,2.5,.63)
put('beat',656,544,border(a,'udlr',3))
a=field(l,88,109,146,.92)
for j in [.27,.73]:
    for t in [.26,.74]:cavity(a,j,t,.208,.207,4,.9)
put('window',656,642,border(a,'udlr',4))
for x0,n,k in [(752,2,'back'),(844,1,'loop'),(936,1,'ghost')]:
    a=field(l,80,76,148,.83)
    for j in range(n):cavity(a,(j+.5)/n,.5,.35/n,.32,3 if n==2 else 2,.2 if k=='ghost' else .95)
    put(k,x0,605,border(a,'udlr',5))
a=field(l,184,62,145,.72)
plate=canvas[544+4*43+4:544+4*43+39,516:652]
a[:44]=border(a[:44],'udlr',3.5)
a[44:]=np.asarray(Image.fromarray(plate.astype('uint8')).resize((184,18),Image.Resampling.LANCZOS),float)
put('barfar',752,689,a)
a=field(l,72,62,148,.76)
x,y=coords(a)
a+=np.clip(1-abs(x-.54)*12,0,1)*-64
put('score',944,689,border(a))
# A flat, inset binding in forged metal with peened heads
a=field(metal,504,46,62,.72)
x,y=coords(a)
for j in range(12):
    dx=(x-.046-j/12)*820
    dy=(y-.5)*46
    r=np.hypot(dx,dy)
    a+=np.where(r<6,44+dy*12,np.where(r<8,-40,0))
put('binding',512,759,border(dark(a),'ud',4))
a=field(metal,504,36,43,.24)
put('groove',512,813,border(dark(a),'d',8,214))
a=field(l,226,159,145,.78)
x,y=coords(a)
a+=field(metal,226,159,0,.25)
put('bar',512,857,border(a,'udlr',5,222))
a=field(l,144,159,148,.68)
x,y=coords(a)
slope=y-.06*(x-.5)**2
a+=np.where(slope<.215,-28,0)
a-=np.clip(1-abs(slope-.215)*51,0,1)*81
a+=np.clip(1-abs(slope-.245)*49,0,1)*57
a-=55*(abs(x-.5)*2)**3
put('pot',746,857,border(a,'ud',5))
a=field(l,118,68,149,.58)
x,y=coords(a)
a=59+(a-59)*np.clip(np.minimum.reduce((x,1-x,y,1-y))*3.5+field(s,118,68,0,.007),0,1)
put('dust',898,857,a)
a=field(l,118,83,151,.88)
put('rail',898,933,border(a,'udlr',7,216))
# A repeated painting of the inner and outer walls in each register of the casting table.
for yy,kind,num in [(0,'ceramic',14),(72,'moulding',7)]:
    w=362
    pitch=w/num
    top=field(l,w,22,150 if yy==0 else 89,.8)
    x,y=coords(top)
    dx=abs(((x*num)%1)-.5)
    g=np.clip((dx-(.434 if yy==0 else .252))*28,0,1)
    top+=np.clip((dx-(.315 if yy==0 else .18))*20,0,1)*36
    top+=-np.clip((dx-(.38 if yy==0 else .22))*20,0,1)*128
    top=top*(1-g)+g*54
    put(kind,512,yy+144,border(top,'ud',2))
    rim=np.tile(top[:1],(4,1))+32
    put(kind+'rim',512,yy+174,rim)
    bed=top*.19
    bed+=np.clip(1-abs(dx-(.463 if yy==0 else .23))*11,0,1)*135
    bed+=np.where(dx<(.423 if yy==0 else .19),np.maximum(0,.44-y)*60,0)
    put(kind+'bed',512,yy+186,bed)
    layout[kind+'in']=layout[kind+'bed']
a=field(metal,67,105,72,.75)
x,y=coords(a)
d=((x-.5)/.49)**2+((y-.5)/.53)**4
a=np.where(d<.225,26+a*.048,a)
a+=np.clip(1-abs(d-.36)*6,0,1)*66
a-=np.clip(1-abs(d-.192)*15,0,1)*27
a+=np.clip(1-abs(d-.78)*6,0,1)*60
# Opposing link seen edge-on through each opening
centre=np.abs(x-.5)
head=np.minimum(y,1-y)
mask=(centre<.118)*(head<.235)
rounded=np.hypot((x-.5)/.121,(head-.235)/.058)<1
band=field(metal,67,105,70,.58)+np.maximum(0,1-centre*10)*23+(centre<.102)*(centre>.078)*23
a[mask|rounded]=band[mask|rounded]
a+=np.clip(1-abs(d-.612)*6,0,1)*44
# The retired link painting gives the first bend the full old 67 x 105
# footprint. The softer version uses just the unused head of the lane
# swatch, above the portion still sampled by the fourth cast.
def cast_path(A):
    x,y=coords(A)
    return border(A+19*(y-.5),'udlr',1.6,193,53,.8)
put('link',882,144,cast_path(field(source('lane'),67,105,131,1.23)))
put('chainfar',957,144,np.tile(a[::4,4:63],(4,1)))
x0,y0,x1,y1=layout['lane']
apron=cast_path(field(source('lane2'),144,31,137,1.65))
canvas[y0-4:y0+35,x0-4:x1+4]=np.pad(apron,4,mode='edge')
# The floor samples only u=.07 through .57 of its long groove strip.
# Keep the same trim rectangle and place the last groove in its free end.
fade=border(field(source('lane3'),103,32,143,1.24),'udlr',1.9,204,50,.73)
canvas[816:856,820:931]=np.pad(fade,4,mode='edge')
# A low-resolution bake for the chair at the changeover. Pick up the
# ingot legs, seat lip and unpunched part of the foot at original scale.
# Use the underside of the iron for the negative spaces between the legs.
L=canvas[772:1020,400:508]
def resize_cast(A,w,h):
    return np.asarray(Image.fromarray(A.astype('float32')).resize((w,h),Image.Resampling.LANCZOS),float)
A=resize_cast(canvas[789:908,24:117],85,32)*.53+33
x,y=coords(A)
for centre,lean,u,r in [(.068,-.012,1.05,.066),(.493,.015,.932,.063),(.937,-.007,1.04,.063)]:
    delta=x-centre-lean*(y-.37)
    woodcut=resize_cast(L[:220,11:67],85,32)*u
    weight=np.clip((r-abs(delta))*125+.65,0,1)
    A+=(woodcut-A)*weight
A[:4]=resize_cast(canvas[937:1020,902:1020],85,4)
A[21:23]=resize_cast(canvas[861:884,534:728],85,2)
A[23:]=resize_cast(canvas[548:583,518:568],85,9)
canvas[816:856,931:1024]=np.pad(A,4,mode='edge')
a=field(s,134,23,69,.56)
x,y=coords(a)
for j,v in enumerate([.11,.5,.89]):
    n=7 if j<2 else 14
    dx=abs((x*n)%1-.5)
    dy=abs(y-v)
    g=(dx<(.25 if j<2 else .45))&(dy<.058)
    a[g]=142
    a[g&(dx<(.16 if j<2 else .31))&(dy<.035)]=38
put('moldtop',882,257,a)

# Slightly warm burnt ink, neutral oxidised metal and cold paper
u=np.clip(canvas,23,236)
rgb=np.stack([u+2,u,u-3.4-.012*u],axis=2)
Image.fromarray(rgb.astype('uint8')).save(root/'paint/set.jpg',quality=96,subsampling=0,optimize=True)
(root/'paint/trims.json').write_text(json.dumps(layout,indent=1))

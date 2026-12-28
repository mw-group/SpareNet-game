"""Texture bakes for the evening shift. All coordinates are local to each UV rectangle, bottom-up."""
import bpy, numpy as np
import os, math
from math import pi,tau
from numpy import sin,cos,abs,exp,sqrt,minimum as mn,maximum as mx
from functools import lru_cache
tables=[(2.3,-7),(-2.3,-4.4),(2.3,-13)]
desert=[(-3.4,-3,1.72),(3.5,-5.4,2.12),(-3.6,-8.7,2.32),(3.4,-11.8,1.52),(-3.3,-14.6,1.62),(3.7,-17,2.42),(-3.8,-19.5,2.22)]
rocks=[(3.3,-2.6,.30),(-3.3,-6,.4),(3.5,-8.6,.45),(-3.6,-11.9,.5),(3.4,-14.4,.35)]
poles=[-1.2-i*3.6 for i in range(6)]
grass=[(x+dx*r,y+dy*r,r*.41) for x,y,r in rocks for dx,dy in ((-.74,1.21),(1.27,.83))]+[(x+.17,y+.284,.19) for i,(x,y,h) in enumerate(desert)]
# image, left, bottom, inclusive of bleed
rect={
 'left':(0,0,0,168,2048),'right':(0,168,0,168,2048),'sandL':(0,336,0,192,2048),'sandR':(0,528,0,192,2048),
 'dance':(0,720,0,960,960),'trunk':(0,1680,0,232,640),'arm':(0,1912,0,136,432),'grass':(0,1912,432,136,208),
 'stone':(0,1680,640,368,208),'return':(0,720,960,960,304),'sign':(0,720,1440,720,240),
 'pit':(0,1440,1440,240,240),'wall':(0,720,1680,480,208),'lining':(0,1200,1680,480,208),
 'well':(0,720,1888,640,160),'rim':(0,1360,1888,320,160),
 'top':(0,1680,848,272,272),'seat':(0,1680,1120,272,344),'post':(0,1952,848,96,616),
 'table':(0,1680,1464,200,336),'pillar':(0,1880,1464,168,336),'cap':(0,1680,1800,368,144),'wire':(0,1680,1944,368,104),
 'rail':(1,0,0,1024,256)}
for i in range(3):
 rect['ball'+str(i)]=(0,720+i*320,1264,320,176)
 rect['lamp'+str(i)]=(1,i*340,256,340,256)
size=[(2048,2048),(1024,512)]
pad=7
def uv(k,u,v):
 i,x,y,w,h=rect[k]
 return ((x+pad+(w-pad*2)*u)/size[i][0],(y+pad+(h-pad*2)*v)/size[i][1])
def grid(w,h):
 v,u=np.mgrid[:h,:w].astype('f')
 return sat((u+.5-pad)/(w-2*pad)),sat((v+.5-pad)/(h-2*pad))
def sat(x):return np.clip(x,0,1)
def rgb(x):return np.array(x,dtype='f')
def C(x):return x[...,None]
def col(x,c):return C(x)*rgb(c)
def mix(a,b,t):return a+C(sat(t))*(b-a)
def bell(x,w):return exp(-((x/w)**2))
def band(x,a,b,w=.004):return sat((x-a)/w+.5)*sat((b-x)/w+.5)
def grad(t,steps):
 return np.stack([np.interp(t,[v[0] for v in steps],[v[1][k] for v in steps]) for k in range(3)],axis=-1).astype('f')
@lru_cache(None)
def src(name):
 im=bpy.data.images.load(os.path.abspath('art/'+name+'.png'))
 im.colorspace_settings.name='Non-Color'
 w,h=im.size
 a=np.empty(w*h*4,dtype='f')
 im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 return a.reshape(h,w,4)[::-1,:,:3]*255
def sample(name,x,y):
 a=src(name);h,w=a.shape[:2]
 x=np.clip(x,0,w-1.01);y=np.clip(y,0,h-1.01)
 i=x.astype('i');j=y.astype('i')
 return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def field(x,y,k=0):
 # smooth deterministic 2D noise
 a=np.floor(x).astype('i');b=np.floor(y).astype('i')
 u=x-a;v=y-b;u=u*u*(3-2*u);v=v*v*(3-2*v)
 def n(i,j):return np.remainder(sin(i*67.9527+j*41.0215+k*123.618)*12473.418,1)-.5
 return ((1-v)*((1-u)*n(a,b)+u*n(a+1,b))+v*((1-u)*n(a,b+1)+u*n(a+1,b+1))).astype('f')
def brush(u,v,scale=1):
 x=(u-.36*v)*scale;y=(v+.36*u)*scale
 return field(x*36,y*94,3)*13+field(x*99,y*225,8)*11+field(x*11,y*18)*9
def spark(x,y,w,h):
 r=(abs(x/w)**.65+abs(y/h)**.65)
 return sat((1-r)*6)
def shade(x,y,dx,dy,rx,ry):
 return bell(x-dx,rx)*bell(y-dy,ry)
def floors(k,u,v):
 side=k!='dance'
 if side:
  x=(.86+u*1.8)*(-1 if k=='left' else 1);y=22.9*(v-1)
  a=u*3;b=-y/.6
 else:
  x=8.99*(u-.5);y=.065+v*8.99;a=15*u;b=15*v
 i=np.floor(a);j=np.floor(b)
 p=a-i;q=b-j
 rnd=field(i,j,31)
 # irregular tiny bevels catching the overhead lights
 grain=field(a*36,b*36)
 g=(1-abs(2*p-1))*.5;h=(1-abs(2*q-1))*.5
 d=mn(g,h)-.4*mx(.048-g-h,0)+.007*grain
 tile=sample('surfaces',5+500*((a*.38+.13+rnd*.4)%1),518+496*((b*.38+.27+rnd*.45)%1)).mean(axis=-1)
 light=rgb([166,129,164]);dark=rgb([94,82,137])
 base=mix(dark,light,(i+j+int(side))%2)
 base+=C((tile-137)*.58+18*rnd+grain*9-9*bell(d,.08))
 base+=col(bell(d-.024,.012)*(.7+grain)*(1+.5*(p-q)),[51,40,37])
 base=mix(rgb([54,38,67]),base,sat((d-.003)*80))
 # washes of reflected light and long, broken speculars
 base*=C(.94+.07*field(x*.63,y*.63)+.06*cos(x*1.9+y*.45))
 if side:
  base+=col(bell(u,.24),[6,33,35])
  base+=col(bell(u-.95,.32),[35,17,6])
  base*=C(1-.38*bell(u,.034)-.15*bell(u-1,.06))
  for yy in poles:
   for xx in [1.108,1.846,2.58]:
    hot=shade(abs(x),y,xx,yy+.7,.042,.54)
    soft=shade(abs(x),y,xx,yy+.35,.21,1.08)
    base+=col(hot*(51+1.4*(tile-130)+grain*58)+soft*26,[1,.72,.38] if xx!=1.846 else [.48,.85,1])
  for xx,yy in tables:
   if xx*x[0,0]<0:continue
   for oy,rad in [(0,.2),(-.62,.154),(.62,.154)]:
    a=x-xx;b=y-(yy+oy)
    sh=bell(a,rad*1.68)*bell(b,rad*1.68)
    sh2=bell(a+.08,rad*1.51)*bell(b+.11,rad*1.34)
    r=sqrt(a*a+b*b)
    base*=C(1-.27*sh-.22*sh2-.40*sat(1.2-(r-rad)*27))
    base+=col(shade(a,b,0,.24,rad*.65,.16),[29,10,7])
  base*=C(1-.32*bell(u,.32)*band(y,-20.7,-17.25,.6))
  # narrow gold pinstriping on the outer border
  m=1-u
  base=mix(base,rgb([235,179,108])+C(23*rnd),.8*(bell(m-.035,.004)+bell(m-.054,.005)))
  base+=col(spark(m-.13,((y+.3)%.6)-.3,.039,.094),[67,51,26])
 else:
  base+=col(bell(y,.8)*bell(x,1.65),[0,12,18])
  base+=col(bell(abs(x)-4.2,.78),[29,14,6])
  base+=col(bell(x+.2,1.7)*bell(y-2.3,1.7),[14,10,8])
  for j,xx in enumerate(np.linspace(-2.58,2.58,8)):
   base+=col(shade(x,y,xx,.52,.17,.8)*(24+grain*14)+shade(x,y,xx,.44,.043,.69)*(42+grain*60),[(.4,.94,1),(1,.79,.36),(1,.45,.4)][j%3])
  a=x-1.35;b=mx(abs(y-1.6)-.535,0)
  r=sqrt(a*a+b*b)
  base*=C(1-.36*bell(r,.40)-.44*sat((.25-r)*15))
  base*=C(1-.32*shade(x,mx(abs(y-1.49)-.55,0),1.26,0,.286,.225))
  base+=col(bell(a,.17)*bell(y-2.45,.19),[52,6,0])
  # approach dots and slender midcentury inlays, no raised edges
  for xx in np.arange(-3,4)*.2:
   r=sqrt((x-xx)**2+(y-.33)**2)
   base=mix(base,rgb([52,35,65]),sat((.029-r)*120))
   base=mix(base,rgb([245,198,124]),sat((.019-r)*145))
  # Worn, flush commemorative enamel medallion, in the approach behind the bowler
  X=x;Y=y-6.36
  radius=sqrt(X*X+Y*Y)
  motif=sample('surfaces',766-735*sat(abs(X)/2.76)*np.sign(X),247+240*np.clip(Y/.86,-1,1))
  mask=mx(sat((.90-radius)*90),sat((abs(X)-.84)*40)*sat((2.77-abs(X))*80)*sat((.63-abs(Y))*75)*sat((motif[:,:,1]-75)/45))
  base=mix(base,motif*rgb([.96,.88,.83])+rgb([11,6,12]),mask*sat(.76+grain*.4+.1*field(x*5,y*5)))
  base=mix(base,rgb([251,198,135]),(.61+grain*.55)*(bell(radius-.947,.021)+bell(radius-1.014,.01)))
  border=mn(4.5-abs(x),9.06-y)
  base=mix(base,rgb([242,195,129]),.78*(bell(border-.065,.012)+bell(border-.094,.008)))
 return base
def sand(k,u,v):
 x=2.75+2.5*u;y=(v-1)*24
 left=k=='sandL'
 x=x*(-1 if left else 1)
 a=(u+(.17 if left else 0))*.92;b=v*6.7
 # alternate mirrored patches with disturbed boundaries
 g=field(8*u,48*v)
 p=1-abs((a+.035*g)%2-1);q=1-abs((b+.044*g)%2-1)
 paint=sample('surfaces',519+498*p,518+499*q)
 paint+=C(field(x*33,y*34)*8+field(x*4,y*4)*11+field(x*3,y*1.34)*14+brush(u,v*10)*.46)
 paint+=col(u*16-8,[.8,1,1])
 paint*=C(1-.31*bell(u,.035)-.09*bell(u,.24))
 for xx,yy,r,kind in [(((-2.95 if left else 2.95)),yy,.10,0) for yy in poles]+[(a,b,.17,1)for a,b,h in desert]+[(a,b,h*.90,2)for a,b,h in rocks]+[(a,b,h*.42,3) for a,b,h in grass]:
  if (xx<0)!=left:continue
  dx=x-xx;dy=y-yy
  r2=sqrt((dx*.87)**2+dy**2)
  contact=bell(r2,r*1.48)
  patch=shade(dx,dy,-r*.53,-r*.60,r*1.9,r*1.62)
  if kind<2:
   t=sat(-(dx*.53+dy*.72)/.9)
   patch+=.54*bell(dx+.56*t,r*1.5+.12*t)*bell(dy+.72*t,r*1.5+.12*t)
  paint*=1-col(.39*contact+.26*patch+sat((r*1.13-r2)/.075)*.22,[.83,1.12,1])
 return paint
def metal(u,v,gold=False):
 z=sat(v)
 # bright sky / violet horizon / orange bounce
 m=grad(z,[(0,(63,32,39)),(.06,(132,82,59)),(.14,(238,178,118)),(.27,(154,108,94)),(.42,(67,46,58)),(.49,(91,76,79)),(.54,(183,175,177)),(.66,(248,242,220)),(.75,(228,227,220)),(.89,(157,159,173)),(1,(87,66,78))])
 t=(u+.04*sin(v*3))%1
 m*=C(.85+.105*sin(18*t)+.167*sin(30*t))
 m+=col(96*bell(t-.33,.055)+133*bell(t-.63,.017)+101*bell(t-.93,.038)+41*bell(t-.86,.009),[1,.98,.8])
 if gold:
  m=m*rgb([1.09,.765,.40])+rgb([9,2,0])+col(bell(z-.67,.061),[24,36,55])
 return m
def radial(u):return .55+.26*sin(u*tau+.18)-.19*cos(u*2*tau-.2)
def shine(u):
 return 60*bell(u-.34,.038)+107*bell(u-.37,.012)+74*bell(u-.86,.05)+51*bell(u-.7,.016)
def line(base,u,v,a,b,gold=False):
 return mix(base,metal(u,(v-a)/(b-a),gold),band(v,a,b,.005))
def enamel(u,v,a,b,pal):
 z=sat((v-a)/(b-a))
 base=grad(z,pal)
 base*=C(.86+.20*radial(u))
 base+=col((shine(u)+35*bell(z-.84,.045))*(.36+.42*bell(z-.78,.24)),[1,.82,.66])
 return base
ivory=[(0,(137,76,57)),(.27,(221,169,123)),(.72,(255,225,178)),(.93,(255,247,213)),(1,(210,148,97))]
teal=[(0,(23,80,96)),(.3,(38,163,165)),(.63,(102,226,210)),(.88,(195,255,226)),(1,(66,164,168))]
leather=[(0,(77,16,52)),(.24,(169,27,63)),(.62,(230,53,82)),(.84,(243,89,104)),(1,(195,38,69))]
def fitting(k,u,v):
 if k=='post':
  base=enamel(u,v,.19,.8,[(0,(69,51,75)),(.1,(100,107,138)),(.65,(137,163,185)),(.92,(182,196,205)),(1,(76,80,114))])
  base+=col(shine(u)*.81-36*bell(u-.56,.095),[1,.93,.88])
  base*=C(.89+.1*sin(25*u))
  for a,b in [(0,.087),(.087,.17),(.17,.205),(.796,.84),(.84,.90),(.90,1)]:base=line(base,u,v,a,b,True)
 elif k=='table':
  base=enamel(u,v,.1,.78,ivory)
  base+=col((bell(((u*16)%1)-.25,.18)*32-19)*band(v,.19,.68,.12),[1,.9,.85])
  for a,b in [(.01,.078),(.19,.22),(.66,.69),(.78,.845)]:
   base=line(base,u,v,a,b,True)
  base=mix(base,enamel(u,v,.845,1,ivory),sat(400*(v-.845)))
  base=line(base,u,v,.9,.934,True)
 elif k=='seat':
  base=metal(u,.44+.12*sin(u*28)+.16*v)
  base*=C(.62+.25*bell(v-.26,.12))
  base+=col(shine(u)*.66,[.92,.85,.64])
  for a,b,g in [(0,.105,False),(.105,.135,True),(.135,.185,False),(.307,.355,True),(.355,.423,False),(.423,.459,True),(.459,.522,False)]:
   base=line(base,u,v,a,b,g)
  skin=enamel(u,v,.518,.754,leather)
  z=sat((v-.754)/.246)
  dome=rgb([222,52,73])+col(7*z+13*sin(tau*u)*(1-z)+31*bell(z-.08,.06)+43*bell(u-.36,.08)*(1-z),[1,.86,.79])
  skin+=col(field(45*u,v*23)*bell(v-.55,.03)*26,[1,.75,.75])
  skin+=col(-58*bell(v-.699,.004)+30*bell(v-.69,.01)+23*bell(v-.708,.007),[1,.68,.51])
  skin=mix(skin,dome,sat((v-.72)*27))
  skin=mix(skin,rgb([255,189,128]),band(v,.675,.682,.005)*band((u*44)%1,.1,.75,.1))
  base=mix(base,skin,sat((v-.519)*250))
 elif k=='pillar':
  base=enamel(u,v,0,1,ivory)
  for a,b,g in [(0,.105,True),(.105,.135,False),(.22,.3,False),(.31,.36,False),(.36,.60,True),(.60,.65,False),(.66,.74,False),(.9,.94,True),(.94,1,False)]:base=line(base,u,v,a,b,g)
  base=mix(base,enamel(u,v,.41,.56,teal),band(v,.41,.56,.01))
  base+=col(bell(u-.48,.08)*44,[.57,1,.91])
 elif k=='cap':
  base=enamel(u,v,.14,1,teal)
  base=line(base,u,v,0,.14,True)
 elif k=='rim':
  base=metal(u,v,True)
  base=line(base,u,v,.35,.67)
  base=mix(base,enamel(u,v,.68,1,ivory),sat((v-.68)*150))
 elif k=='wire':
  base=metal(v,u,True)*.48
  base+=col(bell((u-.1)%1-.44,.1)*63,[.9,.63,.36])
  base*=C(.95+.08*sin(u*tau+v*15*tau))
  base=mix(base,rgb([33,26,47])+C(12*sin(u*10)),band(v,0,.2))
  base=mix(base,rgb([82,60,80])+col(u*36,[1,.7,.55]),band(v,.21,.42))
  base=mix(base,rgb([175,95,60])+col(u*41,[1,.7,.5]),band(v,.44,.60))
 return base
def ball(u,v,id):
 a=(u-.5)*tau;b=(v-.5)*pi
 x=sin(a)*cos(b);y=cos(a)*cos(b);z=sin(b)
 r=field(3*x+sin(4*z),3*z+2*y,id)
 fleck=sin(9*z+2*sin(x*6)+y*4+19*r+field(21*x,21*z)*1.8)
 swirl=(.5+.5*fleck)**3
 t=.46+.24*z+.17*y-.11*x+.095*r+.12*swirl+field(x*7+2*y,z*8,id)*.09+.055*bell(z+.67,.14)
 t-=.22*bell(z+1,.30)
 palette=[[(0,(35,10,32)),(.35,(112,9,36)),(.65,(204,27,43)),(.85,(244,60,61)),(1,(255,118,78))],
 [(0,(14,19,45)),(.32,(6,62,75)),(.64,(6,138,155)),(.81,(29,184,181)),(1,(118,230,199))],
 [(0,(68,20,30)),(.4,(162,71,5)),(.68,(239,142,13)),(.87,(255,186,28)),(1,(255,223,92))]][id]
 base=grad(t,palette)
 base+=col(158*bell(z-.65,.069)*bell(x+.36,.32)*sat(4*y)+64*bell(z-.64,.2)*bell(x+.36,.41)*sat(4*y),[1,.98,.81])
 base+=col(178*bell(z-.39,.049)*bell(x-.49,.11)*sat(4*y)+108*bell(z-.56,.10)*bell(x-.55,.058)*sat(4*y),[1,.93,.84])
 base+=col(110*bell(z-.35,.27)*bell(y-.22,.17)*sat(x)+30*bell(z+.31,.13)*bell(x,.62)+38*bell(z-.74,.08)*sat(-y*4),[.96,.85,.67])
 for px,pz in [(-.07,.77),(-.32,.29),(-.55,.47)]:
  ang=.38+id*1.39
  X=x*cos(ang)+y*sin(ang);Y=y*cos(ang)-x*sin(ang)
  py=math.sqrt(1-px*px-pz*pz)
  d=sqrt((X-px)**2+(Y-py)**2+(z-pz)**2)
  base+=col(bell(d-.124,.017)*(z-pz)*-860,[1,.75,.56])
  base=mix(base,base*.19+rgb([8,2,4])+C(24*bell(d-.09,.018)*sat((z-pz)*19)),sat((.111-d)*82))
 return base
def deco(k,u,v):
 if k=='top':
  x=2*u-1;y=2*v-1;d=sqrt(x*x+y*y)
  base=rgb([247,215,168])+col(13-8*x+12*y-16*bell(d-.98,.05)+16*bell(d-.93,.025),[1,1,1])
  base=mix(base,rgb([176,94,42]),.7*bell(d-.82,.009)+.8*bell(d-.867,.012))
  # subtle embossed maker's mark
  badge=sample('surfaces',768+sat(x*1.42+.50)*475-237,248-sat(y*1.42+.5)*473+237)
  base=mix(base,badge,sat((.34-d)*105)*.67)
  for i in range(4):
   a=i*pi/2
   base=mix(base,rgb([199,109,48]),spark(x-.595*cos(a),y-.595*sin(a),.064,.081))
 elif k=='return':
  t=sat((v-.13)/.67)
  base=sample('streamline',3+1764*u,500-496*t)
  base=base*rgb([.93,.85,.86])+rgb([13,9,11])
  base*=C(.84+.16*radial(u)+.06*bell(u-.11,.04))
  base+=col(bell(u-.1,.055)*34+bell(u-.865,.024)*26+bell(u-.15-.033*t,.016)*27,[1,.83,.69])
  base=line(base,u,v,0,.022)
  base=line(base,u,v,.022,.13,True)
  base=line(base,u,v,.80,.86)
  base=mix(base,enamel(u,v,.86,1,ivory),sat(300*(v-.86)))
  base+=col(-47*bell(v-.14,.014)-40*bell(v-.792,.012),[1,.63,.38])
 elif k=='well':
  x=(u-.5)*1.38;y=(v-.5)*.34
  d=sqrt(mx(abs(x)-.514,0)**2+y*y)
  base=rgb([255,227,186])+C(-32*bell(d-.174,.02)+22*bell(d-.15,.012))
  base=mix(base,metal(u,(d-.077)*49,True),sat((.107-d)*350))
  base=mix(base,rgb([49,27,48])+C(29*bell(y,.048)),sat((.082-d)*240))
  for a in [.5,.15,-.20]:
   base*=C(1-.78*shade(x,y,a,0,.102,.087))
 elif k=='sign':
  base=sample('surfaces',5+1524*u,509-506*v)
  base*=C(1-.15*bell(v,.07)-.095*bell(1-v,.036)-.13*bell(abs(u-.5)-.5,.026))
  base=base*rgb([.94,.91,.86])+rgb([10,6,8])
 elif k=='wall':
  base=sample('streamline',8+1757*u,880-363*sat((v-.23)/.57))*.83
  base=mix(base,enamel(u,v,.83,1,leather)*.94,sat((v-.804)*141))
  base=mix(base,enamel(u,v,0,.25,leather)*.74,sat((.235-v)*60))
  base=line(base,u,v,.88,1,True)
  base=line(base,u,v,0,.08)
  base*=C(.78+.24*v)
 elif k=='pit' or k=='lining':
  base=rgb([43,27,43])+col(17+23*bell(v-.43,.27)-19*bell(abs(u-.5)-.5,.09)-15*bell(v,.13),[1,.74,.69])
  base+=col(-14*bell(((u*13+.5)%1)-.5,.07)+10*bell(((u*13+.5)%1)-.38,.08),[1,.78,.68])
  if k=='lining':
   base+=col(bell(u,.3)*36,[1,.32,.21])
   base=mix(base,enamel(u,v,.69,1,leather)*.91,band(v,.77,1))
   base=line(base,u,v,.88,1,True)
  else:
   base*=C(.58+.2*sin(pi*u))
   base=line(base,u,v,.253,.34)
   base*=C(1-.57*bell(v-.302,.09))
 return base
def nature(k,u,v):
 if k=='stone':
  # soften seam on rock's back
  base=sample('surfaces',1031+495*u,1019-492*v)
  base*=C(.56+.49*v+.07*cos(u*tau)+.06*field(u*11,v*2))
  base+=col(bell(v-.83,.14)*31,[1,.91,.79])
 elif k=='grass':
  base=grad(v,[(0,(115,52,36)),(.42,(197,104,38)),(.85,(254,193,73)),(1,(255,234,141))])
  base+=C((u-.5)*39+27*bell(u-.24,.038))
 else:
  trunk=k=='trunk'
  n=12 if trunk else 8
  p=(u*n+.039*sin(29*v+u*tau*3)+.052*field(u*n*1.4,v*8))%1
  t=.38+.30*radial(u+.1)+.23*v-(.31 if trunk else .09)*bell(v,.14)+.13*bell(v-.91,.16)
  t+=.12*sin((p-.18)*tau)+.055*bell(p-.33,.09)-.18*bell(p-.94,.094)-.08*bell(p-.01,.11)
  t+=.06*field(u*n*3,v*11)
  if not trunk:t+=.067-.048*bell(v-.19,.095)
  base=grad(t,[(0,(47,28,45)),(.26,(42,65,58)),(.46,(42,107,72)),(.61,(68,137,75)),(.81,(125,167,76)),(.98,(188,189,80)),(1.28,(236,210,120))])
  q=(v*(24 if trunk else 14)+.42*sin(tau*(np.floor(u*n)+.4)*.25))%1
  a=(p-.385);b=(q-.5)
  base+=col(bell(a,.10)*bell(b,.135)*-72+bell(a,.055)*bell(b-.052,.061)*182+bell(a-.04,.036)*bell(b-.10,.048)*67,[1,.82,.57])
  base+=col(bell(v-.034,.055)*23,[1,.39,.12])
 return base
def light(k,u,v):
 if k=='rail':
  base=grad(v,[(0,(28,67,86)),(.16,(31,99,121)),(.22,(29,173,166)),(.33,(62,211,196)),(.39,(182,255,218)),(.46,(111,237,221)),(.56,(86,223,207)),(.61,(242,255,224)),(.65,(70,227,204)),(.79,(32,152,159)),(.82,(19,103,116)),(.88,(235,153,67)),(.94,(80,41,57)),(1,(24,32,53))])
  t=mn(u,1-u)
  base*=C(1-.40*bell(t,.007)-.18*bell(t-.018,.005)+.042*sin(17*u))
  base+=col(bell(v-.5,.056)*bell(t-.15,.06)*72,[1,.66,.39])
  chip=field(u*120,v*10)+field(u*510,v*53)
  base=mix(base,rgb([218,155,97]),sat((chip-.54)*12)*bell(v-.60,.12))
 else:
  i=int(k[-1])
  angle=(u-.5)*tau
  z=(v-.42)/.44
  glint=bell(z-.43,.33)*(bell((u%0.5)-.139,.037)+bell(u%0.5-.405,.043))
  t=.25+.66*bell(z,.79)+.18*sin(angle*2)*cos(z)-.27*bell(v-.87,.083)
  low,mid=[((205,76,27),(255,184,49)),((148,18,67),(255,77,119)),((5,111,140),(43,222,197))][i]
  base=grad(t,[(0,low),(.52,mid),(1,[(255,248,166),(255,192,144),(199,255,206)][i])])
  base+=col(glint*141+bell(z+.2,.25)*38+bell(z+.71,.066)*64,[1,1,.9])
  base=mix(base,metal(u,(v-.871)/.129,True),sat((v-.868)*233))
 return base
def bake():
 for j,(w,h) in enumerate(size):
  canvas=np.zeros((h,w,4),'f');canvas[:,:,3]=1
  for k,(i,x,y,ww,hh) in rect.items():
   if i!=j:continue
   u,v=grid(ww,hh)
   if k in ['dance','left','right']:base=floors(k,u,v)
   elif k.startswith('sand'):base=sand(k,u,v)
   elif k.startswith('ball'):base=ball(u,v,int(k[-1]))
   elif k in ['trunk','arm','grass','stone']:base=nature(k,u,v)
   elif k in ['top','well','return','sign','wall','lining','pit']:base=deco(k,u,v)
   elif j:base=light(k,u,v)
   else:base=fitting(k,u,v)
   if k not in ['left','right','dance','sandL','sandR']:
    base+=C(brush(u*ww/340,v*hh/340)*(.43 if k=='sign' else .82))
   canvas[y:y+hh,x:x+ww,:3]=sat(base/255)
  img=bpy.data.images.new('paint',width=w,height=h,alpha=False)
  img.colorspace_settings.name='Non-Color'
  img.pixels.foreach_set(canvas.ravel())
  img.filepath_raw=os.path.abspath('tmp/coat%d.jpg'%j)
  img.file_format='JPEG'
  img.save(quality=97)
  bpy.data.images.remove(img)

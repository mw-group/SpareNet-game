"""Deterministic sRGB paint for the ice rink. All dimensions here are in atlas pixels.
Run standalone or as part of make.py. No external art files."""
import numpy as np, math, sys, json, random
from PIL import Image, ImageDraw, ImageFilter
from numpy import exp,pi,cos,sin,sqrt,abs,minimum as mn,maximum as mx
rng=np.random.default_rng(3449)
random.seed(67253)
atlas=Image.new("RGB",(2048,2048))
rect={}
def C(s):
 if isinstance(s,str):return np.array(list(bytes.fromhex(s)),np.float32)
 return np.asarray(s,dtype=np.float32)
def ch(a):return np.asarray(a,dtype=np.float32)[...,None]
def blend(a,b,t):return C(a)+(C(b)-C(a))*ch(t)
def clip(x):return np.clip(x,0,1)
def sm(a,b,x):
 t=clip((x-a)/(b-a));return t*t*(3-2*t)
def ga(x):return exp(-x*x)
def G(x,y,w,h):return exp(-(x/w)**2-(y/h)**2)
def mix(t,*knots):
 col=C(knots[0][1])
 for (a,c),(b,d) in zip(knots,knots[1:]):col=blend(col,d,clip((t-a)/(b-a)))
 return col
def noise(x,y):
 # cubic interpolated value noise
 a=np.floor(x).astype(int); b=np.floor(y).astype(int)
 w=sm(0,1,x-a);v=sm(0,1,y-b)
 def f(i,j):return lut[(b+j)%251,(a+i)%251]
 return (f(0,0)*(1-w)+f(1,0)*w)*(1-v)+(f(0,1)*(1-w)+f(1,1)*w)*v
lut=rng.standard_normal((251,251)).astype('f')
def N(a,b,k=0):return noise(X*a+k,Y*b-k)
def start(name,x,y,w,h,ss=1):
 global X,Y,W,H,S,field,im,box
 S=ss
 W,H=(w-12)*ss,(h-12)*ss
 Y,X=np.mgrid[:H,:W].astype(np.float32);X=(X+.5)/W;Y=(Y+.5)/H
 box=x,y
 rect[name]=(x+6.5,y+6.5,w-13,h-13)
def end(a,grain=1.8):
 a=a+ch(rng.normal(0,grain,(H,W)))
 im=Image.fromarray(np.clip(a+.5,0,255).astype('uint8'),'RGB')
 if S!=1:im=im.resize((W//S,H//S),Image.Resampling.LANCZOS)
 atlas.paste(Image.fromarray(np.pad(np.array(im),((6,6),(6,6),(0,0)),mode='edge')),box)
def poly(pts,blur=0,pen=0):
 img=Image.new('L',(W,H)); d=ImageDraw.Draw(img)
 pts=[(int(a*W),int(b*H)) for a,b in pts]
 if pen:d.line(pts,255,width=max(1,int(pen*S)),joint='curve')
 else:d.polygon(pts,255)
 if blur:img=img.filter(ImageFilter.GaussianBlur(blur*S))
 return np.array(img,dtype='f')/255
def star(x,y,r,tall=1):
 # distance to scalloped star
 u,v=abs(x)/r,abs(y)/(r*tall)
 return mn(u+v+8*u*v,1.5*(mx(u,v)*1.32+abs(u-v)*2.7))
def gold(x,y):
 return mix(.5+.38*cos(6*x+4*y)+.12*sin(14*x-3*y)+.05*sin(y*41),
   (0,'814125'),(.28,'cf7b33'),(.51,'ffc358'),(.76,'e99b37'),(.91,'ffdc77'),(1,'fff6bb'))
def glint(x,y,w,h):
 u,v=abs(x)/w,abs(y)/h
 return clip(ga(u*4)*ga(v*4)+.7*ga(u*26)*ga(v*1.65)+.7*ga(v*26)*ga(u*1.65)+.23*ga(u*2)*ga(v*2))
def startrim(a,x,y,r,tall=1):
 t=star(x,y,r,tall)
 sc=star(x,y-.1*r,r,tall)
 a=blend(a,'381b2a',sm(1.8,.85,sc)*.7)
 a=blend(a,'7c4026',sm(1.19,1.04,t))
 a=blend(a,blend('d47a27','fff4ac',clip(.65-.32*np.sign(x*y)-y/r)),sm(1.03,.9,t))
 return blend(a,'fffce0',glint(x+.07*r,y+.06*r,r,r))
def timber(u,v):
 # flowing paint grain with pointed cathedrals
 i=np.floor(u)
 m=noise(1.4*u,1.8*v)
 f=u+.045*noise(3.1*u,.92*v)+.14*m+.016*noise(9*u,2*v)
 p=f*40+3*noise(3*f,1.56*v)
 return 3*m+3.6*noise(12*f,1.6*v)+1.5*noise(51*f,7*v)+1.5*sin(p)+3*sm(.72,1,sin(p+.7))*noise(u*5,v*5)+2.2*noise(24*f,v*20)
def boards(approach):
 if approach:
  start('approach',0,0,1024,1024)
  x=(X-.5)*9.192; y=-.065-Y*8.93
  u=(x+.04)/.24; v=(y+9)/2.6
 else:
  start('walk',0,1024,480,1024)
  x=.864+1.536*X;y=(1-Y)*7.8-.005
  u=(x-.864)/.268;v=y/2.6
 i=np.floor(u)
 t=v+i/3+.09*sin(i*4.65)
 j=np.floor(t)
 b=noise(i*3,j*4+4)
 if not approach:b=noise(i*3,(j%3)*4+4)
 # ice-blond maple with blue underglaze
 c=blend('79b4da','c9f7fa',clip(.62+.176*b+.095*sin(2*i)))
 mott=N(9,8)+N(38,28)*.36+N(130,98)*.29
 c+=ch(timber(u,v)*1.32+mott*2)
 # lacquered sky and glass streaks
 t0=y+.045*noise(x*2,y*8)+.008*N(12,290)
 if approach:
  ax=abs(x)
  c=blend(c,'547bb9',.30*sm(0,4.2,ax)+.15*sm(4,9,-y))
  c=blend(c,'3665ae',.32*G(ax-3.45,y+.15,1.26,1.03))
  c+=ch((18*G(x,t0+.8,1.1,3)+11*G(x+1,t0+4,1.8,2.0)))
  for k in range(-2,3):
   u0=x-k*1.25+N(3,89,k*8)*.025
   c=blend(c,['ffe9a1','fbd1ff','83ffe1'][k%3],.35*G(u0,t0+1,.18,1.9))
   c+=ch(21*G(u0,t0+.45,.06,1.2))
  # golden fillets with indigo shadows and small aiming inlays
  mesh=abs(ax-2.83)-.034
  c=blend(c,'254678',sm(.017,0,mesh))
  c=blend(c,gold(x,y),sm(.009,-.003,abs(mesh+.019)-.007))
  a=(y+1.02)%2.6-1.3
  c=blend(c,'234473',sm(.018,-.004,abs(ax-2.83)+.53*abs(a)-.135))
  c=startrim(c,ax-2.83,a,.121,1.92)
  for k in range(-3,4):
   d=x-.192*k; e=y+1.525+abs(k)*.072
   f=mx(abs(d)*1.97-e-.062,e-.062)
   c=blend(c,'2c5982',sm(.010,-.008,f))
  for k in range(-3,4):
   d=x-k*.192; e=y+4.4
   c=blend(c,'396586',sm(.032,.018,np.hypot(d,e)))
  # reflection of return and actual contact
  xx=abs(x-1.35)-.136; yy=abs(y+1.6)-.67
  ring=np.hypot(mx(xx,0),mx(yy,0))
  c=blend(c,'34529b',.42*G(x-1.38,t0+2.29,.43,1.03)+.42*ga(ring/.215))
  c=blend(c,'242046',.92*sm(.155,.05,ring))
  c*=ch(1-.2*exp(y*12))
 else:
  c=blend(c,'4577b2',.49*sm(1.15,2.39,x)+.39*ga((x-.864)/.15))
  s=(y-1+1.3)%2.6-1.3
  c+=ch((G(x-1.32,s,.35,.58)*25+G(x-1.14,s,.12,.65)*23))
  ax=x-1.026
  c=blend(c,'374a84',.55*sm(.207,.109,abs(ax)))
  c=blend(c,blend('1d3565','477bb4',clip(.6+.23*sin(58*ax)+s*.1+.22*N(2,5))),sm(.136,.132,abs(ax)))
  c=blend(c,gold(ax*7,y),sm(.01,.005,abs(abs(ax)-.121)))
  c=blend(c,'fff8be',sm(.004,.002,abs(abs(ax)-.079))*.81)
  c=startrim(c,ax,(s+.65)%1.3-.65,.078,2.52)
  c=startrim(c,ax,s%1.3-.65,.045,1.45)
  dy=(y-1+.975)%1.95-.975
  for k in range(4):
   cy=k*1.95+1
   mask=G(x-2.18,y-cy,.4,.46)
   c=blend(c,['73ffe4','da8aff'][k%2],mask*.89)
  c+=ch(25*G(x-2.08,dy,.24,.27))
  c=blend(c,'214173',.75*G(x-2.21,dy,.132,.26))
  # glacier shadow
  c*=ch(1-.31*sm(2.02,2.405,x)-.21*ga((x-2.4)/.055))
 dx=abs((u+.5)%1-.5)*.245
 dy=abs((t+.5)%1-.5)*2.6
 dist=mn(dx,dy)
 c+=ch(26*ga((dx-.012)/.005)+16*ga((dy-.016)/.008)-18*ga((dist)/.019))
 c=blend(c,'20436a',sm(.007,.0015,dist)*.87)
 # varnish scuffs
 scratch=N(135 if approach else 32,19)+N(382 if approach else 105,44)*.42
 c+=ch((sm(1.35,2.46,scratch)*22-sm(-1.45,-2.4,scratch)*13))
 if not approach:
  w=sm(.95,1,Y); c=blend(c,c[:1],w)
 end(c,1.55)
boards(True);boards(False)
def glacier(i):
 start('ice'+str(i),1024+i*128,0,128,1024)
 # 0.00..0.235 crown  .235.. .625 body .625..1 root
 t=Y+.018*N(2,4,i*20)+.007*N(8,13,6)
 scheme=[
 ('ffffff','b2ebff','58bceb','2982d0','154798','263377','82daef'),
 ('effbff','99d9ff','419cdb','336fc6','303c9c','243075','60aea6'),
 ('f5fcff','d9fcff','95ebfc','59bef3','3083cf','255ea1','8ff8ee'),
 ('fffaff','cfe3fe','a296ef','4b76d4','293c94','43389e','b4a9ff'),
 ('e8fbff','a8f2ff','5cc6e9','2d8bd1','2b56a3','1f4286','69d9e7'),
 ('fffaff','d4eafa','6e9ef6','445fc0','2f4599','393885','958df0'),
 ('ffffff','d8f9ff','99e6ff','55a3e2','4372d6','4342a3','9fceff'),
 ('dafbff','9adbff','539be6','1d6dc0','24468c','162e70','6390e0')][i]
 c=mix(t,*zip([0,.15,.239,.45,.735,.90,1],scheme))
 n=7*i
 u=X+.24*Y+.07*N(2,7,n)+.016*N(6,12,n)
 r=noise(u*6,Y*4-n)
 b=r*.64+.32*noise(u*14,Y*15)+.25*noise(u*25,Y*16)+.19*N(58,71,n)+.19*N(30,122,n)
 c+=ch(12*b+4*N(10,12,n))
 # internal striae and refracted shards
 for j in range(20):
  px=random.uniform(-.35,1.3);py=random.uniform(.12,1.2)
  side=random.choice([-.95,.95]);ht=random.uniform(.095,.6)
  w=random.uniform(.06,.66)
  dx=(X-px)+(Y-py)*side*.98+.008*b
  dy=(Y-py)/ht
  v=clip(1-dy**2)**2*sm(.014,-.006,abs(dx)-w*.5*(1-dy))*sm(-.04,.02,dy+1)
  if j%3==1:c=blend(c,'1d2691',.23*v)
  else:c=blend(c,random.choice(['bbffff','fff8ff','75faff','9b8dff']),v*random.uniform(.06,.29))
 # reflected color and etched fractured planes
 c=blend(c,'60f4ff' if i%3 else 'ffb6ff',.35*clip(G(X-.25+.4*(Y-.67),Y-.63,.27,.22)*(.81+.24*b)))
 c=blend(c,'d4feff',.27*sm(.28,.085,t))
 for j in range(7):
  px=random.random();py=random.uniform(.13,.94)
  d=(X-px)-random.uniform(-2.,2.)*(Y-py)+.006*b
  c+=ch(20*ga(d/.013)*ga((Y-py)/.074))
 # branching frost veins
 def vein(x,y,vx,vy,width,depth):
  pts=[(x,y)]
  for k in range(6):
   x+=vx/6+random.gauss(0,.035);y+=vy/6+random.gauss(0,.004)
   pts.append((x,y))
   if depth and k==2:vein(x,y,-vx*.65,vy*.36,width*.68,depth-1)
  lines.append((pts,width))
 lines=[]
 for j in range(3):vein(random.random(),random.uniform(.18,.26),random.uniform(-.58,.58),random.uniform(.024,.16),random.uniform(1,2.3),2)
 vein(.02,.64+random.uniform(-.1,.1),.94,random.choice([-.15,.15]),1,1)
 cracks=np.zeros_like(Y)
 for pts,w in lines:cracks=mx(cracks,poly(pts,.44,w))
 c=blend(c,'d6fcff',cracks*sm(.86,.125,Y)*.84)
 # wind-blown white frost cap, brushed edges
 crest=.236+.008*N(4,5,n)+.002*N(34,18,n)+.017*ga(X/.18)
 c=blend(c,'e6faff',clip(.65*ga((Y-crest)/.007)+.35*ga((Y-crest)/.026)))
 edge=mn(X,1-X)
 c+=ch((20*ga(edge/.067)+30*ga(edge/.011))*(1+.24*b))
 c+=ch(8*sm(1.45,2.7,N(38,97,n)))
 for j in range(7):
  x=random.random();y=random.uniform(.2,.93)
  c=blend(c,'f8ffff',glint(X-x,Y-y,.154,.036)*(.88 if j<1 and i in (1,3,6) else .204))
 # secondary planes beneath the polished surface
 beam=(Y+.248*X-.6+.18*sin(18*i)+.004*b)
 c=blend(c,'9ffaff',.23*sm(-.004,0,beam)*ga(beam/.087))
 c=blend(c,'55dffc',.15*sm(.031,.029,beam)*ga((beam-.024)/.023))
 c+=ch(17*ga((abs(beam)-.041)/.002))
 c*=ch(1-.18*sm(.87,.998,Y)-.11*sm(.35,.69,Y)*sm(.89,.53,Y))
 c=blend(c,'eafaff',sm(.075,0,Y))
 c=blend(c,'284b8f',.59*sm(.938,1.,Y))
 c+=ch(11*ga((Y-.959)/.021))
 end(c,1.75)
for i in range(8):glacier(i)
def face():
 start('showcard',480,1024,624,488,2)
 # in elevation, x=-1.13..1.13. h=-.13..1.695
 x=X*2.26-1.13;h=1.695-Y*1.825;u=abs(x)
 # upper quadrant line, opening with square returns, fluted legs
 d=1.695-h-.038*u**2-.39*mx(0,(u-.60)/.53)**2.6
 v=mx(h-.9975,u-.76)
 p=noise(x*8,h*6)+.6*noise(x*28,h*27)+.24*noise(x*125,h*53)
 c=blend('142252','3977ae',clip(.16+h*.49+.23*sin(7*h)+.17*cos(x*7)+.072*p))
 c*=ch(.63+.37*sm(.02,.19,d))
 c+=ch(11*ga((v-.104)/.033))
 # enameled edge, arched brass molding
 g=gold(x*1.3,h*1.6)
 def fillet(c,r,w):
  c=blend(c,'3c1a25',.72*ga(r/(1.85*w)))
  c=blend(c,g,sm(w+.002,w-.003,abs(r)))
  return c+ch(56*ga((r-.61*w)/(.19*w))-41*ga((r+.72*w)/(.21*w)))
 # lower edge of lintel
 f=v+.038*ga((u-.76-h+.9975)/.093)
 c=fillet(c,f-.032,.019)
 c=fillet(c,f-.082,.006)
 c=fillet(c,d-.134,.008)
 # flutes
 for i in range(3):
  r=(u-.83-.041*i+.018*sin(h*3.2))
  c=blend(c,fillet(c,r,.012),sm(.785+i*.056,.779+i*.056,h))
 c=fillet(c,h-.069,.022)
 # twin tapered gilt wings with stepped feathers
 for j in range(3):
  t=h-1.263-j*.058-u*.04
  b=mx(abs(t)-.024,u-.58-j*.083-t*.96)
  c=blend(c,'121339',.83*sm(.05,.005,b))
  c=blend(c,g,sm(.004,-.003,b))
  c+=ch(sm(.004,-.003,b)*(52*ga((t-.013)/.006)-61*ga((t+.019)/.004)))
 c=startrim(c,u-.88,h-1.214,.119,1.37)
 c=startrim(c,u-.636,h-1.18,.035)
 # enamel medallion
 y=h-1.365;r=np.hypot(x,y)
 c=blend(c,'100d2f',.92*sm(.37,.285,np.hypot(x,y+.024)))
 c=blend(c,blend('7c122b','ec4131',clip(.63+y*1.9+.13*cos(15*x)+.05*p)),sm(.287,.267,r))
 c=fillet(c,r-.273,.014);c=fillet(c,r-.24,.0045)
 c=blend(c,'fff6b1',.94*glint(x+.185,y-.20,.12,.14))
 # three pins
 for side in (True,False):
  if side:
   t=y+.002+(u-.1)*.25; z=u-.106-y*.21; size=.83
  else:t=y;z=x;size=1.
  t/=size;z/=size
  w=.022+.043*ga((t+.092)/.083)+.016*ga((t-.136)/.039)
  b=mx(abs(z)-w,mx(-.167-t,np.where(t>.118,np.hypot(z,t-.135)-.038,t-.18)))
  c=blend(c,'751627',sm(.013,.003,b))
  pin=blend('ffebbe','fffef6',clip(.51-7*z))
  pin=blend(pin,'dc3427',sm(.007,.004,mn(abs(t-.052),abs(t-.077))))
  c=blend(c,pin,sm(.003,-.003,b))
 c=blend(c,'ffffff',glint(x+.077,y+.205,.052,.064))
 # weathered snowy crest
 line=d-.075-.014*sin(x*12)-.008*sin(x*29)-.004*p
 c=blend(c,'151d51',.78*sm(.061,.002,line))
 c=blend(c,mix(line,( -.05,'e2faff'),(-.023,'ffffff'),(-.008,'bce1ff'),(.0,'88aade')),sm(.003,-.003,line))
 end(c+ch(2*p),2.1)
face()
def cabinet(endface):
 if not endface:start('cab',480,1512,624,208,2);x=(X-.5)*1.36
 else:start('nose',480,1720,274,328,2);x=(X-.5)*.42
 h=.611*(1-Y)
 u=abs(x)
 p=noise(x*18,h*8)+.52*noise(x*42,h*42)+.41*noise(x*140,h*112)
 # enamel and metallic flared foot
 c=mix(h,(0,'242139'),(.034,'754333'),(.038,'f8b953'),(.052,'815032'),(.064,'27192c'),(.09,'19366c'),(.12,'235388'),(.32,'397fb9'),(.478,'579cce'),(.58,'3566a4'),(.61,'162f4c'))
 c+=ch((6*p+7*sin(18*x+2*h)+10*ga((x+.12)/.023)))
 g=gold(3*x,2*h)
 def trim(c,t,w):
  c=blend(c,'321b2b',sm(w+.018,w,abs(t+.006))*.7)
  c=blend(c,g,sm(w+.002,w-.001,abs(t)))
  return c+ch(68*ga((t-w*.54)/(.2*w))-45*ga((t+.76*w)/(.24*w)))
 if not endface:
  # sweeping two-tone veneer stripes, star on bullseye 
  a=h-.225-.18*(u/.68)**1.35
  c=blend(c,'103361',sm(.014,-.001,a)*.67)
  c=trim(c,a,.014);c=trim(c,a+.035,.005)
  c=trim(c,h-.46,.005)
  for j in range(3):
   b=mx(abs(h-.339+j*.026-u*.049),u-.478+j*.106)
   c=trim(c,b,.0065)
  r=np.hypot(x,h-.326)
  c=blend(c,'142445',.74*sm(.153,.118,np.hypot(x,h-.315)))
  c=blend(c,blend('93242d','ea4835',clip(.52+4*(h-.33))),sm(.128,.116,r))
  c=trim(c,r-.123,.009)
  c=trim(c,r-.103,.002)
  c=startrim(c,x,h-.326,.081,1.12)
  c=startrim(c,u-.567,h-.21,.035,1.28)
 else:
  a=h-.201-.235*x+.89*x*x
  c=trim(c,a,.014);c=trim(c,a-.041,.01)
  c=startrim(c,x,h-.38,.106,1.14)
  c=startrim(c,x+.116,h-.292,.024,1.15)
  c=startrim(c,x-.113,h-.407,.021,1.15)
  c+=ch(35*glint(x+.015,h-.407,.11,.14))
 # rim shading
 c*=ch(1-.41*ga((h-.504)/.041)-.26*ga((h-.079)/.036))
 c=trim(c,h-.091,.015)
 c=trim(c,h-.119,.003)
 c=trim(c,h-.492,.012)
 c=blend(c,'fff2c5',.82*glint(x+.151,h-.094,.136,.081))
 # narrow corner binding in spun brass
 et=mn(X,1-X)*(.42 if endface else 1.36)
 bound=blend('5c332b','ffcc72',clip(.55-.34*cos(221*et)+.21*sin(67*h)+.13*cos(55*h)))
 bound+=ch(47*ga((et-.008)/.003))
 c=blend(c,bound,sm(.02,.016,et)*sm(.112,.122,h)*sm(.487,.475,h))
 c*=ch(1-.16*ga((et-.023)/.013))
 scuff=noise(x*54,h*302)+.35*noise(x*167,h*536)
 wear=clip((ga((h-.138)/.019)+ga((h-.47)/.024))*.83*sm(.84,1.8,scuff))
 c=blend(c,'ffc97b',wear)
 end(c,2.3)
cabinet(False);cabinet(True)
def ball(i):
 start('ball'+str(i),1104+314*i,1024,314 if i<2 else 316,400,2)
 a=(X-.5)*pi*2;f=Y*pi
 x=sin(a)*sin(f);y=cos(f);z=cos(a)*sin(f)
 # 3-D clouding in the resin
 q=noise(x*3+y,z*2-y*2+i)+.23*noise(x*9+y*3,z*9-y*4+i)
 v=noise(6*x+1.3*q,5*y+z*3+q)+.24*noise(x*13,14*y+z*9)
 m=clip(.61+.32*y+.19*x+.043*v+.058*q)
 c=mix(m,*zip([0,.26,.5,.68,.9,1],[['330f28','720e25','ba172a','e72d36','fa5e46','ff8b63'],['08283b','07405a','076788','119fa9','29d4ce','68fff3'],['62222a','a74017','d87114','faab1d','ffdc47','ffe483']][i]))
 c+=ch(15*sm(.78,.996,sin(5*q+2*v))*sm(.36,.91,m))
 c+=ch(35*ga((y+.65)/.13)+34*ga((z-.22)/.12)*sm(-.6,.1,y))
 c=blend(c,'23132e',sm(-.52,-.95,y)*.92)
 for dx,dy,r in [(-.12,.562,.103),(.186,.568,.098),(.04,.22,.124)]:
  ang=(.25,-.83,1.2)[i];ax,ay=dx,dy-.45
  dx=ax*cos(ang)-ay*sin(ang)+[.08,-.14,.081][i];dy=ay*cos(ang)+ax*sin(ang)+[.456,.60,.28][i]
  R=np.hypot(x-dx,(y-dy)*1.12); front=sm(.2,.5,z)
  c=blend(c,'ffefc5',front*ga((R-r)/.018)*clip(.46+5*(y-dy)))
  c=blend(c,blend('1c1022',c,.62*ga((y-dy+r)/.08)),front*sm(r,r-.017,R))
 # amber and blue window reflections
 for dx,dy,wx,wy in [(-.464,.686,.245,.167),(.58,.48,.16,.18),(.8,.03,.08,.32)]:
  j=x-dx; k=y-dy+x*x*.32-dx*dx*.32
  c=blend(c,'ffe7cd' if dx<0 else 'cbfaff',sm(.1,.55,z)*(.26*G(j,k,wx*1.28,wy*1.48)+.4*sm(1,.56,(j/wx)**2+(k/wy)**2)))
 c=blend(c,'fffef6',sm(.12,.53,z)*clip(glint(x+.39,y-.73,.28,.24)+.81*G(x+.32,y-.704,.052,.051)+G(x-.51,y-.529,.04,.047)))
 end(c,1.32)
for i in range(3):ball(i)
# ball bed. longitudinal axis x, crosswise y
start('bed',754,1720,350,128)
d=mn(mn(abs(X-.143),abs(X-.393)),abs(X-.643))
c=blend('1a2446','7794a8',clip(1.9*abs(Y-.5)+.074*N(6,4)))
c=blend(c,'23213c',.8*G(d,Y-.5,.081,.3))
c+=ch(41*ga((abs(Y-.5)-.449)/.021)+4*N(4,26))
end(c)
start('maple',754,1848,350,104)
c=blend('603027','d89050',clip(.69+timber(3.5*Y,1.3*X)/39+.076*N(5,14)-.28*cos(Y*7)))
c+=ch(19*ga((Y-.136)/.06)-19*ga((Y-.89)/.08))
end(c)
start('rail',754,1952,350,96)
c=mix(Y,(0,'204170'),(.15,'396399'),(.21,'9bc4da'),(.28,'f0f7ed'),(.32,'b3e9ff'),(.47,'488ac1'),(.57,'296092'),(.68,'265589'),(.83,'15325d'),(1,'0b2248'))
c=blend(c,gold(X,Y),sm(.048,.029,abs(Y-.411)))
c+=ch(N(4,38)*3+N(3,3)*5)
end(c)
for j in range(2):
 for k in range(3):
  start('gem%d%d'%(j,k),1104+108*(k+j*3),1424,108,336)
  p=Y+.046*N(2,3,14*k)
  c=mix(p,*zip([0,.23,.27,.64,.91,1],[['fbfff9','80fff2','47d8d5','138f99','77ffdc','25989c'],['fffaff','f7d5ff','cb9dff','8947e3','dd89ff','6530ae']][j]))
  c=blend(c,'efffff',[.14,.49,.01][k])
  v=(X-.27+Y*.67)%1
  c+=ch(12*N(6,9,3*k)+5*N(26,28)+.8*N(60,13)+22*ga(v/.06)+25*sm(.72,.98,X)-[0,0,16][k])
  c=blend(c,'fff9ff',clip(.76*ga((Y-.243)/.014)+.66*ga(mn(X,1-X)/.035)+.65*glint(X-.38,Y-.42,.5,.24)))
  end(c)
for j in range(3):
 start('lamp'+str(j),1752,1424+j*112,296,112,2)
 a=2*pi*X
 c=mix(Y,*zip([0,.22,.52,.74,1],[['297a88','41ebca','aeffde','6cffef','dafcff'],['8350cc','d07dfe','efc1ff','c38aff','f4edff'],['e8752b','ffb336','fff0a2','ffce52','fffbec']][j]))
 c+=ch(17*sin(a*8)+8*sin(a*16)+11*cos(a*3))
 c=blend(c,'ffffff',clip(.57*ga((Y-.54)/.268)+.9*G((X*3)%1-.34,Y-.36,.105,.111)+.68*G((X*3)%1-.44,Y-.71,.056,.21)))
 end(c)
start('brass',1104,1760,472,144)
c=mix(Y,(0,'512033'),(.097,'a05826'),(.18,'e38f35'),(.24,'ffe899'),(.297,'fff7c6'),(.36,'ffcb60'),(.5,'e09437'),(.67,'b1662b'),(.75,'763326'),(.817,'a6531f'),(.925,'fdc267'),(1,'6b2e26'))
c+=ch(N(8,3)*5+N(7,45)*4+39*ga((X-.132)/.067)+24*ga((X-.78)/.048)-32*ga((X-.414)/.048)+8*cos(18*X))
end(c,2.76)
start('rope',1104,1904,472,64,2)
t=.5+.5*cos(2*pi*(14*X+Y*.5))
c=mix(t,(0,'4f2724'),(.18,'7b4029'),(.46,'bd7639'),(.92,'fcd074'),(1,'d29246'))
c*=ch(.61+.39*sin(pi*Y))
end(c+ch(6*N(69,18)))
start('snow',1104,1968,472,80)
p=Y+.09*N(4,3)+.026*N(30,9)
c=mix(p,(0,'6f97c3'),(.13,'9cbcea'),(.33,'d8e9fe'),(.6,'fafaff'),(.81,'e9f8ff'),(1,'8cb7ea'))
end(c+ch(4*N(27,7)))
start('deep',1576,1760,472,144)
c=blend('0d1534','366690',clip(.72-.69*Y+.046*N(8,6)+.16*cos(8*X)))
c+=ch(12*ga((Y-.14)/.066)+3*N(48,21)+4*N(4,68))
end(c)
start('stop',1576,1904,472,144)
c=blend('181629','503242',clip(.92-1.48*abs(X-.5)-.22*Y+.062*N(24,3)+.036*N(76,5)))
c+=ch(6*cos(X*32*pi)+3*N(126,11))
end(c)
if __name__=='__main__':
 atlas.save('tmp/Aurora.jpg',subsampling=0,quality=96,optimize=True)
 json.dump(rect,open('tmp/rect.json','w'))

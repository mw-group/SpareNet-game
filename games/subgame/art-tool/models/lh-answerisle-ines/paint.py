"""Brushes for a baked, unlit albedo. In mm and the sculpt's local loop coordinates."""
import numpy as np
from numpy import sin,cos,exp,sqrt,hypot,abs,pi,maximum as mx,minimum as mn
def sat(x):return np.clip(x,0,1)
def soft(x,a=0,b=1):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def G(x,w=1):
 return exp(-np.square(x/w))
def box(x,y,w,h,r):
 a=abs(x)-w+r;b=abs(y)-h+r
 return hypot(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def oval(x,y,w,h):return (hypot(x/w,y/h)-1)*min(w,h)
def col(c):return np.array(bytes_to_rgb(c),dtype='f') if isinstance(c,str) else c
def bytes_to_rgb(s):return list(bytes.fromhex(s))
def v(a):return np.asarray(a)[...,None]
def mix(a,b,t):return col(a)*(1-v(t))+col(b)*v(t)
def mod(c,d):return col(c)+v(d)
def wave(u):return sin(2*pi*u)
def shade(cat,x,y,z,nx,ny,nz,occ,u,t):
 N=sqrt(nx*nx+ny*ny+nz*nz);nx/=N;ny/=N;nz/=N
 a=abs(x)
 sun=.68*nz-.28*ny-.23*nx
 grain=np.random.default_rng(423).normal(0,1,x.shape).astype('f')
 light=27*sun-87*occ
 rgb=mod('ffbf94',light)
 def brush(c,mask):
  nonlocal rgb
  rgb=mix(rgb,c,sat(mask))
 def fill(c,d,aa=1.55,op=1):
  brush(c,op*soft(d,aa,-aa))
 def glow(c,X,Y,w,h,op=1):
  brush(c,op*G(X,w)*G(Y,h))
 def brass(X,Y,r):
  b=hypot(X,Y)
  fill('522515',hypot(X,Y+3)-r*1.13,3,.8)
  fill('783211',b-r*1.13)
  fill(mix('ab5018','ffca52',sat(.4+.6*Y/r)),b-r)
  fill('ffdf7c',abs(b-r*.79)-1.6,1.65,.9)
  fill('974415',b-r*.63)
  fill(mix('dd791e','ffda60',sat(.49+.55*Y/r)),b-r*.52)
  glow('fffed2',X+r*.2,Y-r*.28,r*.21,r*.14)
 def flower(X,Y,r,petal='fff3cb',low='e89249',k=6):
  q=np.arctan2(Y,X)
  b=hypot(X,Y)
  phase=(q+.08+pi/k)%(2*pi/k)-pi/k
  dx=b*sin(phase);dy=b*cos(phase)-r*.619
  D=oval(dx,dy,.235*r,.407*r)
  fill('6e2a12',D-3.6,4,.81)
  fill(low,D-1.2)
  fill(mix(low,petal,sat(.56+.37*dy/(.39*r)-.33*dx/(.25*r))),D)
  fill(petal,oval(dx+.048*r,dy-.106*r,.121*r,.242*r),2,.76)
  fill('8f430e',b-r*.27)
  fill(mix('e9781f','ffce4b',sat(.57+Y/r*2)),b-r*.225)
  glow('fff4aa',X+r*.07,Y-r*.09,r*.085,r*.08)
 if cat=='face':
  # Skin, underpaint at the hairline, bounced light under the chin.
  rgb=mod('ffc499',10*sun+5*G(x,220)-occ*59)
  rgb-=v(sat(-nz))*[3,22,20]
  brush('ba4a31',.4*G(t-10,.55))
  glow('ffb888',x,z-1210,167,66,.49)
  glow('ffefe2',x,z-1237,98,74,.32)
  glow('ff734a',a-177,z-1086,74,53,.7)
  X=a-181;Y=z-1095
  fill('ff7152',oval(X,Y,41,37),9,.54)
  glow('ffaf72',X+5,Y-10,33,18,.47)
  for i in [-1,0,1]:
   fill('ffba90',oval(X-10*i-.28*Y,Y+9,1.5,6),1.7,.65)
  for dx,dy,r in [(-17,14,3),(-7,20,2),(-26,9,1.7)]:
   fill('ffe7bb',hypot(X-dx,Y-dy)-r,1.25,.82)
  # sunkissed freckles
  for dx,dy,r in [(30,1175,3.1),(56,1160,3.9),(72,1134,2.8),(95,1120,4),(111,1104,2.3),(53,1131,2.8),(131,1114,2.7)]:
   fill('d76b41',hypot(a-dx,z-dy-4*sin(.051*x+dx))-r,1.1,.81)
  # button nose
  X=x;Y=z-1141
  glow('c65334',X,Y+13,42,20,.57)
  fill(mod('f68a59',14*sun),oval(X,Y,31,22),5,.75)
  glow('ffb07b',X,Y-8,21,13,.78)
  fill('bc5532',oval(a-17,Y+9,3.5,2.35),1.5,.86)
  glow('ffdfad',X+6,Y-9,6,3.6)
  # curved open smile and lip, corner dimples
  X=x;Y=z-1084; k=X/59
  top=Y-11*k*k
  bot= -42+53*k*k-Y
  mouth=mx(top,bot*.77)
  glow('ed8a6a',X,Y+33,44,18,.55)
  fill('ffe1b2',mouth-5,3,.89)
  fill('7c3023',mouth-1.45,1.4)
  fill(mix('631f1c','b4372c',sat(-Y/37)),mouth+2)
  tongue=oval(X,Y+38,34,15)
  fill(mix('dc4642','ff8571',sat((Y+48)/21)),mx(mouth+2,tongue),1.5)
  glow('ffab85',X+6,Y+29,10,3,.82)
  fill('7e2c20',hypot(a-58,Y-10)-4.3,1.75)
  # tapered brows
  X=(a-133)/47
  Y=z-(1278-10*X-14*X*X)
  brow=(hypot(X,Y/(9-4*sat(X)))-1)*10
  fill('af4c26',brow-2.3,3,.42)
  fill('54211c',brow-1,1.35)
  fill(mix('792817','a64620',sat(.55+.057*Y)),brow+1.5,1.4)
  # Eyes: warm lash shadow, creamy sclera, amethyst iris and two glints
  X=a-126;Y=z-1179-.08*X
  e=oval(X,Y,54,61)
  fill('bf6142',e-6,10,.38)
  fill('fff0cd',e-2.5,4,.86)
  fill(mix('fffbeb','cda69f',soft(Y,3,53)),e)
  iris=oval(X+4,Y+3,43,56)
  fill('2a1628',mx(e,iris-2),1)
  fill(mix('28203e','9969a9',sat(.36-Y/66)),mx(e,iris+2),1)
  brush('c48eda',sat(-Y/53)*G(iris+10,9)*.67)
  fill(mix('160f24','30203c',sat(.66-Y/79)),oval(X+4,Y-4,29,42),1.25)
  glow('71618a',X+2,Y-30,28,12,.47)
  # brush the upper lashes to a taper
  w=soft(Y+.075*X,-18,46)
  fill('26151f',mx(abs(e-1.85)-(6.5*w+.1),-Y-14-X*.075),1.35)
  glow('634d72',X+3,Y-12,34,23,.42)
  glow('776892',X+3,Y-29,24,14,.5)
  for j in range(2):
   q=(X-42)/(32-j*12)
   lash=Y-13-18*j-17*q*q
   fill('29141e',mx(abs(lash)-12*(1-q),mx(q-1,-q)*33),1.25)
  for sx,sy,rx,ry,color in [(-15,24,10.1,11.6,'fffdfa'),(14,-33,4,5,'ffe2c8'),(-8,-47,2.7,2.8,'ffe9e2')]:
   fill(color,oval(X+4-sx*np.sign(x),Y-sy,rx,ry),1)
  rgb+=v(grain*.87)
 elif cat=='ear':
  rgb=col('ffac7b')+v(light*.84+15*G(t-3,.5)-24*G(t-1,.34))*[.77,1,1]
  brush('c05332',.95*soft(t,3.05,4.55))
  glow('ff925f',a-336,z-1051,15,19,.93)
  # Continue the comb of the surrounding hair over the ear root
  a1=np.interp(u,np.arange(11)*.1,[10,11,12,13,13,13,12,11,10,10,10])
  a2=np.interp(u,np.arange(11)*.1,[3,3,3,3,4,5,5,5,5,4,3])
  uu=.5+np.sign(x)*(.025*a1+.012*t)
  tt=a2-.64*t
  rooted=shade('mantle',x,y,z,nx,ny,nz,occ,uu,tt)
  brush(rooted,soft(t,1.42,1.16))
  brush('78250f',.48*G(t-1.12,.3))
 elif cat in ('bang','mantle','mane','curl','tip','pony','tailtip'):
  # large locks, rippling secondary channels, then bristle grain
  def lock(q,band,scale=1):
   h=wave(q+.24)*.5+.5
   f=wave(q*4+.12*wave(q*1.95))*.46+wave(q*7.3+.21*wave(q*2))*.3+.24*wave(q*14+.28*wave(q*3))
   bristles=wave(q*22+.08*wave(q*8))*.62+.38*wave(38*q)
   d=G(h,.155)
   return (h**.6-.62)*34-24*d+(11*f+bristles*7.2)*scale+(h*.6+.48+.46*f+.16*bristles)*band
  if cat in ('bang','mane','mantle'):
   U=(u-.5); A=abs(U)
   base=10*U+.24*sin(4*pi*U+t*.22)+.3*sin(t*.94+U*4)+.11*sin(U*22+t*.86)
   band=41*G(t-8.65-.61*wave(U*3+.4),1.35)+17*G(t-10.7-.44*wave(U*2),.56)
   field=lock(base,band)
   # front wave combed across forehead into side sweeps
   f=soft(t,6.25,4.25)*soft(A,.209,.144)
   q=t*.49-1.35*G(A,.059)+.28*wave(A*4+.25)-.68*G(A-.154,.037)
   b=34*G(A-.067+.012*sin(t),.037)+20*G(A-.135,.012)
   field=field*(1-f)+f*(lock(q,b,.7)*.87+6-46*G(U,.008)-19*G(t-1.08,.69))
   field-=19*G(A-.156,.009)*G(t-3.45,2.4)
   field-=34*G(t,.72)+18*G(t-13,.67)
   field+=9*G(t-2,.5)-19*soft(t,7,10)*G(z-1064,126)*G(x,167)
   field+=8*G(t-8.2,.42)*soft(z,1235,1440)*(.6+.4*wave(13*u))
   field-=26*G(t-4.37,.97)*G(A-.285,.045)
  elif cat in ('curl','tip'):
   field=lock(u*3+.13*sin(t*1.45),27*G(t-3.6,1.1),.55)-10
  else:
   field=lock(u*5-.39*sin(.68*t),37*G(t-6.43+.4*wave(3*u),1.22),.57)-7-32*G(t-4,.61)
  v1=field+sun*39-95*occ+grain*2.08
  rgb=col('a7351e')+v(v1)*[1,.72,.43]
  rgb=mx(rgb,[57,16,15])
  if cat in ('bang','mantle','curl'):
   # enamel marigold clip
   dx=(x-289)*.76+(y+179)*.67;dy=z-1278
   X=.96*dx+.3*dy;Y=dy*.96-dx*.3
   mask=(x<170)|(y>0)
   X=X+mask*1200
   d=box(X,Y,66,23,13)
   fill('58160e',box(X,Y+6,69,24,14),5,.87)
   fill('9b3c10',d-2,1.8)
   fill(mix('df7312','ffca36',soft(Y,-23,12)),d)
   fill('ffeb86',abs(d+4)-2,2,.9)
   glow('fff8af',X+47,Y-11,8,4)
   flower(X-7,Y,42,'fff584','ec7a04',5)
 elif cat in ('bow','bowEnd','tie','scarf'):
  if cat=='scarf':
   val=15*G(t-3.8,.43)-27*G(t-5,.45)+18*G(t-6.43,.48)-19*G(t-7.92,.32)
   val+=3*wave(t*11+2*wave(u*3))
   val+=28*G(t-7.28,.08)-12*G(t-7.46,.115)
   val+=6*wave(10*u+t*.22)*G(t-6.22,.76)-9*G(u-.5,.035)
  elif cat=='tie':
   val=23*G(t-2.46,.48)+9*wave(4*u)*G(t-2.56,.78)-28*(G(t-1,.38)+G(t-4,.41))+5*wave(5*t)
  else:
   k=(z-1044)/(21+.41*(a-60))
   val=-65*G(k-.1,.22)*G(a-80,49)+22*G(k-.47,.21)+12*G(k+.39,.22)
   val+=28*G(t-2.7,.26)-36*G(t,.52)+6*wave(4*t)
  rgb=col('f14c32')+v(val+grain*2+light*1.28)*[.91,1,.88]
  rgb=mx(rgb,[110,20,16])
  if cat=='scarf':
   brush('ffa064',G(t-7.45,.087)*soft(wave(u*47),-.4,.45)*.94)
  if cat=='bow':
   brush('ffad7c',G(t-2.67,.092)*soft(wave(u*15),-.54,.34))
 else:
  if cat=='smock' or cat.startswith('sleeve'):
   linen=2.4*grain+2*wave(130*u+t*.2)+1.8*wave(t*6-2*u)
   tone=light*1.42+linen-8
   if cat=='smock':
    r=sin((u+.011)*pi*16)
    f=cos(pi*16*u+.16*sin(2*t)+.1*wave(5*u))
    fade=soft(t,12.1,15.6)
    tone+=(f*23-16*G(f+1,.45)+3*wave(32*u))*fade
    tone-=18*G(t-12.91,.44)+38*G(t-8,.46)+50*soft(t,17.1,18)
    tone+=8*G(t-16.63,.33)+14*G(t-13.42,.56)*wave(u*18+.24)
   else:
    crease=4.75+.23*wave(u*3.0)
    tone+=-45*G(t-5,.34)+14*G(t-6.9,.51)-24*G(t-8.99,.51)
    tone+=-19*G(t-crease,.18)*G(u-.1,.3)+9*G(t-crease+.24,.17)
    tone-=18*G(t-3.05-.52*wave(u+.26),.24)*G(u-.89,.165)
    tone+=10*G(t-3.35-.52*wave(u+.26),.27)*G(u-.89,.165)
    tone+=12*G(t-3.6,.82)*(wave(u*4+t*.14)-.5)
   rgb=col('fae9cf')+v(tone)*[.82,1,1.05]
   if cat!='smock':
    fill('ca8d5b',abs(t-7.82)-.032,.06,.86)
    fill('fff8da',abs(t-7.72)-.042,.06)
    fill('ffeab9',mx(abs(t-7.83)-.039,abs((u*33)%1-.5)-.35),.06)
    glow('f7d5ad',u-.6,t-6.1,.33,.22,.3)
    brush('d08e53',G(t-6.8,.075)*.65)
    brush('fff6cf',G(t-6.95,.088)*.72)
   else:
    fill('ce9868',abs(t-16.73)-.033,.061,.79)
    fill('fff6d9',abs(t-16.6)-.052,.045,.86)
    brush('fff4d4',G(t-16.75,.045)*soft(wave(u*84),-.74,.37))
    # double saddle straps
    def strap(d,length,mask):
     ad=abs(d)
     brush('8c4427',.47*G(ad-17,8)*mask)
     fill('622a16',mx(ad-20.6,50*(1-mask)),1.7)
     leather=col('a45127')+v(12*G(d+6,6)+.3*light+3*grain-13*G(ad-14,4))*[1,.88,.74]
     fill(leather,mx(ad-18.6,46*(1-mask)-2),1.65)
     brush('f6bb72',G(ad-12,1.6)*soft(wave(length/17),-.64,.22)*mask)
     brush('ffc97f',.62*G(d+16.3,1.5)*mask)
    arm=(u-np.round(u))*1230
    for sign in [1,-1]:
     b=sign*arm
     f=714-.84*b+.00123*b*b
     d=(z-f)/sqrt(1+(-.84+.00246*b)**2)
     strap(d,b*1.21,((b>-175)&(b<501)).astype('f'))
    strap(a-103-.12*(z-690),z,((z>=646)&(y<0)).astype('f'))
    brass(x+(y<0)*800,z-714,13)
    # honey-coloured pocket apron; rounded bound edge and recessed seam
    X=x+(y>0)*1100
    Y=z-570+4*(1-(x/145)**2)
    W=141-Y*.103
    r=np.where(Y>0,18,34)
    d=box(X,Y,W,124,r)
    fill('8a4126',box(X,Y+7,W+4,127,r),9,.67)
    fill('5b2313',d-1.8)
    l=light*.8+grain*4+Y*.122+14*G(X+48,73)-32*G(d+11,6)+19*G(d+5,2.7)
    l+=2*wave(X/4+wave(Y/243))+1.8*wave(Y/5)
    fill(col('bd662d')+v(l)*[1,.89,.55],d+.75)
    fill('fcb96c',abs(d+4)-1.4,1.6,.78)
    fill('813711',abs(d+17)-3,2.5)
    seam=mn(mx(abs(X)-(W-33),0),18)
    run=np.where(abs(Y)<95,Y,np.where(Y<0,abs(X),X))
    stitch=mx(abs(d+17)-2.62,abs((run+10)%22-11)-7)
    fill('ffe1a0',stitch,1.4)
    brass(abs(X)-101,Y-100,20)
    # embroidered primrose sprig
    p=X+14;h=Y+8
    fill('633916',mx(abs(p+h*.74+7)-3.4,abs(h)-43),2)
    fill('bc9d43',mx(abs(p+h*.74+7)-2.35,abs(h)-42),1.7)
    for dx,dy,c,s,w,l in [(-54,33,.76,-.65,28,13),(-39,-8,.93,.38,23,11),(-18,31,-.29,.956,22,10),(-18,-34,.76,.65,18,7.5)]:
     px=(X-dx)*c+(Y-dy)*s;py=(Y-dy)*c-(X-dx)*s
     d=oval(px,py,w,l)+abs(px/w)**3*2.6
     fill('6f3613',d-2.7,2.7)
     fill(mix('727129','d9c351',sat(.48+.054*py)),d,1.6)
     fill('fff181',mx(d+2,abs(py)-1.4),1.45,.86)
    flower(X-36,Y-12,44,'fffbd6','eea347',6)
  elif cat=='seat' or cat.startswith('jeans'):
   cuff=cat!='seat'
   g=wave(u*80+t*4)+wave(u*72-t*2)
   h=light+4*grain+g*3.34-38*soft(z,310,425)+11*G(z-300,48)
   if cuff:
    h+=11*G(t-1.82+.31*wave(u),.22)-15*G(t-2+.22*wave(u*2),.22)-25*G(t-3,.25)
   rgb=col('396c8c')+v(h)*[.59,.89,.96]
   if not cuff:
    brush('153551',.83*G(x,7))
    brush('ecab69',.55*G(a-7,1.86)*soft(wave(z/13),-.6,.3))
   else:
    d=(u-((.25-10/14)%1))*598
    fill('204060',abs(d)-4,2.6,.6)
    brush('98b7c8',.62*G(abs(d)-6,2)*soft(wave(z/13),-.45,.43))
    h+=16*G(t-4.66,.41)-13*G(t-7,.3)
    fill(col('82a4b9')+v(h)*[.83,.93,.98],3.49-t,.07)
    for ti in [3.94,5.67]:
     brush('284260',.64*G(t-ti,.062))
     brush('ffdda0',G(t-ti-.12,.063)*soft(wave(38*u),-.86,-.2))
    fill('4c7189',abs(d)-3.6,2,.53)
    brush('1a2941',.65*soft(t,6,7.26))
  elif cat.startswith('boot'):
   h=light*1.23+grain*3.5+9*G(z-100,33)-28*G(t-8,.51)
   X=a-128
   la=abs(X)
   h+=29*G(X+29,45)*G(z-86,21)*soft(y,-94,-171)
   rgb=col('9e4727')+v(h)*[.93,.79,.64]
   rgb=mx(rgb,[66,24,15])
   # welt, quarter seam and double row of stitches
   line=y+46+1.13*(z-51)-.007*(z-51)**2
   fill('5d2415',abs(line)-4.7,3)
   brush('e99150',G(line+5,2.56))
   brush('ffcc82',G(line-9,2.35)*soft(wave(z/14),-.63,.3))
   brush('632919',G(X,7)*soft(y,68,99))
   brush('f2984c',G(la-7,2.16)*soft(y,68,99))
   toe=z-94-.0014*X*X+(y+141)*.23
   fill('672716',mx(abs(toe)-3,y+90),1.9)
   brush('ffcf88',G(toe+5,2.4)*soft(wave(X/16),-.75,-.1)*soft(y,-90,-103))
   brush('622618',soft(t,12.21,12.64))
   fill(mod('df9044',h*.62+6*wave(z/6)),12.9-t,.085)
   brush('ffcf80',G(t-13.78,.13))
   brush(mod('80321c',9*G(z-9,7)+3*wave(u*27)+grain),soft(t,14.7,15))
   brush('ffc672',G(t-14.52,.075))
  elif cat.startswith('sole'):
   X=a-129;Y=y+36
   d=hypot(X*.98,Y*.69)
   rgb=mod('7d341e',grain*2+9*wave(d/25))
   fill('cc6b31',abs(d-87)-4,2)
   fill('ae5228',mx(abs(X)-62,abs((Y+.55*abs(X))%29-14.5)-6),2)
  elif cat=='neck':
   rgb=mod('ed996d',light*.68+12)
  else:
   h=light*1.1-8*soft(t,1.5,3.5)
   if cat.startswith('palm'):h+=12-38*G(t-10,.84)
   if cat.startswith('digit'):h+=16*G(t-1.9,1)-15*G(t-.85,.5)-6+9*wave(u*2.0+t*.16)
   if cat.startswith('thumb'):h+=10*G(t-2,1)
   rgb=col('ffb383')+v(h)*[.5,1,1.07]
   if cat.startswith('digit'):
    fill('ffd3ad',oval((u-.666)*125,(t-2.62)*14,10.5,9),2.5,.85)
 return np.clip(rgb,0,255)

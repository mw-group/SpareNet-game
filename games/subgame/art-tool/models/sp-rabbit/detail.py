from numpy import (sin,cos,pi,sqrt,exp,abs,maximum as mx,minimum as mn,arctan2,hypot,floor)
import numpy as np
def sat(x):return np.clip(x,0,1)
def smooth(x,a,b):
 x=sat((x-a)/(b-a));return x*x*(3-2*x)
def ga(x):return exp(-x*x)
def lerp(a,b,t):return a+(b-a)*t
def C(rgb):return np.array(list(bytes.fromhex(rgb)),float)
def mix(a,b,t):
 if type(a) is str:a=C(a)
 if type(b) is str:b=C(b)
 return lerp(a,b,np.asarray(t)[...,None])
def tint(col,t):return col+np.asarray(t)[...,None]
def mul(col,t):return col*np.asarray(t)[...,None]
def hashed(x,y):
 i=(x.astype(np.int64)*5531+y.astype(np.int64)*571343)&0xfffffff
 i=((i^(i>>13))*1274126177)&0xfffffff
 return ((i^(i>>16))&65535)/65535
def noise(x,y):
 i=floor(x);j=floor(y);a=x-i;b=y-j
 a=a*a*(3-2*a);b=b*b*(3-2*b)
 return lerp(lerp(hashed(i,j),hashed(i+1,j),a),lerp(hashed(i,j+1),hashed(i+1,j+1),a),b)-.5
def dashes(t,w=.67):return smooth(abs(t%1-.5),w*.5+.1,w*.5-.1)
def plush(x,y):
 x=x+9*noise(x/35,y/34)+4*noise(x/20,y/14)+2.2*sin((x+y)*.15)+1.2*sin(x*.08-y*.29)
 y=y+7*sin(x/14)+12*noise(x/33,y/44)
 n=11*noise(x/16,y/31)+24*noise(x/4.5,y/17)+20*noise(x/2.1,y/9)
 # stagger feathery tapered strokes, changing sweep at each row
 for a,b,l in [(7.1,31,16),(4.2,19,13)]:
  j=floor(y/b);v=y/b-j
  t=x/a+hashed(j,j)*13+.39*sin(v*pi)
  i=floor(t);u=t-i
  h=hashed(i,j)
  s=(u-.5-.35*(h-.5)*sin(v*2*pi))
  n+=l*sin(v*pi)*((1.18+h)*ga(s/(.05+.14*sin(pi*v)))-ga((s+.22)/.18)-.19)
 return n
def facepaint(col,x,y,z,f):
 X=abs(x)
 # cheek blush and a downy, heart-shaped pair of muzzle cushions
 blush=ga((X-218)/82)*ga((z-872)/48)
 col=mix(col,'ff746d',blush*.81)
 col=tint(col,8*ga((X-217)/92)*ga((z-912)/49)-10*ga((X-286)/89)*ga((z-788)/43))
 col=mix(col,'ffaf8a',ga((X-249)/69)*ga((z-863)/56)*.35)
 m=hypot((X-54)/73,(z-840)/46)
 col=mix(col,'ae5145',ga((m-1)/.22)*.46*smooth(z,884,815))
 col=mix(col,mix('efb69d','fff7da',smooth(z,791,865)),smooth(m,1.15,.63)*.92)
 for i in range(4):
  col=mix(col,'ffc699',ga((z-862-i*6)/2.4)*ga((X-212-i*8)/23)*.36)
  col=mix(col,'e75950',ga((z-860-i*6)/1.6)*ga((X-212-i*8)/21)*.45)
 col=tint(col,f*(.91+.15*blush))
 for i in range(3):
  t=(X-84-i*8)/(102+i*11)
  arc=(848-10*i)+t*(21-17*i)-15*t*t
  col=mix(col,'9f4938',ga((z-arc)/1.35)*smooth(t,0,.16)*smooth(t,1,.48)*.52)
  col=mix(col,'fff6cd',ga((z-arc-2.1)/1.6)*smooth(t,.05,.32)*smooth(t,1,.48)*.41)
 for i,(xc,zc,r) in enumerate([(57,852,3.7),(83,842,3.3),(46,838,2.8),(71,827,2.3),(202,887,4),(224,880,5),(239,892,3),(192,874,2.7),(180,890,2)]):
  col=mix(col,'a4412d' if i<4 else 'cd4846',smooth(hypot(X-xc,z-zc),r+1,r-1)*(.88 if i<4 else .57))
 # thin philtrum and smile shadow
 col=mix(col,'511d1b',smooth(X,4.6,1.2)*smooth(z,821,830)*smooth(z,860,853))
 # velvet rose nose
 h=z-870; r=hypot(X/mx(5,39+mn(2,h*.57)),h/21)
 col=mix(col,'862c28',smooth(r,1.49,.9)*.45)
 col=mix(col,'6b1d20',smooth(r,1.11,1.015))
 rose=mix('bc3031','ff8e7e',smooth(h,-18,13))
 rose=tint(rose,21*ga((X-8)/17)*ga((h-8)/10))
 rose=mix(rose,'8b2423',smooth(hypot((X-23)/7,(h-0.4*(X-23)+4)/3.7),1.1,.76)*.9)
 rose=mix(rose,'ffe5ca',ga((x+9)/10)*ga((h-10)/3.4))
 col=mix(col,rose,smooth(r,.98,.89))
 # espresso eyeliner with an upswept top corner
 ix=X-132;zz=z-943
 ec=zz-.068*ix
 el=hypot(ix/84,ec/45)
 top=21+.217*ix-.00038*ix*ix
 lower=-35+.0048*ix*ix+.067*ix
 border=mx(mx((el-1)*48,zz-top),lower-zz)
 col=mix(col,'a55536',.46*ga((border-1)/11))
 col=mix(col,'753832',smooth(border,4,1))
 scl=mix('c37a4b','fff1cb',smooth(zz-top,0,-23))
 scl=mix(scl,'fffce4',ga((ix+7)/52)*ga((zz+21)/27))
 # iris and limbal ring
 dx=X-116;dy=z-942
 rad=hypot(dx,dy);an=arctan2(dy,dx)
 ir=mix('fbb942','682609',smooth(dy,-33,8))
 ir=tint(ir,(8*sin(31*an+rad*.1)+5*sin(54*an))*smooth(rad,21,37))
 scl=mix(scl,'3d1812',smooth(rad,41,39))
 scl=mix(scl,ir,smooth(rad,36,34))
 scl=mix(scl,'2a0f19',smooth(hypot(dx*.97,dy-2),27,25))
 scl=mix(scl,'6f3632',ga((dy-17)/15)*ga(dx/21)*.55)
 scl=mix(scl,'fffef3',smooth(hypot(x-np.sign(x)*116+11,dy-6),9.2,7.1))
 scl=mix(scl,'fff8c6',smooth(hypot(x-np.sign(x)*116-9,dy+13),4.6,2.4))
 scl=mix(scl,'ffdf7b',.9*ga((dx-15)/8)*ga((dy+26)/3.6))
 col=mix(col,scl,smooth(border,1,-1))
 wing=smooth(ix,51,99)
 line=abs(zz-top-3-8*wing)-(.8+6.4*smooth(ix,-85,-32)+2.9*ga((ix-65)/38))*(1-wing**1.5)
 col=mix(col,'32151a',smooth(line,1.5,-.6)*smooth(ix,-90,-78)*smooth(ix,103,93))
 # eyebrows taper and ruffle at the ends
 b=(X-131)/94
 by=1005+22*b-4*b*b+7*cos(b*2.8)
 half=17*(1-.35*b)*(mx(0,1-b*b)**.49)
 bd=mx(abs(z-by)-half,(abs(b)-.99)*94)
 col=mix(col,'a55333',ga((bd-1)/15)*.41)
 hair=mix('45191a','78321b',smooth(z-by,-11,12))
 hair=tint(hair,noise((X+z)/21,(z-by)/2)*24+ga((z-by-7)/4)*13)
 col=mix(col,hair,smooth(bd+sin(X*.46)*.64,1.5,-1))
 return col
def knit(A,B):
 # arcing, interleaved plies of wool, each rib is two loops
 u=A%1-.5;v=B+.55*abs(u)+.115*cos(2*pi*u)
 d=v%1-.5;off=.246+.058*sin(pi*2*v)
 s=(abs(u)-off)*3.94
 line=mx(abs(s),abs(d)*1.85)
 cap=sqrt(mx(0,1-(s*.96)**2))
 n=-.27+.27*cap+.117*ga((s+.39)/.35)-.13*ga((abs(d)-.51)/.14)-.07*ga((abs(s)-1)/.19)
 n+=.04*cos(14*s+24*v)+.022*sin(27*s+48*v)+noise(A*20,B*14)*.06
 return n
def plait(a,b):
 # Overlapping curved chevrons, two twists in each stitch
 cy=b%1-.5
 t=a-.82*abs(cy)+.13*cos(cy*2*pi)
 w=t%1-.5
 edge=abs(abs(cy)-.247)
 curl=w+.085*sin(2*pi*w)*sin(4*pi*cy)
 n= .13+.17*cos(curl*2*pi)-.16*ga((abs(w)-.5)/.108)
 n+=.117*sin(4*pi*abs(cy))-.28*ga((edge-.25)/.057)
 n+=.066*cos(w*16+abs(cy)*42)+.047*sin(w*31+abs(cy)*59)+.04*noise(a*22,18*b)
 return n
def wool(k,u,v,L,x,y,z,nz):
 if k=='pom':
  a=u*16;b=6*v
  n=plush(u*370,v*170)*1.46+18*noise(a,b)
  return tint(mix('c0bdc5','fffefa',smooth(L,-1,.6)),n)
 if k=='scarf':
  a=22*u+.12*sin(u*8*pi)+.3*sin(4*v);b=2*v-.026*sin(u*6*pi)
  groove=ga((v-.515)/.053)
  n=plait(a,b)
  l=.58+.28*L+.15*sin(v*4*pi)+.12*cos(2*pi*(u-.5))-.26*groove
 else:
  a=4*v+.1*sin(12*u);b=u*7
  n=plait(a,b);l=.65+.35*L-.19*ga((v-.8)/.047)
  n=lerp(n,knit(a*1.5,v),smooth(v,.795,.833))
 return tint(mix('b4b1b8','ffffff',sat(l)),n*111-9)
def coat(base,x,y,z,nx,ny,nz,f):
 X=abs(x);a=arctan2(x,-y)
 # hem opens into two curved corners
 s=abs(a)*206
 r=51
 hem=317+10*cos(a*3)+14*ga((X-211)/58)+7*ga((s-644)/120)
 d=s-16
 h=z-hem
 edge=mn(d,h)
 edge=np.where((h<r)&(d<r),r-hypot(d-r,h-r),edge)
 edge=mx(edge,mn(536-z,z-380))
 # armhole binding
 armD=(hypot((s-323)/96,(z-491)/81)-1)*80
 edge=mn(edge,armD+5)
 L=sat(.57-.24*nx-.16*ny+.24*nz-.22*ga((z-558)/44))
 Y=(z+10*cos(a*2))/86
 u=a*16/(2*pi)
 dv=(u+Y)%1;du=(u-Y)%1
 seam=mn(mn(dv,1-dv),mn(du,1-du))
 loft=(mn(1,sin(pi*dv)*sin(pi*du)))**.52
 c=mix('b04b13','ffd176',L)
 t=31*loft-28*ga(seam/.081)-53*ga(seam/.022)+17*ga((seam-.056)/.026)
 t+=20*sin(du*pi*2)*sin(pi*dv)+13*sin(dv*pi*2)*sin(pi*du)
 t+=23*ga(seam/.032)*dashes((du+dv)*6)+noise(x*.79+y*.27,z*.56)*16
 t-=45*ga(edge/18)
 c=tint(c,t)
 # leather tape
 stitchT=np.where(armD<19,arctan2(z-491,s-323)*6.3,(s-z)/13)
 stitchT=np.where((s<40)&(z>374),z/13,stitchT)
 binding=mix('6b2115','b94f1b',smooth(edge,-12,4))
 binding=tint(binding,25*ga((edge+5)/3)+23*ga((edge-6)/2)-30*ga((edge-4)/2)-24*ga((edge+12)/3))
 binding=mix(binding,'ffcb64',ga((edge-4)/1.4)*dashes(stitchT))
 c=mix(c,binding,smooth(edge,11,8))
 base=mix(base,'56202a',.55*ga((edge+11)/17))
 col=mix(base,c,smooth(edge,-14,-11))
 # inset placket seam
 col=mix(col,'63261d',ga(s/4)*smooth(edge,-14,-7)*smooth(z,370,387))
 # walnut toggles, turned rim, waxed golden cross stitch
 for zc in [400,489]:
  y1=z-zc;rad=hypot(x,y1)
  col=mix(col,'451218',.73*ga(hypot(x-1,y1+6)/25)*smooth(-y,0,55))
  wood=mix('69211a','cd6027',smooth(y1,-20,20))
  wood=tint(wood,12*sin(x*.39+y1*.23)+43*ga((rad-18)/2)-33*ga((rad-14)/2))
  wood=mix(wood,'481315',smooth(hypot(X-6,abs(y1)-6),5,3))
  wood=mix(wood,'ffca54',smooth(abs(X-abs(y1)),3,1.5)*smooth(rad,10,7))
  wood=mix(wood,'ffe49a',ga((rad-18)/2)*ga((y1-14)/5))
  col=mix(col,'481422',smooth(rad,24,22)*smooth(-y,0,74))
  col=mix(col,wood,smooth(rad,21,20)*smooth(-y,0,74))
 return col
def shade(k,p,u,v):
 x,y,z,nx,ny,nz,ao=p.T;X=abs(x)
 L=.82*nz-.31*nx-.29*ny
 if k=='keeper':
  dx=(u-.5)*119;dy=(v-.5)*136
  ang=arctan2(dy,dx);r=hypot(dx,dy)
  band=mix('082f39','288d86',smooth(L,-1,.8))
  band=tint(band,8*sin(dx*3.4)+8*noise(dx/2,dy/3)+9*cos(dy*2)-.11*dx)
  band=mix(band,'ffb83e',ga((abs(dx)-38)/1.6)*dashes(dy/12))
  ang=(ang+pi/6)%(pi/3)-pi/6
  sx=r*cos(ang);sy=abs(r*sin(ang))
  pat=mn(sy,abs(sx-14-sy)+mx(sy-8,0))
  band=mix(band,'ffdc77',smooth(pat,3,1.4)*smooth(r,28,24))
  return mul(band,1-.35*ao)
 if k=="knot":return mix("bebac1","fffeff",smooth(L,-1,.8))
 if k in ('pom','tab','scarf'):return mul(wool(k,u,v,L,x,y,z,nz),1-.29*ao)
 # Two scales of combed down, lit on the crown and edged by reflected honey and lilac
 if k in ('face','back','lips'):
  U=arctan2(x,-y)*278
  U-=np.sign(x)*.52*(868-z)*ga((z-868)/116)*ga((X-142)/157)
  U+=.32*(z-956)*sin(U/53)*ga((z-981)/137)
  V=z-.39*X+.12*y
 elif k.startswith('arm'):
  U=u*374;V=v*290
 elif k.startswith('leg'):
  U=u*669;V=v*430
 elif k in ('lop','sail'):
  U=u*538+21*sin(5*v+2*u);V=v*503
 elif k.startswith(('thumb','digit')):U=u*172;V=v*86
 elif k=='tail':U=u*430;V=v*196
 else:U=x+y*.3;V=z
 f=plush(U,V)
 L=L+noise(U/56,V/52)*.115
 col=mix('a87083','f0b39c',smooth(L,-1,-.14))
 col=mix(col,'fff0d2',smooth(L,-.35,.5))
 col=mix(col,'fffce9',smooth(L,.48,.97)*.91)
 col=mix(col,'deb0cd',.34*smooth(nx,.25,1)*smooth(L,.65,-.38))
 rim=smooth(-nx+.59*nz+.25*ny,.79,1.15)
 col=mix(col,'ffde83',rim*.76)
 col=tint(col,smooth(-nz,.66,1)*8)
 if k=='face' or k=='lips':
  col=facepaint(col,x,y,z,f)
  if k=='lips':
   col=mix(col,'963f3d',.45*smooth(v,.19,.31))
   col=mix(col,mix('5a0e22','270e1a',smooth(z,793,824)),smooth(v,.287,.328))
   return col
 elif k=='teeth':
  col=mix('bf7760','fffbe4',smooth(-y,316,336))
  col=mix(col,'884332',sat(.9*ga(x/2.85)+.39*ga(x/5)))
  col=tint(col,-21*ga((X-33)/6)+5*ga((X-17)/9))
  col=mul(col,1-.17*ga((z-824)/11)-.13*ga((z-774)/5))
  return col
 elif k=='tongue':
  col=mix('6f1025','ff786c',smooth(nz,-.62,.82))
  col=mix('490e21',col,smooth(v,.08,.65))
  col=mix(col,'bb2d3c',.52*ga(x/3.3)*smooth(y,-296,-263))
  return tint(col,ga((x+19)/6)*ga((y+292)/11)*25)
 elif k in ('sail','lop'):
  if k=='sail':
   q=(v-.574)/.354
   d=hypot((u-.5)/(.149+.009*sin(5*pi*v)),q)
   inner=mix('aa4041','ff9e8e',smooth(d,1.08,.51))
   inner=tint(inner,ga((d-.83)/.06)*14+f*.25)
   col=mix(col,'cf684e',.65*ga((d-.982)/.115))
   col=mix(col,inner,smooth(d+.008*sin(u*127),1,.97))
   col=tint(col,f*.84+9*ga((d-1.19)/.1))
   # thimble knit band in peacock wool with ochre Fair Isle diamonds
   b=(v-.052)/.149
   a=33*u
   tile=abs(a%5-2.5)*.5+abs(b-.51)*3.8
   wooly=knit(a,4.25*b)
   band=mix('063438','35887e',sat(.65+.28*L+.24*sin(pi*b)))
   band=mix(band,'ffb036',smooth(tile,1,.85)*smooth(tile,.26,.42)+smooth(abs(a%5-.02)*.5+abs(b-.5)*4,.32,.13))
   band=tint(band,wooly*149-40*ga((b-.04)/.1)-30*ga((b-.96)/.095))
   col=mix(col,band,smooth(b,-.03,.005)*smooth(b,1.03,.995))
  else:
   col=mix(col,'f4877d',smooth(abs(u-.5),.17,.104)*smooth(v,.11,.23)*smooth(v,.79,.55)*.9)
   col=tint(col,f*1.05)
 elif k.startswith('leg'):
  # toes, translucent heel and ball pads
  q=X-132+.105*(y+77)
  q-=.067*(y+170)*np.sign(q)
  sep=abs(q)-42
  top=smooth(-y,99,202)
  col=mix(col,'cf7761',ga((z-44)/31)*ga((y+221)/33)*.29)
  col=mix(col,'913e40',(.36*ga(sep/9)+.28*ga(sep/3))*top)
  col=tint(col,ga((abs(sep)-12)/5)*9*top+f*.86)
  a=smooth(z,23,3)
  for xx,yy,rx,ry in [(-62,-149,24,27),(0,-174,28,31),(62,-151,25,27),(0,-75,55,44)]:
   d=hypot((q-xx)/rx,(y-yy)/ry)
   col=mix(col,'aa525e',a*smooth(d,1.28,.98))
   col=mix(col,mix('dc6564','ffac93',smooth(d,1,0)),a*smooth(d,1,.85))
  col=mul(col,1-.22*ga(z/17))
 elif k=='coat':
  col=coat(tint(col,f),x,y,z,nx,ny,nz,f)
 elif k.startswith('arm'):
  col=tint(col,f)
  col=mix(col,'d77768',smooth(v,.58,1)*.42*ga((u-.25)/.16))
  paw=hypot((u-.25)/.094,(v-.874)/.09)
  col=mix(col,'a14848',smooth(paw,1.21,.92)*.59)
  col=mix(col,mix('ffaf95','f07872',paw),smooth(paw,1,.81))
 elif k=='tail':col=tint(col,f*1.52+8)
 else:col=tint(col,f)
 if k.startswith(('digit','thumb')):
  col=mix(col,'e78878',ga((u-.5)/.18)*ga((v-.54)/.29)*.23)
  col=mul(col,1-.042*ga(v/.24))
  pad=hypot((u-(.75 if k.startswith('thumb') else .25))/.128,(v-.59)/.229)
  col=mix(col,'c05b55',.61*smooth(pad,1.13,.94))
  col=mix(col,'ffaf98',smooth(pad,.97,.49)*.87)
 return mul(col,1-ao*(.36 if k.startswith(("arm","thumb","digit")) else .64))

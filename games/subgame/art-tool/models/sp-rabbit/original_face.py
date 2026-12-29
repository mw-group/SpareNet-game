"""Pre-revision brushwork, retained for a reproducible before render."""
from detail import (np, ga, tint, mix, smooth, sat, noise, mul, abs, mx, mn,
                    arctan2, hypot, sin, cos)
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

def finish(k,col,x,y,z,nz,v,ao,f):
 X=abs(x)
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
 return mul(col,1-ao*.64)

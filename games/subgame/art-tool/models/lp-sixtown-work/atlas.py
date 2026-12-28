"""Paint in UV space. All dimensions in atlas pixels. Lower left is (0,0)."""
import numpy as np
from numpy import sin,cos,arctan2,hypot,pi,abs,exp,sqrt,minimum as mn, maximum as mx
from functools import lru_cache
tiles={
 'lid':(7,7,326,326),'pond':(345,7,330,330),'deck':(687,7,330,330),
 'oakside':(7,349,350,292),'ice':(369,349,290,290),'pad':(671,349,306,306),
 'rose':(7,653,240,240),'mint':(259,653,240,240),
 'lamp':(511,653,96,284),'bar':(619,667,112,240),
 'lock':(743,667,104,98),'key':(859,667,100,100),
 'socket':(743,779,84,84),'leaf':(839,779,80,80),'rosebud':(931,779,84,84),
 'frost':(7,905,240,42),'stone':(259,905,240,50),
 'sill':(7,959,240,58),'wood':(259,967,240,50),
 'brass':(511,949,96,68),'rail':(619,919,112,98),
 'pink':(743,875,132,92),'green':(887,875,130,92),
 'navy':(743,979,132,38),'rope':(887,979,130,38),
}
def sat(t):return np.clip(t,0,1)
def smooth(t):
 t=sat(t)
 return t*t*(3-2*t)
def step(t,w=.007):return smooth(.5+.5*t/w)
def glow(x,w):return exp(-((x/w)**2))
def spot(x,y,a,b):return exp(-((x/a)**2+(y/b)**2))
def rndbox(x,y,w,h,r):
 a=abs(x)-w+r;b=abs(y)-h+r
 return hypot(mx(0,a),mx(0,b))+mn(0,mx(a,b))-r
def line(x,y,a,b,c,d):
 u,v=c-a,d-b
 k=sat(((x-a)*u+(y-b)*v)/(u*u+v*v))
 return hypot(x-a-k*u,y-b-k*v)
def rotate(x,y,a):return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
@lru_cache(None)
def color(c):return np.array([int(c[k:k+2],16) for k in [0,2,4]],np.float32)
def C(c):return color(c) if isinstance(c,str) else c
def mix(a,b,t):
 if isinstance(t,np.ndarray):t=t[...,None]
 return C(a)+(C(b)-C(a))*t
def wash(a,c,t):return mix(a,c,sat(t))
def shade(a,t):return C(a)*np.asarray(t)[...,None]
def stops(t,*pairs):
 a=C(pairs[0][1])
 for (s,b),(e,c) in zip(pairs,pairs[1:]):a=mix(a,c,sat((t-s)/(e-s)))
 return a
def hash2(x,y):
 h=(x*2291+y*2969+621)%4093
 return (((h*h*71+h*131)%4093)/2046.5-1)
def noise(x,y):
 i=np.floor(x).astype(np.int32);j=np.floor(y).astype(np.int32);s=smooth(x-i);t=smooth(y-j)
 return ((hash2(i,j)*(1-s)+hash2(i+1,j)*s)*(1-t)+(hash2(i,j+1)*(1-s)+hash2(i+1,j+1)*s)*t).astype(np.float32)
def swirl(x,y):
 return .5*noise(3*x,3*y)+.3*noise(9*x,9*y)+.2*noise(28*x,28*y)
def gold(x,y,light=0):
 return stops(sat(.55+.24*y-.13*x+.18*sin(x*5+y*4+.5)+.36*glow(x+y*.74+.48,.19)+light),
 (0,'863918'),(.24,'b45a19'),(.55,'ec9b2b'),(.81,'ffcd54'),(1,'fff09a'))
def studs(p,x,y,r,metal=True):
 x=x/r;y=y/r;d=hypot(x,y)
 p=wash(p,'4f2018',.86*step(1.08-hypot(x-.04,y+.16),.25)+.35*glow(d,1.8))
 p=wash(p,'ffe390',step(1.06-d,.09)*.85)
 p=wash(p,'933d17',step(.94-d,.08))
 a=.55+.35*y-.22*x-.4*d**4+.15*glow(d-.7,.13)
 c=stops(a,(0,'9e4616'),(.45,'e89123'),(.7,'ffca48'),(1,'fff598')) if metal else stops(a,(0,'4c3031'),(.6,'ac7762'),(1,'ffcd8d'))
 c=wash(c,'fffee6',1.5*spot(x+.26,y-.37,.36,.25)+.5*spot(x-.05,y-.39,.49,.18))
 return wash(p,c,step(.82-d,.11))
def gleam(p,x,y,s):
 x,y=abs(x/s),abs(y/s)
 return wash(p,'fffff3',.38*spot(x,y,.9,.9)+step(1-sqrt(x*1.25)-sqrt(y*.88),.19))
def grainfield(x,y,seed=0,knot=True):
 # Curled latewood bands, pores, little reflecting cuts. Grain runs along X.
 xx=x+seed*4.137;yy=y+seed*1.943
 u=xx*.8;v=yy
 k=x-.56*sin(seed*3.8+.2)-.09;q=y-.06*cos(seed*7)
 if knot:
  v=v+.096*q/(.11+hypot(k*.64,q*2.2))*glow(k,.52)
 v=v+.012*sin(6*u+8*v)+.032*noise(u*2,yy*5)+.007*noise(6*u,yy*13)
 f=sin(v*77+3*noise(u*1.5,v*18)+1.5*sin(xx*2))
 shade1=.061*f+.041*noise(xx*2,v*21)+.05*noise(xx*4,v*54)+.03*noise(xx*9,v*110)+.06*noise(xx*1.3,v*11)
 shade1+=.06*noise(xx*2,yy*2)+.05*sin(3*v+1.7*u)-.115*sat((-f-.85)*7)*sat(noise(xx*3,v*9)+.4)
 if knot:
  r=hypot(k*.47,q+.008*sin(k*22))
  shade1-=(.33*glow(r,.022)+.15*glow(r-.042,.009)+.15*glow(r-.067,.006))*sat(.34+.71*sin(seed*3.01))
  shade1+=.16*glow(r-.053,.006)*sat(.34+.71*sin(seed*3.01))
 return shade1
def oak(x,y,seed=1,knot=True):
 return stops(.53+grainfield(x,y,seed,knot)+.07*y-.05*x,(0,'8a4221'),(.34,'b96732'),(.57,'dc8a44'),(.8,'f7af5a'),(1,'ffda85'))
def bevel(p,d,lit,grain=0,w=.037,shadecolor='59231b',hi='ffd887'):
 t=d/w
 p=wash(p,shadecolor,.36*glow(t,2.45)+.94*glow(t-.06,.56))
 p=wash(p,'9e4925',.36*glow(t-.56,.29))
 p=wash(p,hi,glow(t-.95,.37)*(.44+.38*lit+grain))
 return wash(p,'fff6b2',glow(t-1,.15)*(.15+grain+lit*.33))
def planks(x,y,count,seed=1,vertical=False,mid=1):
 a=(y+1)*count/2
 a=a+.012*noise(3*x,5*y)+.008*sin(6*x+seed)
 i=np.floor(a);q=(a-i-.5)*2/count
 p=oak(x,q,i+seed,True)
 p=shade(p,.98+.07*sin(i*8.95+seed)+.06*q*count)
 d=1/count-abs(q)
 g=.35*noise(x*6,y*17)+.16*sin(x*37)
 p=bevel(p,d,step(-q if vertical else q),g,.032)
 return wash(p,'50251a',.78*glow(d,.009))
def letter(p,x,y):
 x,y=rotate(x-.005,y+.026,.132)
 d=rndbox(x,y,.464,.309,.04)
 p=wash(p,'58251a',.36*step(-d,.09)+.89*step(-rndbox(x-.009,y+.026,.464,.309,.03),.024))
 p=wash(p,'b9693c',step(-d,.007))
 y-=.012
 d=rndbox(x,y,.46,.303,.031)
 a=mix('ffe0a5','fff9de',.67+y*.84+.14*swirl(x*4,y*5))
 # Fold valleys and traditional airmail border.
 f=(abs(x)*.63+y)
 a=wash(a,'d69967',.6*glow(y+.298-.62*(.457-abs(x)),.013))
 a=wash(a,'fffcdf',glow(y+.316-.62*(.457-abs(x)),.008))
 a=wash(a,'a75236',.5*glow(f+.035,.047)+.47*glow(f+.022,.012))
 a=wash(a,'fff9dc',step(f+.009)*(.97-.4*y))
 a=wash(a,'fffef6',glow(f-.006,.011))
 phase=np.where(abs(y)>.245,x-y*.72,y+x*.63)*21
 a=wash(a,mix('2955a1','dc3642',step(sin(phase),.03)),step(abs(sin(phase))-.53,.12)*step(d+.048))
 a=wash(a,'fffbe4',.68*glow(d+.009,.008))
 p=wash(p,a,step(-d))
 y-=.005
 r=hypot(x,y);t=arctan2(y,x)
 q=r+.005*sin(5*t)+.003*cos(8*t)
 p=wash(p,'771f19',.9*step(.144-hypot(x-.008,y+.018),.023))
 a=stops(q,(0,'ed4b39'),(.089,'d6322a'),(.098,'932023'),(.117,'f34939'),(.14,'ac2220'),(.15,'7c1920'))
 a=shade(a,1+1.48*(y-.42*x))
 a=wash(a,'ffae71',glow(q-.12,.009)*sat((y-x*.55)*7))
 # A tiny envelope blind-stamped in the wax.
 h=mn(abs(rndbox(x,y,.064,.044,.012)),line(abs(x),y,0,-.01,.057,.032))
 a=wash(a,'841b1e',glow(h,.007))
 return wash(p,a,step(.144-q))
def lid(x,y):
 p=planks(x,y,4,9)
 d=1-mx(abs(x),abs(y))
 p=bevel(p,d,sat(y-x),.42*noise(x*27,y*23),.04)
 a=abs(x);b=abs(y)
 # Brass corner saddles
 q=rndbox(a-.943,b-.94,.198,.184,.049)
 p=wash(p,'642916',.75*step(.013-q,.027)+.3*glow(q,.089))
 c=gold((a-.87)*6,(b-.87)*6,.08+noise(x*8,y*8)*.04)
 c=wash(c,'fff4a1',glow(q+.017,.013)*(.86+.19*y))
 c=wash(c,'a95614',glow(q+.046,.009)*.48)
 c=studs(c,a-.858,b-.865,.066)
 p=wash(p,c,step(-q))
 return letter(p,x,y)
def oakside(x,y):
 a=abs(x)
 p=shade(planks(y,x,4,5,True),.79+.1*y+.095*cos(x*4))
 p=wash(p,'5b251b',.52*glow(abs(y)-.595,.14)+.3*glow(a-.76,.12))
 # One raised diagonal brace, peened at both ends.
 l,k=rotate(x,y,-.682)
 d=.144-abs(k)
 p=wash(p,'49201c',.66*step(d+.019,.061)+.23*glow(d,.13))
 br=bevel(oak(l,k,6,False),d,step(k),.4*noise(l*6,k*8),.029)
 br=studs(br,abs(l)-.715,k,.043,False)
 p=wash(p,br,step(d))
 q=a-.704
 p=wash(p,'612617',.69*step(q,.062))
 side=bevel(oak(y,q-.106,4,False),q,step(x),.4*noise(x*13,y*8),.032)
 side=wash(side,'ffcf7a',.56*glow(q-.21,.038))
 p=wash(p,side,step(q))
 p=wash(p,'511d14',.65*glow(y-.576,.118)+.5*glow(y+.603,.065))
 e=mx(y-.576,-y-.635)
 c=oak(x,e-.18,np.where(y>0,1,2),False)
 c=bevel(c,e,step(-y),.35*noise(8*x,y*33),.04)
 c=wash(c,'ffe18e',.63*glow(y-.91,.04)+.54*glow(y+.687,.022))
 c=wash(c,'7d351d',.45*glow(y+.99,.056)+.26*glow(y-.624,.048))
 c=studs(c,a-.813,y+.801,.052,False)
 d=rndbox(a-.932,y-.885,.185,.256,.06)
 c=wash(c,'63311b',.78*step(.02-d,.031))
 g=gold((a-.85)*5,(y-.89)*3,.07+.14*glow(a-.932,.04))
 g=wash(g,'ffeb85',.8*glow(d+.018,.012)+.68*glow(y-.931,.025))
 g=wash(g,'974118',.46*glow(d+.052,.01))
 c=wash(c,g,step(-d))
 p=wash(p,c,step(e))
 return shade(p,.98+.075*glow(a-.926,.021)-.12*step(a-.949,.04)-.16*glow(y+1,.037))
def ropefield(x,y):
 # Strands sweep up and over each other, with a shadow and bounce at each turn.
 f=y+.38*x+.23*x*x
 b=(f-np.floor(f))
 value=.45+.32*cos((x+.19)*2.62)+.16*sin(b*4.7)-.52*glow(b-.92,.088)-.18*glow(b,.09)+.04*sin(b*32+x*1.2)
 return stops(value,(0,'78351c'),(.23,'b66724'),(.6,'f4bb5e'),(.86,'ffe596'),(1,'fff5c5'))
def rope(x,y):
 p=shade(oak(x,y*.15,1,False),.681+.18*y+.15*glow(y-.16,.08))
 u=(abs(x)-.724)/.09
 v=(y-.47)/.69
 r=hypot(u,v)
 p=wash(p,'6d331b',glow(r,1.13))
 p=wash(p,'ffdc83',.95*glow(r-.823,.16))
 return wash(p,ropefield(u*1.2,v*2+.77),step(.73-r,.075))
def deck(x,y):
 p=planks(x,y,5,1)
 k=mx(abs(x)-.95,abs(y)-.973)
 p=wash(p,'7c321b',.35*step(k,.025))
 p=wash(p,'ffdd87',glow(k+.009,.013)*(.46+.45*noise(x*18,y*11)))
 # lashings
 u=(abs(x)-.721)/.066
 p=wash(p,'552319',.44*glow(u-.1,1.92)+.76*step(1.15-abs(u),.26))
 c=ropefield(u,y*11+np.sign(x)*.31)
 c=shade(c,1-.24*glow(abs(y)-.91,.02))
 end=abs(y)
 for n in [.787,.859,.93]:
  q=(end-n)/.041
  r=rndbox(u,q*.66,1.39,.689,.45)
  p=wash(p,'511c12',.54*step(.2-r,.32))
  c=wash(c,'88441b',.98*step(.18-r,.18))
  c=wash(c,ropefield(-q,u*.25+.54),step(-r,.1))
 return wash(p,c,step(1-abs(u)*1.+.4*step(abs(y)-.728,.022),.108)*step(.984-abs(y)))
def wood(x,y):return shade(oak(x,y*.14,2,False),.72+.19*y+.14*glow(y-.71,.19))
def frost(x,y):
 k=y+.14*noise(9*x,1.8*y)+.06*noise(35*x,3*y)
 a=stops(k,(-1,'33769e'),(-.76,'50b8d7'),(-.05,'61d8f0'),(.43,'91efff'),(.81,'c0fbff'),(1,'edffff'))
 return wash(a,'ddffff',.34*glow(k-.22,.13)+.22*glow(k+.53,.22))
def ice(x,y):
 d=mx(abs(x),abs(y))
 sx,sy=rotate(x,y,.691)
 mist=swirl(x*1.5,y*1.5)
 a=stops(.53+.16*mist-.23*sy+.07*sin(7*sx)+.07*sin(12*sy)+.08*sin(11*sx-5*sy),
 (0,'48a6e5'),(.4,'72d8fa'),(.77,'a0edff'),(1,'d4feff'))
 a=wash(a,'3885de',.51*glow(d-.863,.103))
 a=wash(a,'e9feff',sat((d-.83)*8)*(.55+.27*mist)+.32*glow(d-.929,.018))
 # hairline faults below the surface
 for s,poly in enumerate([[(-.87,-.428),(-.63,-.474),(-.524,-.629),(-.453,-.641),(-.357,-.846)],
   [(-.524,-.629),(-.555,-.77)],[(-.855,.75),(-.664,.632),(-.498,.67),(-.337,.581)],
   [(.224,.862),(.388,.652),(.495,.621),(.565,.379),(.697,.286)],[(.388,.652),(.61,.704),(.759,.655)],
   [(.857,-.446),(.693,-.437),(.565,-.587),(.54,-.77)],[(.693,-.437),(.646,-.328)]]):
  h=3
  for j,(u,v) in enumerate(zip(poly,poly[1:])):
   h=mn(h,line(x,y,*u,*v)/(1.26-j*.19))
  a=wash(a,'3885d0',.56*glow(h,.022))
  a=wash(a,'fbffff',.94*glow(h,.009))
 for cx,cy,r in [(-.67,.28,.035),(-.625,.346,.018),(-.572,-.29,.023),(.35,.17,.026),(.39,.237,.014),(.13,-.658,.037),(.186,-.555,.018),(.7,.044,.025),(-.38,-.371,.012)]:
  dx=x-cx;dy=y-cy;h=hypot(dx,dy)
  a=wash(a,'5cb9ec',.71*glow(h,r))
  a=wash(a,'edffff',.9*glow(h-r,.006)+spot(dx+.009,dy-.012,.015,.009))
 edge=step(.787-d,.071)
 for cx,cy,w,h in [(-.38,-.19,.057,.53),(-.264,-.24,.021,.27),(.41,.055,.049,.5),(.311,.011,.015,.319),(.005,.3,.15,.81),(.65,.1,.1,.47),(-.69,.04,.087,.69)]:
  q=rndbox(sx-cx,sy-cy,w,h,mn(.014,w*.8))
  a=wash(a,'fcffff',edge*step(-q,.006)*(.94 if w<.06 else .26))
 for i,j,r in [(-.63,.51,.108),(.593,-.252,.115),(.248,.581,.077),(-.215,-.593,.064),(-.72,.406,.042)]:
  a=gleam(a,x-i,y-j,r)
 return a
def stone(x,y):
 n=swirl(5*x,1.3*y)+.2*noise(67*x,14*y)
 c=stops(y+.15*n,(-1,'7b5549'),(-.75,'aa7854'),(-.38,'8b6150'),(-.31,'60434b'),(-.19,'aa7754'),(.34,'d1a273'),(.76,'eeca93'),(1,'fff0c2'))
 return wash(c,'754340',.68*glow(abs(x)-.313,.027)*step(y+.32,.04))
def sill(x,y):
 p=shade(stone(x,y),.91+.12*y)
 return wash(p,'376191',step(-y-.41,.21)*.71)
def pond(x,y):
 d=mx(abs(x),abs(y));r=hypot(x,y)
 n=swirl(x*1.7,y*1.7)
 # A pool of graduated teal and cerulean, ribbons of light on its bed
 c=stops(.72-.59*r+.35*n+.13*x-.077*y,(0,'1453a8'),(.25,'187dcf'),(.56,'21b2e6'),(.9,'40dce9'))
 u=x+.057*sin(y*12+x*2)+.02*sin(y*22+x*14)+.07*noise(5*x,4*y)
 v=y+.037*sin(x*13+y*5)+.043*noise(x*5,y*6)
 near=4;sec=4
 for i in range(-4,5):
  for j in range(-4,5):
   h=hypot(u-.246*i-.086*cos(i*31+j*73),(v-.192*j-.089*sin(i*46+j*6))*1.19)
   sec=mn(sec,mx(h,near));near=mn(near,h)
 c=wash(c,'73ffff',(.32*glow(sec-near,.021)+.23*glow(sec-near,.073))*sat(.55+1.11*n+.29*sin(6*y)+.12*sin(23*x)))
 c=wash(c,'103c87',.55*glow(d-.798,.085)+.3*glow(d-.774,.018))
 c=wash(c,'90ffff',.66*glow(d-.764-n*.009,.008))
 for cx,cy in [(.445,-.395),(.131,-.557)]:
  h=hypot((x-cx)*.94,y-cy)
  c=wash(c,'144577',.83*step(.181-h,.06))
  c=wash(c,'a4fffc',glow(h-.202,.009)*sat(.37+sin(y*17+x*9)))
 for cx,cy,w in [(-.394,-.333,.239),(.347,.23,.29),(-.026,-.045,.14),(-.406,.44,.164),(-.409,-.418,.086),(.464,.15,.073)]:
  dx=(x-cx)/w;dy=y-cy+.028*cos(dx*3)+.009*sin(dx*5)
  g=sat(1-dx**2)
  c=wash(c,'76fffb',.26*glow(dy,.062)*g)
  c=wash(c,'efffff',step(w*.116*g-dy)*step(w*.096*g+dy)*step(1-abs(dx),.079)*.97)
 for i,j,r in [(-.54,.031,.082),(.214,.465,.094),(-.211,-.514,.06),(.667,-.071,.059),(-.069,.31,.043),(-.442,.107,.037)]:
  c=gleam(c,x-i,y-j,r)
 # pillowed sandstone coping, three blocks per side
 stoneu=np.where(abs(y)>abs(x),x,y)
 a=d-.89; b=mn(abs(abs(stoneu)-.317),abs(abs(x)-abs(y))*.737)
 b=b+.004*noise(28*x,25*y)
 edge=mn(.106-abs(a),b)
 k=.64-.22*sin(np.floor((stoneu+1)*1.5)*2+y*2)+.22*n+.091*noise(25*x,25*y)+.07*noise(68*x,79*y)
 t=stops(k,(0,'bd8c6a'),(.55,'ebc99b'),(.89,'ffe6b4'),(1.2,'fff3ce'))
 t=wash(t,'955439',glow(edge,.037)*.76+.22*glow(edge,.076))
 t=wash(t,'fff5d1',glow(edge-.035,.014)*(.84+n*.46))
 t=wash(t,'6a4340',glow(edge,.011))
 t=wash(t,'ac8059',.27*step(-.44-noise(54*x,49*y),.21))
 t=wash(t,'fff7da',.42*glow(a-.064,.011))
 t=shade(t,1-.074*step(a-.067,.022)+.048*y-.036*x)
 return wash(c,t,step(d-.788,.005))
def leaf(x,y):
 r=hypot(x,y);t=arctan2(y,x)
 c=stops(.42+.22*y-.1*x+.2*r+.16*sin(t*8+.73*r)+.07*swirl(3*x,3*y),(0,'156052'),(.41,'239256'),(.7,'72cb54'),(1,'d2ed74'))
 c=wash(c,'e0f883',.43*glow(sin(4*t+.37*r)*r,.034)+.68*glow(r-.917,.029))
 c=wash(c,'126863',.76*glow(r-1,.044))
 return c
def rosebud(x,y):
 t=arctan2(y,x);r=hypot(x,y)
 h=r+.14*cos(6*t+.2)
 c=stops(h,(0,'971646'),(.34,'df3163'),(.63,'ff6896'),(.89,'ffb8c7'),(1.1,'fff3de'))
 c=wash(c,'ffede4',glow(sin(t*3)*r,.049)*.56)
 c=wash(c,'ffacc7',.7*glow(r-.89,.105))
 return wash(c,gold(x*4,y*4,.28),step(.22-r+.027*cos(t*6),.034))
def pad(x,y):
 r=hypot(x,y)
 t=arctan2(y,x)
 k=sin(t-1.14)
 g=.045*swirl(4*x,4*y)
 c=stops(r,(0,'706a98'),(.39,'655f8b'),(.62,'534e79'),(.729,'3c365e'),(.745,'211f45'),(.76,'a799b8'),(.788,'554c7a'),(.81,'443c68'),(.838,'776e9f'),(.867,'a49bca'),(.89,'817bab'),(.941,'746c9a'),(.965,'a196bf'),(.99,'51486e'),(1,'362747'))
 c=shade(c,1+g+.095*y-.092*x+.08*sin(t*5)*step(r-.81))
 c=wash(c,'efd891',glow(r-.798,.011)*.8)
 c=wash(c,'282044',.96*glow(r-.683,.009))
 c=wash(c,'c2aad0',glow(r-.668,.007)*.55+glow(r-.637,.008)*step(sin(t*44)-.04,.16)*.54)
 # impressed winged postal badge in the suede
 u=abs(x)
 d=mn(abs(rndbox(x,y,.239,.154,.048)),line(u,y,0,-.02,.212,.124))
 d=mn(d,line(u,y,.099,.036,.213,-.126))
 for i in range(3):
  q=u-.228
  wing=(y-(.068-.071*i)-q*q*.89)
  d=mn(d,mx(abs(wing),mx(-q,q-.277+.052*i))+.004)
 c=wash(c,'b5a4cb',.59*glow(d-.012,.014))
 c=wash(c,'372e59',.81*step(.023-d,.01))
 c=wash(c,'c1b1d1',.33*glow(d,.011))
 for j in range(8):
  q=j*pi/4
  c=studs(c,x-.904*cos(q),y-.904*sin(q),.061)
 return c
def navy(x,y):return stops(y,(-1,'26203e'),(-.57,'423752'),(-.37,'70608a'),(.26,'5a5079'),(.77,'8174ac'),(1,'a99bc4'))
def paw():
 # 14 point heel and four 8 point toes. Coordinates relative to a .274 m radius.
 pts=[(.0,-.449),(.149,-.397),(.245,-.27),(.323,-.081),(.352,.104),(.303,.25),(.16,.3211679),(0,.281)]
 out=[pts+[(-x,y) for x,y in pts[-2:0:-1]]]
 for s in [-1,1]:
  for a,b,r,t in [(.115,-.593,.091,.11065),(.306,-.48,.09108,.102)]:
   out.append([(s*a+r*cos(j*pi/4),b+t*sin(j*pi/4)) for j in range(8)])
 return out
def enamel(t,green):
 return stops(t,(0,'0b5355'),(.22,'148464'),(.5,'2ec880'),(.76,'60ed98'),(.97,'b5ffbe'),(1.2,'f5ffe2')) if green else stops(t,(0,'751538'),(.21,'a5224d'),(.46,'e33a6a'),(.71,'ff638e'),(.95,'ff98ac'),(1.16,'fff1d8'))
def button(x,y,green=False):
 r=hypot(x,y);t=arctan2(y,x)
 k=.62+.12*y-.09*x+.049*swirl(x*4,y*4)+.083*glow(r-.945,.069)+.035*glow(r-.809,.011)
 p=enamel(k,green)
 p=wash(p,'fffbea',(.29+.34*noise(t*6,r*32)+.20*sin(t*4))*glow(r-.918,.015))
 p=wash(p,'fffbec',.87*glow(r-.842,.009)*(.46+.3*cos(t*2)))
 p=shade(p,1-.12*glow(r-.819,.013))
 d=np.full_like(r,5)
 for pts in paw():
  inside=0*x
  for a,b in zip(pts,pts[1:]+pts[:1]):
   d=mn(d,line(x,y,*a,*b))
   inside+=np.where(((a[1]>y)!=(b[1]>y))&(x<((b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0])),1,0)
  d=np.where((inside%2==1),-abs(d),d)
 p=wash(p,'115655' if green else '93153d',.64*glow(d,.038)+.21*glow(d,.06))
 c=stops(d,(-.142,'fffef4'),(-.047,'fff9de'),(-.022,'fffffa'),(0,'efaf65'))
 return wash(p,c,step(-d,.009))
def mint(x,y):return button(x,y,True)
def rose(x,y):return button(x,y)
def rim(x,y,on):
 t=x*pi
 f=.18+.35*y+.15*cos(3*t+.3)+.08*cos(t*5-.5)+.10*cos(t)+.14*glow(y-.42,.42)+.19*glow(y-.88,.22)
 p=enamel(f,on)
 p=wash(p,'fffcd8',.41*glow(y-.805,.041)*sat(.55+.22*noise(x*21,y*4)+.39*cos(t*4)))
 c=gold(cos(t),y*3+2,.22*glow(y+.85,.049)-.32*glow(y+.926,.091))
 c=wash(c,'88361a',.72*glow(y+.51,.08))
 c=wash(c,'fff4b1',.96*glow(y+.626,.034))
 p=wash(p,'492331',.68*glow(y+.44,.12))
 return wash(p,c,step(-.468-y,.02))
def pink(x,y):return rim(x,y,False)
def green(x,y):return rim(x,y,True)
def brass(x,y):
 p=stops(.58+.28*y-.14*x+.12*sin(4*x+.96*y)+.21*glow(x+.57+.19*y,.16)-.11*glow(y+.81,.09),
 (0,'873717'),(.34,'ce671e'),(.6,'f1a733'),(.86,'ffdb69'),(1.1,'fff4b1'))
 return wash(p,'fffabe',.8*glow(y-.776,.054))
def socket(x,y):
 r=hypot(x,y)
 p=enamel(.82+.17*y-.12*x+.19*glow(r-.52,.064)-.52*glow(r-.676,.088)-.54*glow(r-1,.107),True)
 p=wash(p,gold(x,y),glow(r-.771,.044))
 p=wash(p,'fbffed',.78*glow(r-.527,.025))
 p=wash(p,'128663',.43*glow(r-.446,.047))
 p=wash(p,'bbffac',.72*spot(x+.108,y-.103,.25,.25))
 return wash(p,'f6ffdc',1.2*spot(x+.186,y-.181,.134,.073))
def lamp(x,y):
 # v is profile distance including the finial
 u=pi*x
 t=.42+.24*cos(u+.23)+.14*cos(3*u)+.105*sin(5*u)+.094*glow(sin(4*u+.7),.21)
 light=.26*y-.36*glow(y+.747,.078)-.31*glow(y-.434,.072)+.21*glow(y+.823,.05)
 p=stops(t+light,(0,'251e3e'),(.4,'50476e'),(.74,'766ca4'),(.99,'9d93c2'),(1.3,'dbbed0'))
 p=wash(p,'a69acd',.63*glow(y+.832,.028)+.34*glow(y+.896,.013))
 p=wash(p,'241a3a',glow(sin(4*u),.32)*.52*step(.404-abs(y+.161),.05))
 p=wash(p,'b7a8cd',glow(sin(4*u+.47),.24)*.41*step(.446-abs(y+.165),.039))
 for v in [-.682,.338]:
  p=wash(p,'2d1b37',.65*glow(y-v,.036))
  p=wash(p,gold(cos(u),.13),step(.018-abs(y-v)))
 p=wash(p,gold(cos(u),sin(12*y),.13),step(.037-abs(y-.46)))
 t=.47+.23*cos(u)+.83*(y-.64)+.28*sin((y-.55)*7)+.06*sin(u*5)+.22*glow(y-.561,.021)
 c=stops(t,(0,'8f481d'),(.36,'c36a1e'),(.61,'ffb730'),(.9,'ffe56b'),(1.2,'fffaac'))
 c=wash(c,'fffce2',1.5*spot(x+.147,y-.787,.107,.047)+.87*spot(x-.017,y-.807,.036,.026))
 return wash(p,c,step(y-.516))
def bar(x,y):
 t=pi*x
 s=.489+.12*cos(t)+.111*sin(3*t-.31)+.06*cos(5*t)+.21*glow(x+.21,.072)+.042*y
 k=s+.1*y-.33*glow(y-.69,.2)-.29*glow(y+.39,.096)-.155*glow(y+.612,.081)-.09*glow(y+1,.057)
 c=enamel(k,False)
 for v in [-.369,.702]:
  c=wash(c,'7d1737',.68*glow(y-v,.044))
  g=gold(cos(t),0,.08)
  c=wash(c,g,step(.036-abs(y-v)))
  c=wash(c,'fff6b5',.66*glow(y-v-.018,.008))
 return c
def rail(x,y):
 k=.516+.085*sin(y*5)+.165*y+.052*cos(x*3)-.099*abs(x)**5+.032*noise(3*x,9*y)
 c=enamel(k,False)
 c=wash(c,'ffbebb',.55*glow(y-.843,.079)+.25*glow(y+.894,.054))
 return c
def keyplate(x,y):
 d=rndbox(x,y,.965,.95,.261)
 p=gold(x,y,.11)
 p=wash(p,'983a14',.76*glow(d,.111)+.33*glow(d+.224,.028))
 p=wash(p,'fffbab',.97*glow(d+.128,.056)+.57*glow(d+.265,.033))
 p=wash(p,'ffe585',.37*glow(d+.417,.21))
 def hole(x,y):
  return mn(hypot(x,y-.202)-.286,rndbox(x,y+.228,.14-y*.184,.317,.042))
 h=hole(x,y)
 p=wash(p,'ffef99',glow(h,.076))
 p=wash(p,'843513',.94*glow(hole(x,y+.038),.058))
 return wash(p,mix('341a22','8d4316',sat(-y+.012)),step(-h,.019))
def lock(x,y):return keyplate(x,y)
def key(x,y):return keyplate(x,-y)
def paint(factor=2):
 im=np.zeros((1024,1024,3),np.uint8)
 for name,(x,y,w,h) in tiles.items():
  fn=globals().get(name)
  if not callable(fn):continue
  u,v=np.meshgrid(*[(np.arange(s*factor,dtype=np.float32)+.5)*2/(s*factor)-1 for s in (w,h)])
  p=fn(u,v)
  p=shade(p,1+.012*noise(u*w*.56,v*h*.53)+.012*noise(u*w*.24,v*h*.25))
  p=np.clip(p,0,255).reshape(h,factor,w,factor,3).mean((1,3))
  im[y-5:y+h+5,x-5:x+w+5]=np.pad(p,((5,5),(5,5),(0,0)),mode='edge')
 return im
if __name__=='__main__':
 from PIL import Image
 Image.fromarray(paint()[::-1]).save('tmp/proof.png')

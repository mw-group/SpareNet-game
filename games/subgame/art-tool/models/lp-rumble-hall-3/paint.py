"""Paint the sRGB diffuse atlas. No external art files are used."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, random, math
from layout import rect
from math import pi
from numpy import sin,cos,exp,sqrt,abs,maximum as mx,minimum as mn,clip
rng=np.random.default_rng(8361)
random.seed(97)
atlas=Image.new('RGB',(2048,2048))
def C(v):
 if isinstance(v,str):return np.array(list(bytes.fromhex(v)),dtype='f')
 return np.asarray(v,dtype='f')
def field(f):return np.asarray(f,dtype='f')[...,None]
def mix(a,b,f):return C(a)+(C(b)-C(a))*field(clip(f,0,1))
def g(x,r):return exp(-(x/r)**2)
def step(x,r=.002):return clip(.5+x/r,0,1)
def line(x,r=.006,w=.002):return step(r-abs(x),w)
def ramp(x,stops):
 a=C(stops[0][1])
 for (u,_),(v,col) in zip(stops,stops[1:]):a=mix(a,col,(x-u)/(v-u))
 return a
def noise(u,sx,sy=None):
 h,w=u.shape
 n=rng.standard_normal((max(2,round(h/(sy or sx))),max(2,round(w/sx))),dtype='f')
 return np.asarray(Image.fromarray(n).resize((w,h),Image.Resampling.BICUBIC))
def pat(u,k=1):return (noise(u,32*k)*2.4+noise(u,13*k,7*k)*1.5+noise(u,3*k,9*k)*1.6+noise(u,1)*1.2)
def im(a):return Image.fromarray(clip(a+.5,0,255).astype('uint8'))
def make(name,func,*args,scale=1):
 x,y,w,h=rect[name];w-=16;h-=16
 v,u=np.mgrid[0:h*scale,0:w*scale].astype('f')
 a=func((u+.5)/(w*scale),(v+.5)/(h*scale),*args)
 b=im(a).resize((w,h),Image.Resampling.LANCZOS)
 atlas.paste(Image.fromarray(np.pad(np.asarray(b),((8,8),(8,8),(0,0)),mode='edge')),(x,y))
def box(x,y,w,h,r):
 a=abs(x)-w+r;b=abs(y)-h+r
 return sqrt(mx(a,0)**2+mx(b,0)**2)+mn(mx(a,b),0)-r
def metric(x,y):
 return sqrt(x*x+y*y)
def bronze(f):return ramp(f,[(0,'542528'),(.08,'935026'),(.16,'c77829'),(.28,'f0a53c'),(.39,'ffdf80'),(.47,'fffaca'),(.55,'ffdd74'),(.7,'de8931'),(.76,'9e4b17'),(.85,'c97422'),(.97,'ffce63'),(1,'ffe08c')])
def rim(a,d,w,t,lit=1):
 # fine embossed gilded moulding with colored reflected bands
 base=bronze(.5+d/(2*w))*field(lit)
 a=a*field(1-.43*g(d-w*.66,w*1.65))
 a=mix(a,'6e3521',step(w*1.27-abs(d),.003))
 return mix(a,base,step(w-abs(d),.003))
def star(a,x,y,r,s=1):
 th=np.arctan2(y,x)
 l=metric(x,y)/r
 f=abs((th+pi/8)%(pi/4)-pi/8)
 m= .78+.22*cos(4*(th-f*np.sign(sin(th*8))))
 edge=l*(cos(f)/m+sin(f)*3.65)
 a=a*field(1-.38*step(1.25-edge,.19))
 col=mix('c66922','fff29e',.51+.43*np.sign(sin(8*th))+.17*cos(th+2.2))
 col=mix(col,'ffee9b',g(l,.16))
 return mix(a,col,step(1-edge,.055/s))
def leafshadow(x,y,k=0):
 f=0
 for j in range(6):
  theta=j*pi/3+k
  l=cos(theta)*x+sin(theta)*y
  b=cos(theta)*y-sin(theta)*x
  f+=g(l-.12,.16)*g(b,.061)
 return f
def maple(u,v,walk=False):
 # staggered maple boards, growth rings detouring around inset knots
 if walk:X=.864+u*3.732;Y=v*3;W=.374;H=1.5
 else:X=(u-.5)*9.2;Y=v*8.94;W=.368;H=2.48
 ix=np.floor(X/W+.5);ly=Y/H+(.369*ix)%1
 iy=np.floor(ly)
 x=((X/W+.5)%1-.5);y=ly%1
 rand=lambda seed:sin((ix*74+iy*59+seed)*2.71+ix*iy*4.3)
 kx=(x-.26*rand(15))*1.25;ky=(y-.5-.31*rand(-6))*H*1.26
 knot=metric(kx,ky)
 bend=kx*g(knot,.16)*.82
 w=(x*36+rand(0)*19-bend*16+sin(Y*4+ix)*1.18+noise(x,23,93)*.83+noise(x,3,22)*.13)
 wave=sin(w*3.6+2*sin(w)+rand(3))
 brush=2*noise(x,4,40)+2*noise(x,1.45,17)+noise(x,6,134)*2.2
 grain=sin(w)*3+sin(w*1.8)*1.5-6*(.5+.5*wave)**6-3*sin(w*7.5)+brush
 grain+=(-44*g(knot,.033)-18*g(knot-.061,.01)-13*g(knot-.093,.006)-4*g(knot-.13,.012))*step(rand(-6)-.09)
 joint=mn((.5-abs(x))*W,mn(y,1-y)*H)+noise(x,2,10)*.001
 b=mix('db9b64','ffe6b1',.64+rand(24)*.17+rand(7)*.12+rand(-2)*.07)
 b+=field(grain+pat(x)*.58 +g(abs(x)-.458,.034)*7)
 b=mix(b,'995331',g(joint,.011)*.53)
 b=mix(b,'77402e',step(.004-joint,.006)*.8)
 b+=field(g(joint-.009,.004)*16)
 # occasional recessed nail heads and scratches
 d=metric(abs(x)*W-.136,mn(y,1-y)*H-.05)
 b=mix(b,'975931',g(d,.011)*.73)
 b+=field(g(d-.015,.005)*17)
 if walk:
  a=box(X-2.62,Y-1.5,.256,1.26,.069)
  p=metric(X-2.90,mn(Y,3-Y))-.115
  sl=box(X-2.53,Y-1.455,.34,1.22,.093)
  arch=abs((Y-X*.26+.754+1.5)%3-1.5)
  shade=.38*g(mx(a,0),.18)+.27*g(mx(sl,0),.29)+.56*g(mx(p,0),.085)+.12*g(p,.27)
  shade+=.23*g(X-.866,.15)+.17*g(arch,.112)+.115*g(arch,.31)
  shade+=.085*g(X-2.9,.74)+.21*g(arch-.68,.29)*g(X-1.62,.36)
  for j in range(4):
   shade+=leafshadow((X-2.09)*.71,(Y-.48-j*.68)*.83,j)*.186
  shade+=g(X-3.01,.35)*g(Y-1.5,1.12)*.18
  # slender stringing on both sides
  d=abs(X-1.09)
  b=mix(b,'b36d46',line(d,.026,.006)*.71+line(d-.059,.007,.006))
  b=mix(b,'fff4cd',line(d,.009,.004))
  b=star(b,X-1.09,Y-1.5,.131)
  b=mix(b,'9d5535',step(X-4.45,.01)*.7)
 else:
  a=box(X+1.35,Y+.055-1.6,.20,.739,.132)
  d=box(X+1.19,Y+.055-1.72,.253,.81,.123)
  shade=.41*g(mx(d,0),.091)+.21*g(mx(d,0),.32)+.82*g(mx(a,0),.051)
  shade+=.13*g(Y,.28)+.23*g(abs(X)-4.76,1.23)+.07*g(Y-8.94,1.05)
  shade+=.17*g((Y+X*.29-.62)%3-1.5,.23)*g(abs(X)-4.55,1.51)
  for sign in [-1,1]:
   for j in range(5):
    shade+=.105*leafshadow((X-sign*(2.9+.62*sin(j*2)))*.49,(Y-.21-.26*j)*.58,j*.32)
  shade+=.136*g(Y-.41+X*.168,.129)*g(X,3.46)
  shade+=.10*g(Y-1.56+X*.232,.307)*g(X,2.85)
  # approach dots and a star rose in marquetry
  for j in range(-3,4):
   dx=X-j*.229
   for pos in [1.12,3.96,4.87]:
    d=metric(dx,Y-pos)
    b=mix(b,'824326',step((.035 if j==0 else .024)-d,.007)*.88)
    b+=field(g(d-.032,.005)*12)
  for off in [1.01,4.32]:
   d=abs(X)-off
   b=mix(b,'b76d3e',line(d,.021,.005)*.88+line(d-.046,.007,.006))
   b=mix(b,'ffe8ac',line(d,.006,.006))
  b=star(b,X,Y-2.48,.254)
  for off in [-1,1]:
   b=star(b,X+off*.414,Y-2.48,.104)
   b=star(b,X+off*.61,Y-2.48,.049)
  b=mix(b,'9d5535',step(abs(X)-4.45,.01)*.7)
 # amber pools of afternoon light, cool occlusion
 shade+=.027*noise(X,27)+.027*sin(Y*3+X*4)*sin(X*5)
 b=mix(b,b*C([.41,.34,.46])+C([4,0,9]),mn(shade,1.36))
 b=mix(b,'fff2d2',g(X-(1.56 if walk else -.53),.72)*.23)
 return b
make('deck',maple)
make('walk',maple,True,scale=2)
def jade(u,v):
 a=ramp(v,[(0,'164d46'),(.13,'498767'),(.3,'70ad82'),(.55,'529771'),(.78,'3c7f62'),(.91,'386655'),(1,'183f3b')])
 a+=field(1.32*pat(u)+noise(u,3,24)*2.2+sin(u*17)*4)
 # worn flecks in the baked enamel, especially at the edges
 speck=noise(u,4,2)+noise(u,2,6)*.44
 distress=step(speck-2.13,.45)*(.17+.48*g(v-.8,.16)+.43*g(abs(u-.5)-.471,.08))
 a=mix(a,'f8dd9b',distress*.58)
 return a
def flare(x,y):
 return 39*g(x,.032)*g(y,.011)+32*g(x,.006)*g(y,.032)
def cab(u,v,end=False):
 x=u*(.42 if end else 1.5);z=(1-v)*.72
 a=jade(u,v)
 if end:
  a=star(a,x-.21,z-.28,.151)
  a+=field(flare(x-.217,z-.25))
  a*=field(1-.25*g(abs(x-.21)-.21,.061))
  a+=field(g(abs(x-.21)-.145,.023)*19)
  h=.463
 else:
  # radial fan, sunburst inlaid with strips of different woods
  cx=x-.572;cy=z-.084
  theta=np.arctan2(cx,cy)*9/pi
  r=metric(cx*.849,cy)
  f=.5-.48*cos(np.floor(theta)*pi)
  d=(theta%1-.5)
  veneer=mix('a94825','db7e3b',f+.16*(sin(theta*7)+.4))
  veneer+=field(sin(theta*31)*4+noise(u,2,14)*3+pat(u)-g(abs(d)-.48,.04)*28+g(abs(d)-.415,.035)*20)
  veneer=mix(veneer,'692324',.29*g(r-.33,.037)+.42*g(r,.14))
  a=mix(a,veneer,step(.332-r))
  a=rim(a,r-.332,.013,u)
  a=rim(a,r-.079,.012,u)
  a=mix(a,bronze(.76-5*cy),step(.065-r))
  # sweeping coach line
  h=.463+.091*g(x,.302)**.66+.006*sin(x*pi/1.5)**2
  f=metric(mx(x-1.09,0),mx(.191-z,0)*1.08)
  dist=mn(h-z,.187-f)
  seam=mn(h-z-.029,(1.405-x))
  a=mix(a,rim(a,mn(h-z-.023,.274-metric(mx(x-1.047,0),mx(.19-z,0)*.95)),.008,u),step(x-.186,.185))
  a=star(a,x-.157,z-.342,.085)
  a=star(a,x-1.063,z-.27,.119)
  a=star(a,x-1.19,z-.185,.035)
  a=star(a,x-.913,z-.372,.035)
  a+=field(g(x-.099,.042)*22+g(x-1.382,.051)*19-20*g(x,.05)-19*g(x-1.5,.055))
  a+=field(flare(x-1.08,z-.26)+flare(x-.457,z-.406))
 # foot and ivory shoulder
 a=mix(a,mix('142225','36624e',z/.07),step(.069-z,.016))
 a=rim(a,z-.081,.022,u)
 a=rim(a,z-.116,.0039,u)
 ceramic=ramp(z-h,[(-.01,'99592d'),(.008,'c89560'),(.041,'ffe1ac'),(.086,'fff4cd'),(.117,'ffefc5'),(.19,'dbb07d')])+field(pat(u))
 a=mix(a,ceramic,step(z-h))
 a=rim(a,z-h,.009,u)
 a=rim(a,z-h-.041,.004,u)
 if end:a+=field(17*g(x-.157,.031)*g(z-.292,.157))
 return a
make('cab',cab,scale=2)
make('nose',cab,True,scale=2)
def bench(u,v):
 x=u*1.5;y=(v-.5)*.42
 d=box(x-.857,y,.523,.102,.075)
 a=ramp(abs(y),[(0,'ffefcf'),(.073,'fbe4bb'),(.128,'fff6d9'),(.148,'ffdfa3'),(.2,'be925e')])
 a+=field(pat(u)+19*g(x-.18,.016))
 b=ramp(abs(y),[(0,'875232'),(.046,'723b27'),(.076,'412124'),(.107,'271e1f')])
 b+=field(noise(x,58,2)*5+3*sin(y*517))
 a=mix(a,b,step(-d))
 a=rim(a,d,.008,u)
 a=rim(a,box(x-.75,y,.637,.116,.062),.0035,u)
 a=star(a,x-.231,y,.071)
 for p in [.55,.9,1.25]:
  r=metric(x-p,y)
  a*=field(1-.7*g(r,.103)-.21*g(r,.165))
 return a
make('top',bench,scale=2)
def enamelball(u,v,i):
 t=(u-.5)*2*pi;p=(.5-v)*pi
 x=sin(t)*cos(p);y=cos(t)*cos(p);z=sin(p)
 def dot(X,Y,Z):return (X*x+Y*y+Z*z)/math.sqrt(X*X+Y*Y+Z*Z)
 def cusp(X,Y,Z,width):return exp((dot(X,Y,Z)-1)/width**2)
 phase=x*4-y*3+z*5+sin(x*5+y*4)*1.4+sin(y*5-z*3+x)*1.6+i*1.56
 marb=sin(phase*3+sin(phase*5+x*16)+.32*sin(y*19-z*9))
 light=dot(.52,.46,.89)
 base=ramp(.5+.5*light,[
  [(0,'3d1523'),(.18,'751422'),(.44,'bd2221'),(.72,'ec3e2b'),(.96,'ff6040')],
  [(0,'0b2129'),(.21,'054448'),(.51,'11797a'),(.72,'18a4a0'),(.96,'52d0ba')],
  [(0,'70291a'),(.25,'c6630f'),(.45,'ec8e0c'),(.72,'ffbf14'),(.96,'ffdd50')]][i])
 a=base*field(1+.064*marb+.052*cos(phase*2)-.115*(marb*.5+.5)**6+.023*sin(phase*23))
 a+=field(g(z+.73,.123)*21+g(z+.43,.11)*7)
 a=mix(a,'bff6f5',.21*g(z-.47,.29)+.17*cusp(-1,.3,.6,.29))
 a+=field(cusp(.49,.54,.81,.26)*49+cusp(.6,-.86,.64,.22)*44+cusp(-.77,.4,.39,.12)*31)
 a=mix(a,'fffeee',step(dot(.49,.55,.81)-.992,.003)*.95+step(dot(.67,.43,.69)-.998,.001)+step(dot(.69,-.85,.61)-.993,.004)*.73)
 a=mix(a,'fffde6',.92*step(dot(-.76,.76,.4)-.996,.002)+.84*step(dot(-.86,.649,.271)-.999,.001))
 a+=field(41*cusp(-.76,.47,.47,.066)+noise(u,1)*.8)
 # drill sockets with a rolled edge and a dark core
 for X,Y,Z,S in [(-.48,.56,.674,.108),(-.19,.608,.772,.099),(-.29,.17,.949,.135)]:
  d=sqrt(mx(0,2-2*dot(X,Y,Z)))/S
  a+=field(58*g(d-1.12,.14)-33*g(d-1.35,.13))
  a=mix(a,mix('170f1b',base*.59,.88*g(d-.86,.16)),step(1-d,.11))
 a*=field(1-.72*g(z+1,.116))
 return a
for i in range(3):make('ball'+str(i),enamelball,i,scale=2)
def badge(u,v):
 x=(u-.5)*2.26; y=(.5-v)*.697
 a=jade(u,v)
 # curved bonnet and shadowed, gilded lower valance
 top=.262-.19*abs(x)**3
 a+=field(17*g(y-top+.086,.11)+16*g(abs(x)-.92,.033)-25*g(abs(x)-1,.044))
 a=mix(a,'fff0c4',step(y-top-.014))
 a=rim(a,y-top,.014,u)
 a=rim(a,y-top+.042,.004,u)
 a=rim(a,y+.281,.009,u)
 for s in range(3):
  d=mn(.719-.107*s-abs(x)+y*.6,.033-abs(y-.092+s*.087))
  a*=field(1-.51*g(d,.029))
  a=mix(a,bronze((y-.092+s*.087)/.066+.5),step(d,.005))
 # raised gold medallion with red pin and hand-rubbed highlight
 cy=y+.015
 r=metric(x,cy)
 a*=field(1-.38*g(metric(x,cy+.02)-.194,.104))
 a=mix(a,mix('ffdb8c','fff9d8',.55+cy*2.9),step(.247-r,.003))
 a=rim(a,r-.252,.019,u,.84+.22*cos(np.arctan2(cy,x)*2+2.25))
 a=rim(a,r-.217,.004,u)
 for s in [-1,1]:
  a=star(a,x-.887*s,y+.072,.082)
  a=star(a,x-.745*s,y+.167,.026)
  a=star(a,x-.147*s,cy+.054,.037)
  a=star(a,x-.129*s,cy-.079,.024)
 h=cy+.16
 radius=.043+.029*g(h-.077,.061)-.011*g(h-.204,.041)+.012*g(h-.279,.047)
 d=mx(abs(x)-radius,mx(-h,h-.275))
 d=np.where(h>.275,metric(x,h-.275)-.054,d)
 d=np.where(h<.036,metric(mx(0,abs(x)-.024),h-.036)-.036,d)
 a=mix(a,'ac5728',g(d,.012)*.62)
 red=mix('9e1d1f','ed4831',.26+.74*g(x+.024,.051))
 red=mix(red,'fff1bd',line(h-.211,.008)+line(h-.241,.009))
 red+=field(49*g(x+.032,.011)*g(h-.086,.044)+72*g(x+.023,.013)*g(h-.295,.012))
 a=mix(a,red,step(-d,.003))
 a+=field(pat(x)*.47+flare(x+.148,cy-.208))
 return a
make('sign',badge,scale=2)
def body(u,v,rear=False):
 x=(u-.5)*(1.64 if rear else 2.95)
 y=(.5-v)*1.15
 a=jade(u,v)
 d=box(x,y,.683 if rear else 1.375,.47,.109)
 a+=field(13*g(y-.373,.12)+15*g(d+.015,.018)-28*g(d-.007,.011))
 a=rim(a,d,.008,u)
 a=rim(a,y+.48,.023,u)
 if rear:
  for i in range(6):
   d=box(x,y-.265+.084*i,.352,.022,.018)
   a+=field(g(d-.004,.011)*39)
   a=mix(a,'133633',step(-d,.009)*.96)
 else:
  for s in [-1,1]:
   for i in range(3):
    d=box(x-s*(1.035-.148*i)-.23*y,y-.005,.026,.239,.026)
    a+=field(g(d-.008,.009)*28)
    a=mix(a,'184237',step(-d,.012)*.93)
  a=star(a,x,y,.255)
  for s in [-1,1]:a=star(a,x-.358*s,y,.084)
 for s in [-1,1]:
  for k in [-1,1]:
   d=metric(abs(x)-(.58 if rear else 1.275),y-.375*s)
   a=mix(a,bronze((d/.023)*.81),step(.027-d,.008))
 return a
make('flank',body,scale=2);make('tail',body,True,scale=2)
def pit(u,v):
 a=mix('161020','623e42',.24+.23*u+.52*v)
 a+=field(-15*g(v,.17)-12*g(abs(u-.5)-.5,.104)+pat(u)*.55+3*sin(u*95)+8*g(v-.79,.021))
 return a
make('pit',pit)
def pottery(u,v,end=False):
 x=(u-.5)*(.52 if end else 2.5)
 y=(.5-v)*.37
 a=ramp(v,[(0,'ffbc72'),(.065,'ffb277'),(.114,'ef8450'),(.177,'c26239'),(.208,'8d3825'),(.283,'a54629'),(.414,'d7693c'),(.691,'da7143'),(.79,'b65731'),(.82,'993e27'),(.86,'f59b5e'),(.93,'bb5837'),(1,'793429')])
 a*=field(1-.23*g(v,.317)*(sin(x*17)*.36+.49+.16*sin(x*32))-.108*g(v-1,.127))
 a+=field(1.18*pat(u)+noise(u,12,25)*3+noise(u,4,24)*2+g(abs(x)-(.198 if end else 1.182),.016)*21-19*g(abs(x)-(.253 if end else 1.24),.036))
 for offset in ([0] if end else [-.825,0,.825]):
  xx=abs(x-offset)
  t=y+.079
  # stencilled palmettes
  d=mn(mn(t,.142-t),.019*sin(t*22)**2-xx+.004)
  d=mx(d,mn(mn(.097-xx,xx-.009),.016*sin(xx*30)-abs(t-.062*sin(xx*19)+.005)))
  a=mix(a,'873b2b',g(d,.006)*.58)
  a=mix(a,mix('fcba67','ffdf99',v),step(d,.002)*.82)
  if not end:
   a=mix(a,'ffb779',line(abs(x-offset)-.381,.006,.004)*step(.097-abs(y+.01),.009))
   a*=field(1-.23*g(abs(x-offset)-.41,.012))
   a+=field(20*g(abs(x-offset)-.425,.012))
 a+=field(g(y+.092,.003)*38+g(y-.093,.004)*31)
 return a
make('clay',pottery,scale=2);make('end',pottery,True,scale=2)
def dirt(u,v):return C('603427')+field(noise(u,4,2)*8+pat(u)-29*g(abs(v-.5)-.5,.182))
make('earth',dirt)
def basket(u,v):
 xx=u*18;yy=v*8
 w=sin(pi*xx)*cos(pi*yy)
 a=mix('763121','ec9952',.53+.38*w+.25*cos(xx*6.28))
 a*=field(1-.24*g(sin(yy*pi),.28)-.31*g(v,.32)-.31*g(v-1,.23))
 a+=field(noise(u,7,1)*6+pat(u))
 a=rim(a,v-.123,.066,u)
 a=rim(a,v-.878,.043,u)
 return a
make('weave',basket)
def leaf(u,v,i):
 x=(u-.5)*2
 t=abs(x)
 # graduated washes, a folded midrib and secondary veins
 phase=v+(.094+.043*sin(v*4))*t**1.34+noise(u,24,47)*.005
 rib=(phase*9.7)%1
 lit=.12*sin(phase*61)+.08*noise(u,18,43)+.09*noise(u,5,24)
 light=.89-.8*v**2-.16*t+.045*sin(phase*62)+lit*.34-.19*step(x,.061)
 a=ramp(light,[
 [(0,'163231'),(.27,'19543a'),(.5,'338041'),(.74,'81b239'),(1,'d9df55')],
 [(0,'102835'),(.3,'144f3b'),(.5,'277b49'),(.8,'5eab4a'),(1,'b4db59')],
 [(0,'183330'),(.26,'284a30'),(.56,'578934'),(.83,'97b339'),(1,'d7da5e')],
 [(0,'163438'),(.33,'215941'),(.64,'479343'),(1,'bbd346')]][i])
 if i in [0,2]:
  q=(t if i==0 else 1-t)
  f=.723+.058*sin(v*7+x*2)+noise(u,3,72)*.031+.08*v
  a=mix(a,mix('416b37','ffec88',light+.096),step(q-f,.028)*.94)
  a+=field(21*g(q-f+.08,.023))
 a+=field(11*g(rib-.52,.056)-10*g(rib-.44,.051)+6*sin(phase*126)+7*noise(u,2,39)+pat(u)+g(t-.94,.029)*13)
 a*=field(1-.23*g(x-.048,.039))
 a=mix(a,'dfef74',g(x,.018+v*.032)*.68)
 a+=field(24*g(v-.279,.089)*g(x+.273,.38))
 a*=field(1-.39*g(v-1,.19))
 a+=field(15*g(v-.24,.12)*g(x+.33,.23)-6*g(t-.87,.137)*g(v-.62,.31))
 return a
for i,k in enumerate(['reed','spear','wave','ivy']):make(k,leaf,i)
def flower(u,v,i):
 x=u*2-1;t=abs(x)
 w=clip(.99-v**1.7-.123*t+.027*sin(16*x),0,1)
 a=ramp(w,[
 [(0,'791e39'),(.25,'d33547'),(.66,'fb574d'),(.87,'ff8867'),(1,'ffce96')],
 [(0,'9f3d1d'),(.25,'e76c14'),(.6,'ffaf08'),(.8,'ffcf2c'),(1,'fff592')],
 [(0,'7e1e46'),(.32,'c92c5f'),(.7,'f76083'),(1,'ffbca7')]][i])
 a+=field(13*cos(x*8+v)+5*sin(x*18)+g(t-.89,.09)*26+noise(u,2,27)*4+g(v-.16,.064)*14)
 return a
for i in range(3):make('petal'+str(i),flower,i)
def pollen(u,v):
 d=metric(u-.5,v-.5)
 a=ramp(d,[(0,'ffe05a'),(.26,'feb22b'),(.4,'ed7012'),(.54,'9d361b')])
 a+=field(15*noise(u,2)+29*g(d-.359,.039))
 return a
make('pollen',pollen)
def trim(u,v,kind):
 d=cos(2*pi*(u-.128))
 gold=bronze(.9-.806*(d*.5+.5))*field(.88+.154*d)
 gold+=field(60*g(d-.96,.093)+16*g(d-.07,.14)+pat(u)*.68)
 white=ramp(d,[(-1,'ad7856'),(-.82,'cca476'),(-.45,'e0c494'),(.09,'f5daad'),(.67,'fff5d2'),(1,'fffbe1')])
 white+=field(pat(u)*.71+noise(u,2,33)*1.4+g(d-.45,.096)*7)
 if kind==0:return gold
 if kind==1:return white
 if kind==2:
  white+=field(-18*g(sin(pi*u*8),.36)+g(sin(pi*u*8+.51),.24)*10)
  h=(1-v)*2.2
  for y,r in [(.091,.087),(.224,.019),(.749,.063),(.846,.016),(2.044,.022),(2.17,.074)]:
   a=abs(h-y)
   white*=field(1-.36*g(a-r,.036))
   white=mix(white,gold*field(.91+.16*sin((h-y)*68)) + field(26*g(a-r*.68,.013)-28*g(a-r,.011)),step(r-a,.009))
  return white*field(1-.42*g(h,.143))
 if kind==3:
  white+=field(-25*g(sin(pi*u*6),.28)+12*sin(pi*u*12))
  for center in [.012,.197,.5,.803,.988]:
   a=abs(v-center)
   white*=field(1-.29*g(a-.014,.012))
   white=mix(white,gold,step(.016-a,.003)+line(a-.026,.003))
  return white
for i,key in enumerate(['glow','cream','plinth','arc']):make(key,trim,i)
atlas.save('tmp/garden.jpg',quality=96,subsampling=0)
atlas.resize((1152,1152),Image.Resampling.LANCZOS).save('tmp/map.png')

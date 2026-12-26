"""Author the five UV paintings. All dimensions are in final texels.
Invoked by make.py with the workstation Python for Pillow's JPEG/PNG codecs."""
import sys,os
import numpy as np
from math import pi
from PIL import Image,ImageDraw
T=2*pi
sin=np.sin;cos=np.cos;exp=np.exp
clip=lambda a:np.clip(a,0,1)
def smooth(a):
 t=clip(a);return t*t*(3-2*t)
def noise(x,y,k=0):
 # uneven wash granulation
 i=np.floor(x);j=np.floor(y);u=x-i;v=y-j
 def h(a,b):return (np.sin(a*145.71+b*19.377+13*k+2.4)*16322.484)%1-.5
 return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def mix(a,b,f):return a+(b-a)*clip(f)
def line(a,w,b=.004):return clip((w-abs(a))/b+.5)
def d(x):return abs((x+.5)%1-.5)
def wash(x,y,k=1):
 return (noise(x*9,y*2,k)*.68+noise(x*21,y*5,2*k)*.49+noise(x*42,y*9,3*k)*.38+noise(x*92,y*21,6*k)*.24)
S=3
def start(base=60):
 global ink,alpha,rng
 ink=np.full((512*S,512*S),base,np.float32);alpha=np.ones_like(ink)
 rng=np.random.default_rng(908)
def patch(r,f,pad=4,cut=False):
 l,t,w,h=r
 x0=max(0,int((l-pad)*S));y0=max(0,int((t-pad)*S));x1=min(512*S,int((w+pad)*S));y1=min(512*S,int((h+pad)*S))
 y,x=np.mgrid[y0:y1,x0:x1].astype(np.float32)
 u=((x+.5)/S-l)/(w-l);v=((y+.5)/S-t)/(h-t)
 val=f(u,v)
 if cut:
  val,a=val
  alpha[y0:y1,x0:x1]=a
 ink[y0:y1,x0:x1]=val
def detail(fn):
 global ink
 # draw at 3x for small incised lines and thread
 im=Image.fromarray(np.clip(ink,0,255).astype('uint8'))
 draw=ImageDraw.Draw(im)
 def stroke(points,col,width=1):
  draw.line([(round(x*S),round(y*S)) for x,y in points],col,max(1,round(width*S)),joint='curve')
 def poly(points,col):
  draw.polygon([(round(x*S),round(y*S)) for x,y in points],col)
 def oval(box,col):
  draw.ellipse(tuple(round(x*S) for x in box),col)
 fn(stroke,poly,oval)
 ink=np.asarray(im).astype(np.float32)
def finish(name):
 val=ink+rng.normal(0,3.65,ink.shape)
 val=np.array(Image.fromarray(val.astype('f')).resize((512,512),Image.Resampling.LANCZOS))
 # Neutral charcoal in the shadows and slightly warmer rag paper in the light
 b=clip(1-((val-161)/151)**2)
 rgb=np.stack((val+4*b,val+.45*b,val-5*b),axis=2)
 im=Image.fromarray(np.uint8(np.clip(rgb,5,255)))
 if name=='casement':
  a=alpha.reshape(512,S,512,S).mean((1,3))
  im.putalpha(Image.fromarray(np.uint8(a>=.49)*255));im.save('tmp/'+name+'.png')
 else:im.save('tmp/'+name+'.jpg',quality=97,subsampling=0)
def wood(u,t,k=0,pale=0):
 w=u+.014*sin(t*13+k)+.025*noise(u*7,t*7,k)
 b=wash(w,t*3,k+1)
 side=cos(T*(w-.34))
 val=30+32*side+22*b+15*noise(w*68,t*6,k)+15*sin(w*3*T+.6)+8*noise(w*122,t*13)
 val+=65*line(d(w-.44),.057+.068*b,.025)+24*line(d(w-.14),.075+.08*b,.02)
 if pale:val= mix(val,165+side*52+60*b+15*noise(w*46,t*5),smooth(2+b*5))
 # worn varnish beneath long strokes, and the two edges that catch the light
 val+=96*smooth((b-.209)*9)*(.4+.6*cos(T*w)**2)
 val=mix(val,241+24*b,line(d(w*2-.05),.055+b*.071,.03)*smooth(1.28+2*b))
 return np.maximum(val,12)
def silver(u,t):
 n=wash(u,t)
 return np.maximum(14,73+41*cos(T*(u-.36))+137*line(d(u-.34),.123+.046*n,.037)+125*line(d(u-.93),.052,.015)+54*n+30*line(d(u-.66),.063,.035)+28*noise(u*45,t*2))
def clock():
 start()
 def lens(u,v,rev):
  x=u*2-1;y=v*2-1;r=np.hypot(x,y);a=np.arctan2(y,x)
  # buffed in arcs around the rim, broad diagonal swipe across the field
  n=wash(.8*x+.53*y,.53*x-.8*y)
  s=noise(r*60,8*a)+.54*noise(r*134,23*a)
  k=163-30*x-28*y+44*n+24*noise((x+y)*19,(x-y)*3)
  k+=41*smooth((x+y+n*.18+.27)*9)+40*line(x+y+.27,.17+.18*n,.035)
  k+=21*line(x+y-1.03,.15+.1*n,.025)
  if rev:k=135+.64*(k-165)+48*y+43*n
  # one crescent of reflected darkness, organic broken bristle edge
  c=np.hypot(x-.20,y+.227)
  inky=smooth((.842-r+.022*s+.02*n)*81)*smooth((c-.746+.06*n+.027*s)*58)
  if not rev:
   k=mix(k,22+23*n+25*s+23*line(c-.835,.023,.014),inky)
   k+=83*line(c-.822,.007,.003)*line(r,.812)*(1-smooth(2*n+.31))
  else:k-=52*inky
  k+=13*s
  # light and dark cuts in the turned silver
  k+=60*line(r-.591,.004,.003)-105*line(r-.602,.005,.004)
  k+=55*line(r-.857,.015,.008)-100*line(r-.878,.011,.007)
  k=mix(k,113-94*(x+y)+54*s,line(r-.912,.026,.006))
  k=mix(k,244+28*s,line(r-.965,.031,.012))
  k-=109*line(r-.941,.007,.005)
  k+=70*smooth((.25+s)*5)*line(r-.69,.003,.005)
  return k
 for x,rev in [(127,False),(385,True)]:patch((x-119.6,6.4,x+119.6,245.6),lambda u,v:lens(u,v,rev))
 def ferr(u,v):
  t=u*.415;n=wash(v,u)
  c=silver(v,u)
  a=wood(v,u,3)
  c=mix(c,a,smooth((t-.332)*120))
  for d0 in [.032,.077,.117,.151,.2,.224,.248,.297,.319,.336,.38,.401]:
   c+=line(t-d0,.0035,.003)*72-line(t-d0-.008,.004,.005)*68
  c=mix(c,82+60*cos(v*T-.58)+55*sin(v*T*24)+41*n+56*line(d(v*24),.089,.02),line(t-.271,.024))
  return c
 patch((7,259,240,371),ferr)
 def rod(u,v):
  val=wood(v,u,2)*.81
  dist=d(2*v-.5)
  w=.069+clip(1-abs(u-.415)/.049)*.178
  val=mix(val,218+37*wash(v,u*7),line(dist,w,.018))
  val=mix(val,25+28*wash(v,u*7),line(dist,w-.073,.012))
  val+=58*line(dist-.063,.017,.016)
  return val
 patch((7,383,505,447),rod)
 def grip(u,v):
  a=wood(v,u)
  j=u*.25+.69;n=wash(u,v*2)
  f=(u*6.9+v+.084*noise(u*7,v*4))%1
  g=85+36*cos(T*(v-.36))+32*n+24*noise(f*13,v*5)-47*line(f-.09,.1,.13)+54*line(f-.72,.18,.09)+23*line(f-.86,.025,.016)
  g+=111*line(d(v-.065),.039+.024*n)
  a=mix(a,g,line(j-.798,.078+.006*sin(v*T)))
  return mix(a,silver(v,u)+79*line(j-.903,.004)-83*line(j-.913,.006),smooth((j-.88)*200))
 patch((252,259,504,371),grip)
 patch((7,459,327,504),lambda u,v:silver(u,v)*.89)
 patch((352,461,394,503),lambda u,v:171+61*wash(u,v))
 def scratches(st,pl,ov):
  for h in [127,385]:
   for _ in range(62):
    r=rng.uniform(75,103);a=rng.uniform(0,T);q=rng.uniform(.039,.37)
    st([(h+r*np.cos(i),126+r*np.sin(i)) for i in np.linspace(a,a+q,8)],int(rng.choice([132,244,251,76])),rng.uniform(.24,.72))
 detail(scratches)
 finish('pendulum')
def coat():
 start()
 def shaft(u,t):
  v=wood(u,t*1.45,4);b=wash(u,t*2)
  for y,w in [(.906,.021),(.51,.026),(.163,.015),(.062,.007)]:
   v+=line(t-y,w,.014)*(27+32*b)-64*line(t-y-w,.008,.008)+64*line(t-y+w*.65,.004,.005)
   v+=77*line(t-y-.006,.002,.002)
  v=mix(v,220+35*b,line(d(2*u-.045),.089+.093*b,.045)*clip(1.07+1.9*b))
  v=mix(v,silver(u,t)*.65,clip((.047-t)*650))
  return v
 patch((6,6,118,505),shaft)
 for i in range(5):
  def arm(u,t):
   n=wash(u,t*2,i+2)
   v=wood(u,t,i+1)
   # Flecks of the dark varnish left on the bends
   l=wash(u+.02*sin(21*t),t*6,i+1)
   w=170+46*sin(u*T)+67*n+52*l+20*noise(u*39,t*32)
   w=mix(w,v,smooth((l*-1-.224+n*.2)*9))
   w=mix(w,249+18*n,line(d(u-.3),.089+.112*l,.02))
   if i:v=mix(v,w,smooth((t-.19+.32*n)*8))
   v+=52*line(d(u*2-.38),.047+l*.085,.027)
   if not i:v=mix(v,223+40*n,line(d(u-.62),.033+.055*l,.018))
   v-=70*line(t-.071,.008)
   v+=66*line(t-.057,.006)
   return v
  patch((130+52*i,6,171+52*i,506),arm)
 for i in range(3):
  def foot(u,t):
   n=wash(u*1.5,t*.43,i)
   return mix(wood(u,t*.18,i),142+90*n+34*noise(u*61,t*4),smooth((t-.42+.48*n)*14))
  patch((393,8+76*i,505,70+76*i),foot)
 for r in [(400,244,457,301),(399,330,446,377),(452,438,503,490),(407,450,440,484)]:
  patch(r,lambda x,y:139+68*wash(x,y)+37*sin(52*np.hypot(x-.38,y-.48)))
 def name(st,pl,ov):
  for x in (145,):
   for y in (306,313,324,329,336,344,348):
    a,b=rng.uniform(1.8,3.6),rng.uniform(1.,4.)
    st([(x-a,y+4),(x,y),(x+b,y+3),(x+1,y+1)],241,1.85)
   st([(x-3,309),(x-4,349),(x-2,358)],184,.7)
 detail(name)
 finish('coatstand')
def linen():
 start(156)
 # Project the two hand painted fabric studies onto the cloth UVs.
 src=np.asarray(Image.open('linen.png').convert('L'),dtype=np.float32);h,w=src.shape
 for i in range(2):
  def fabric(u,v):
   x=np.int32(clip(u)*(w-1));y=np.int32((clip(v)+i)*.5*(h-1))
   c=src[y,x]*1.11-21
   n=wash(u,v*4)
   l=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
   c=mix(c,246+23*n,line(l-.012,.006+n*.008,.004))
   return c
  patch((8,6+i*256,477,250+i*256),fabric)
 def quill(u,v):
  w=u-.5
  return 188-31*np.sign(w)+25*sin(42*v+11*abs(w))+86*line(w,.083)+16*wash(u,v)-67*line(w+.063,.037)
 patch((490,21,506,210),quill)
 finish('pillow')

def parasol():
 start(28)
 def roof(u,v):
  x=(u-.5)*2;y=(v-.5)*2
  r=np.hypot(x,y);a=np.arctan2(y,x)
  g=4*a/pi;f=(g+.5)%1-.5
  w=f+.025*sin(r*10+2*g)*r
  n=wash(g*.8+.06*noise(g*3,r*5),r*1.8)
  b=noise(g*6,r*5,4)
  v=21-11*x-11*y+28*n+21*b
  v+=33*line(w+.192,.122+.1*b,.092)+11*line(w-.343,.06+n*.08,.082)
  v+=43*line(w+.106,.092+.07*n,.03)*smooth((n+.24)*3)
  v-=28*line(w-.102,.052+.046*b,.035)
  v+=104*line(f+.026,.037+.051*n,.011)*clip(.69+.81*r-.36*y)
  v+=98*line(f,.012+.01*b,.009)
  v+=59*line(w+.056,.012+.013*n,.013)
  # exact distance to the two edges forming each scallop
  X=r*cos(abs(f)*pi/4);Y=r*sin(abs(f)*pi/4)
  h=np.where(Y<.859*sin(pi/12),1-X-Y*(1-.859*cos(pi/12))/(.859*sin(pi/12)),.859*cos(pi/24)-r*cos((.5-abs(f))*pi/4))
  v+=50*line(h-.06,.049+.08*n,.019)
  v+=51*line(h-.045,.0055,.006)
  v=mix(v,236+43*n,smooth((.020+n*.021-h)*183)*smooth(1.4+1.8*b))
  v+=63*line(h-.032,.005,.005)*line(d(a*81),.18)
  v-=21*line(r-.128,.047,.026)
  v+=88*line(r-.082,.007,.009)
  v=mix(v,142-90*cos(a)+43*n,clip((.065-r)*171))
  return np.maximum(v,9)
 patch((8.15,8.15,379.85,379.85),roof)
 def furled(u,v):
  n=wash(u*2,v*2.8,3)
  f=d(u*8+.072*n+.16*sin(10*v))
  a=23+31*n+27*cos(T*u-1)-23*sin(f*7)
  a+=98*line(f,.102+n*.093,.05)+78*line(f,.037,.024)
  a+=96*line(v-.055,.015+.014*n,.014)
  a+=21*line(v-.08,.031,.025)
  leather=35+19*cos(T*u-1)+26*wash(u,v*5)
  leather+=107*line(abs(v-.27)-.03,.004,.005)
  leather+=65*line(abs(v-.27)-.021,.002)*line(d(u*34),.27)
  return np.maximum(9,mix(a,leather,line(v-.27,.044)))
 patch((396,6,505,378),furled)
 def cane(u,v):
  s=wood(v,u,7)+19
  return mix(s,silver(v,u)*.69+87*line(u-.807,.023)+59*line(u-.754,.009),smooth(250*(u-.742)))
 patch((6,393,322,436),cane)
 patch((337,396,503,435),lambda u,v:silver(u,v)*.63)
 patch((7,449,319,503),lambda u,v:104+silver(u,v)*.73-82*line(v-.22,.048)-68*line(v-.45,.038))
 patch((341,449,365,503),lambda u,v:44+154*line(u-.4,.18,.05)+54*wash(u,v))
 patch((456,454,503,501),lambda u,v:120+49*wash(u,v))
 def fixes(st,pl,ov):
  # The same two repairs are staggered across the rolled fabric
  def darn(x,y,size,theta):
   a,b=cos(theta)*size,sin(theta)*size
   def p(u,v):return (x+a*u-b*v,y+b*u+a*v)
   pl([p(-.76,-.58),p(.87,-.67),p(.78,.73),p(-.85,.65)],73)
   for j in range(2):
    for i in range(7):
     h=(i-3)*.227
     ends=[p(h+rng.uniform(-.05,.05),(-1)**k*rng.uniform(.78,1.02)) if j else p((-1)**k*rng.uniform(.88,1.12),h) for k in range(2)]
     for pt in ends:ov([pt[0]-1,pt[1]-1,pt[0]+1,pt[1]+1],14)
     st(ends,int(rng.uniform(153,235)),.83 if size>9 else .61)
   st([p(-.36,-.61),p(.64,.53)],247,1.16)
  darn(304,148,13,.37);darn(137,306,10,-.32);darn(408,65,5,.27);darn(436,220,4,.6)
  for x,y in [(424,106),(479,106)]:
   for off,c,width in [(1,10,3),(0,201,1.5)]:
    st([(x-8+off,y-12),(x+7+off,y-12),(x+7+off,y+12),(x-8+off,y+12),(x-8+off,y-12)],c,width)
   st([(x-8,y),(x+3,y)],245,1.5)
 detail(fixes);finish('umbrella')
def window():
 start(100)
 def timber(u,v):
  X=u*304-152;Y=v*441-220.5;x=abs(X);y=abs(Y)
  rail=(x<118.6)&((y<16)|(y>187.6))
  s=np.where(rail,Y,X);t=np.where(rail,X,Y)
  n=wash((s+.72*sin(t*.076))*.049,t*.016,6)
  b=wash(.025*s,t*.034)
  grain=noise(.95*s+sin(t*.07),t*.063)
  # paint losses and cracks following the cut of the timber
  c=172+46*n+24*b+22*grain-19*Y/221-14*X/152
  dist=np.minimum(152-x,220.5-y)
  well=np.minimum(118.6-x,np.minimum(y-15.68,187.67-y))
  chips=smooth((-.29-n+.18*b+.1*grain+.13*line(dist,6)+.10*line(well,3))*14)
  c=mix(c,49+37*b+34*grain+83*line(n+.30,.028,.028),chips)
  c+=53*line(n+.258,.020,.024)
  c-=55*line(dist-6.5,1.5+.85*n,.75)*smooth(.49+2*b)
  c-=112*line(x-118.6,.89,.5)
  c+=56*line(x-120,.48,.38)
  c-=68*line(dist-4,.69,.32)
  c+=49*line(dist-5,.8,.42)
  c+=52*line(well+1,1.16,.41)
  c=mix(c,242+33*b+33*grain,line(dist-1,2.04+.99*n,.67))
  c=mix(c,137+51*b+23*grain+59*line(well-2,1.1),smooth((well+.5)*2))
  c-=82*line(well-4.4,.84,.76)
  c=mix(c,32+36*b+30*grain,smooth((well-6.09)*1.5))
  # cast graphite hinge straps and the escutcheon under the latch
  for y0 in (-149.45,146):
   a=Y-y0
   k=np.minimum(24-.2*(X+152)-abs(a),-123-X)
   k=np.maximum(k,7-np.hypot(X+121,a))
   c=mix(c,42+34*n+13*grain+72*line(k-2,.65),smooth(k+.5))
  k=np.minimum(10-abs(X-134),47-abs(Y)-abs(X-134)*.85)
  k=np.maximum(k,6-np.hypot(abs(Y)-45,X-134))
  c=mix(c,39+33*b+18*grain+84*line(k-1.4,.74),smooth(k+.35))
  return c
 patch((12,10.5,316,451.5),timber)
 patch((333,8,374,502),lambda u,v:73+56*wash(u,v*2)+93*line(u-.05,.06)+70*line(u-.87,.07)+13*noise(44*u,v*10))
 patch((386,7,505,83),lambda u,v:silver(u,v)*.84-63*line(d(v*3),.03)+74*line(d(v*3+.10),.028))
 patch((453,95,500,142),lambda u,v:116+51*wash(u,v))
 patch((385,157,505,218),lambda u,v:silver(u,v)*.76+40*line(v-.1,.028))
 patch((385,232,505,298),lambda u,v:wood(u,v,6)+72*line(d(4*v),.087))
 def pane(u,v,j):
  x=(u-.5)*1.40;y=v-.5
  # wide wiped diagonals, curved ghosts left by a palm
  r=np.hypot(x+.234,y-.095)
  l=(x+.73*y-.29*y*y+.126*j)
  w=wash(1.2*l,v*.77,1+j)
  d0=np.minimum(.7-abs(x),.5-abs(y))
  swath=noise(56*l,5*v,4)+.61*noise(144*l,16*v,3)
  frost=.49*w+.48*swath+noise(l*6,3*v)*.25
  frost+=.31*line(l+.35,.043)+.26*line(l-.43,.12)
  frost+=.52*smooth((.16-d0)*9)
  if not j:
   frost+=line(r-.376,.035)*(.25+.37*noise(98*r,8*y))
   frost-=.25*line(r,.38)
   frost=np.where(r<.354,-2,frost)
  return 207+42*w+30*swath+47*line(l-.36,.037),frost>.245
 for j,y in enumerate([129.325,332.675]):
  patch((64,y-67.725,264,y+67.725),lambda u,v:pane(u,v,j),pad=4,cut=True)
 def shard(u,v):
  n=wash(u-v*.5,v)
  val=127+49*n+67*line(u+v*.5-.55,.046)
  val+=123*line(u+.36*v-.36,.021,.013)+106*line(u-.64*v-.36,.022,.015)
  val-=73*line(u+.36*v-.4,.019)
  return val
 patch((387,320,505,430),shard)
 def hardware(st,pl,ov):
  for x,y in [(298,190),(298,272)]+[(x,y+s) for x in (22,35) for y in (81.55,377) for s in [-12,12]]:
   ov([x-3.4,y-3.4,x+3.4,y+3.6],10);ov([x-2.55,y-2.66,x+2.6,y+2.5],168)
   st([(x-2,y+1),(x+2,y-1)],26,1);st([(x-1.7,y-1.2),(x+.3,y-2)],248,.82)
  for _ in range(108):
   x=rng.choice([rng.uniform(18,42),rng.uniform(286,311)]);y=rng.uniform(18,417);l=rng.uniform(3,30)
   pl([(x,y),(x+rng.uniform(-1.5,1.5),y+l),(x-.3,y+l*.67),(x-1,y+l*.38)],int(rng.choice([234,136,43,253])))
 detail(hardware);finish('casement')
if __name__=='__main__':
 for k in sys.argv[1:]:dict(pendulum=clock,coatstand=coat,umbrella=parasol,casement=window,pillow=linen)[k]()

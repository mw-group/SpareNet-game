"""Material baking in UV space. Values here are in paper (sRGB) units.
The concept supplies small brush samples and the embroidered fabric."""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,abs,maximum as mx,minimum as mn,where
def sat(x):return np.clip(x,0,1)
def mix(a,b,t):return a+(b-a)*sat(t)
def soft(x,w=.004):return sat(.5+.5*x/w)
def line(x,w=.01,f=.003):return soft(w-abs(x),f)
def bump(x,w):return exp(-(x/w)**2)
def saw(x):return x-np.floor(x)-.5
def length(a,b):return sqrt(a*a+b*b)
def sample(a,x,y):
 x=np.clip(x,0,a.shape[1]-1.01);y=np.clip(y,0,a.shape[0]-1.01)
 j=x.astype(np.int32);i=y.astype(np.int32)
 return mix(mix(a[i,j],a[i,j+1],x-j),mix(a[i+1,j],a[i+1,j+1],x-j),y-i)
rand=np.random.default_rng(6947)
paper=rand.standard_normal((512,512)).astype(np.float32)
def noise(u,v,f=1,g=None,seed=1):
 x=(u*f+seed*81.6)%509;y=(v*(g if g else f)+seed*16.1)%509
 return sample(paper,x,y)
def bladegrain(u,v):
 t=v-.23*u+.025*noise(u,v,4,4,7)
 return 13*noise(u,t,5,12)+9*noise(u,t,16,51)+6*noise(u,t,44,125,2)+4*noise(u,t,51,4,4)

class Atlas:
 def __init__(s,src):
  s.src=src;s.r=[];s.data=np.zeros((512,512,3),np.uint8)+46
 def tile(s,x,y,w,h,*args):
  for a,b,c,d,name in s.r:
   assert x>=a+c+8 or a>=x+w+8 or y>=b+d+8 or b>=y+h+8,(args,name)
  s.r.append((x,y,w,h,args))
  if s.src is not None:
   v,u=np.mgrid[-4:h+4,-4:w+4].astype('f')
   p=Paint((u+.5)/w,(v+.5)/h,s.src,len(s.r))
   s.data[y-4:y+h+4,x-4:x+w+4]=p.make(*args)
  return lambda u,v:((x+u*w)/512,(y+v*h)/512)

class Paint:
 def __init__(s,u,v,src,seed):
  s.u=u;s.v=v;s.src=src;s.seed=seed;s.brown=0
  s.n=noise(u,v,7,9,seed)
  s.m=noise(u,v,26,35,seed+5)
  s.f=noise(u,v,71,128,seed+18)
  s.grit=noise(u,v,318,490,seed+79)
  s.wash=9*s.n+7*s.m+5*s.f+4*s.grit
  s.dry=0.44*s.m+.29*s.f+.24*s.grit+.27*s.n
 def make(s,name,*args):
  value=getattr(s,name)(s.u,s.v,*args)
  # Near neutral carbon, unbleached paper. Extra earth pigment only on rust and faded cloth.
  a=np.clip(value+2*s.grit,12,249)
  warm=mn(1,(a-10)/55)
  return np.clip(np.stack([a+warm*2+16*s.brown,a-1.4*s.brown,a-5*warm-17*s.brown],axis=-1),0,255).astype('B')
 def tap(s,x,y):return sample(s.src,x,y)
 def chalk(s,a,d,r=.04,strength=1,t=0):
  # fractured edge of a loaded dry brush
  j=s.dry
  amount=soft(r*(.87+.63*j)-d,r*.19)*sat(.92+.37*j+.24*sin(t*60))
  return mix(a,241+6*s.f,strength*amount)
 def steel_side(s,u,v,k):
  a=[54,220,222,44,49][k]+s.wash
  if k in (0,1):
   a=s.chalk(a,u,.22,1,v);a=s.chalk(a,1-u,.13,.85,v)
  else:a=s.chalk(a,1-v,.28,.84,u)
  return a
 def shadow(s,u,v):return 26+8*s.n+4*s.m
 def hole(s,u,v):return 26+s.wash*.5+74*bump(u-.72,.13)+s.f*4
 def cap(s,u,v,kind='dark'):
  d=length(u-.49,v-.54)+.023*s.m+.015*s.f
  return (124 if kind=='light' else 62)+s.wash-23*line(saw(d*9),.095,.09)+78*soft(d-.41,.025)
 def wood(s,u,v):
  # long splintered fibres and rubbed flats
  p=u+.014*noise(u,v,4,6,4)+.007*noise(u,v,16,8,7)+.002*s.f
  g=noise(p,v,13,4,9)
  return 12*g+11*noise(p,v,32,6,3)+6*noise(p,v,83,14,4)+6*noise(p,v,119,8,3)+s.wash*.42
 def handle(s,u,v,kind,lo,hi):
  y=mix(lo,hi,v)
  light=kind=='axe'
  ang=2*pi*u
  l=cos(ang-2.34)
  tone=(159 if light else 52)+(43 if light else 19)*l
  a=tone+s.wood(u,v)+13*soft(noise(u,v,12,6,34)-.6,.1)
  strand=abs(saw(u*2+.5)) * 2
  bark=s.tap(96+28*strand,529-176*v)
  a+=.73*(bark-57)
  a+=12*soft(noise(u+.02*s.n,v,12,7,11)+.3*s.dry-.71,.08)
  if light:
   a+=.79*(s.tap(501+33*strand,465-215*v)-170)
   a=mix(a,a*.31,soft(.27-v+s.dry*.036,.08)*.69)
   a=mix(a,28+s.wash,line(y-.330+.0006*s.f,.0032,.0006))
   a+=36*line(y-.325,.0012,.001)
  if kind in ('great','knife','board','axe'):
   a=mix(a,32+.6*s.wash,soft(.05-v+.007*s.dry,.014)*.55)
   a+=48*line(v-.033+.003*s.f,.005,.004)
  if kind=='great':
   for center in [.028,.084]:
    d=abs(y-center+.0006*s.dry)
    a*=1-.60*soft(.019-d,.005)
    band=72+28*l+s.wash+71*line(d-.009,.0016,.001)+19*bump(u-.27,.035)
    a=mix(a,band,soft(.0117-d,.0008))
    for x in [.185,.315,.685,.815]:
     a=s.rivet(a,(u-x)*.15,y-center,.0045)
  if kind=='knife':
   a*=1-.43*soft(y-.004,.003)
   for k,(h,b) in enumerate([(.008,0),(.013,.001),(.022,.007),(.03,-.011),(.043,.002),(.048,0),(.053,-.001)]):
    d=y-h-b*cos(ang+.73)+s.f*.00025
    a=mix(a,17,line(d,.003,.0005))
    a=mix(a,99+44*l+79*bump(d-.00068,.00074)+s.wash,line(d,.00165,.0004))
  if kind=='board':
   a*=1-.52*bump(y-.69,.054)
   for h in [.646,.715]:
    a=mix(a,33+s.wash+55*line(abs(y-h)-.009,.002),line(y-h,.011))
  if kind=='spool':
   a*=1-.58*soft(v-.885,.054)
   a+=30*line(v-.919,.006)
  # the two discontinuous catches of light rotate with the flat of the haft
  # Keep the bright scrub on the arrises, with gaps where the hand has blackened the wood.
  phase=dict(great=.015,board=.079,spool=.257,axe=.012,knife=.012)[kind]
  breaks=sat(.64+.32*sin(18*v+.71)+.4*noise(u,v,6,7,4)+.16*s.f)
  a=s.chalk(a,abs(saw(u+.5-phase)),.057,.94*breaks,v)
  a=s.chalk(a,abs(saw(u-phase)),.051,.97*sat(1.35-breaks),v+.2)
  if kind=='board':
   a+=21*soft(noise(u,v,8,6,19)-.55,.18)
   a=s.chalk(a,abs(saw(u-.551)),.042,.84,v+.2)
  if kind=='spool':
   a+=21*bump(abs(saw(u+.5)),.079)
  if kind=='axe':
   # A single dark, cut line. Keep the grain worn around the grip.
   a-=18*bump(v-.22,.16)
  if kind!='axe':a+=19*line(v-.027+.003*s.dry,.008,.005)
  return a*(1-.52*soft(v-.973,.025))
 def rivet(s,a,x,y,r):
  d=length(x,y)/r+.05*s.dry
  a=mix(a,21,soft(1.41-d,.20))
  a=mix(a,124+36*y/r-18*x/r+s.wash*.65,soft(1-d,.09))
  return mix(a,224,soft(.38-length(x/r+.29,y/r-.42),.18))
 def blade(s,u,v,k):
  y=.1+v*1.35;z=u*.17-.060
  g=bladegrain(u,v*2.4+2*k)
  a=59+g*.86+s.wash*.57
  a+=21*soft(noise(u-v*1.2,v,4,9,41+k)+s.dry*.35-.27,.15)
  a+=12*soft(noise(u,v-.09*u,11,23,24+k)-.77,.22)
  # Dark scale with broad broken diagonal marks left by the stone
  for x,h,w,t,b in [(.53,.77,.21,.082,41),(.30,.48,.26,.039,32),(.68,.18,.24,.075,51),(.21,.94,.27,.118,29),(.36,.26,.3,.145,-21)]:
   m=(u-x)/w;n=(v-h-k*.045-.083*(u-x))/t
   a+=b*sat(1.25-.8*m*m-.88*n*n+.19*s.dry)*sat(.78+g/69)
  a-=27*soft(.15-u+.039*s.dry,.018)
  a+=18*line(u-.097+.007*s.dry,.013,.012)
  cut=.699-.039*bump(y-.950,.026)+.017*s.dry+.010*sin(y*40)
  a=mix(a,199+.37*g+.6*s.wash+28*u-19*line(u-cut,.046,.009),soft(u-cut,.011))
  a=s.chalk(a,1-u,.078,1,v)
  a=s.chalk(a,u,.055,.96,v)
  a=s.chalk(a,1-v,.014,1,u)
  a*=1-.42*soft(.011-v+.004*s.dry,.002)
  for h in [.321,.817,1.311]:
   r=length(y-h,z+.030)+.00067*s.f
   a=mix(a,18+s.wash*.46,soft(.017-r,.0014))
   a=mix(a,142+111*(h-y)/.014+s.wash,soft(.014-r,.0017))
  damage=soft(1.1-((y-.95)/.021)**2-((u-1)/.104)**2+.21*s.f,.18)
  a=mix(a,102+21*s.dry,damage)
  return a
 def knife(s,u,v,k):
  y=.32*v+.06;z=(u-.5)*.09
  edge=.339+.041*u-y
  width=np.interp(y,[.06,.074,.099,.146,.195,.231,.266,.296,.325,.35,.38],[.045,.044,.04,.034,.0305,.030,.032,.034,.038,.042,.045])
  # interpolate the worn contours in the blade's diagonal top section
  left=np.interp(y,[.06,.074,.099,.146,.195,.231,.266,.306,.32,.339],[-.045,-.045,-.04,-.034,-.0315,-.031,-.032,-.0378,-.042,-.045])
  right=np.interp(y,[.06,.074,.099,.146,.195,.231,.266,.3265,.361,.38],[.045,.043,.04,.034,.0295,.029,.032,.0382,.042,.045])
  d=mn(right-z,z-left)
  gr=bladegrain(u,v+k*3)
  a=69+gr+14*s.n+23*noise(u-.6*v,v,6,3,8+k)
  a+=42*soft(u-.58+.22*s.n,.09)*bump(v-.56,.32)
  a*=1-.27*sat((.047-d)/.044)
  a+=38*soft(.006-d+.0017*s.dry,.001)
  t=(.266-v+.17*s.n+.072*s.m+.035*s.f+.023*s.grit)
  rust=soft(t,.024)*soft(d-.008,.002)*soft(.57-v,.12)
  s.brown=rust*(1.15+.34*s.f)
  a=mix(a,79+1.34*s.wash+21*noise(u,v,9,12,41)+43*line(t,.046,.019),rust)
  dcut=edge+.0034*s.dry
  a=mix(a,196+gr*.97+.84*s.wash+28*u-27*line(dcut-.037,.005,.002),soft(.041-dcut,.0016))
  a=s.chalk(a,d,.0035,.86,v)
  a=s.chalk(a,edge,.010,1,u)
  return a-32*soft(.018-v,.012)
 def axe(s,u,v,k):
  z=u*.19-.060;g=bladegrain(u+k,v*.66)
  a=51+g*.82+s.wash*.54
  a+=21*soft(noise(u,v-.49*u,6,12,68+k)+.47*s.dry-.30,.24)
  a+=30*soft(v-.71+s.dry*.17,.08)
  d=1-u+.008*s.dry
  a=mix(a,200+.65*g+19*v+9*s.f,soft(.126-d+.016*s.n,.006))
  a=s.chalk(a,1-u,.047,1,v)
  a=s.chalk(a,v,.041,.69,u)
  a=s.chalk(a,1-v,.089,1,u)
  # crossed cloth wound around the short poll, pinched with dark twine
  x=(z+.054)/.081
  f=s.tap((477+44*x if not k else 877-43*x),229-80*v)
  cloth=128+(.95*f-104)+.62*s.wash+22*(v-.75)
  cloth*=1-.39*bump(v,.09)
  for h,a0,b in [(.21,.20,.019),(.31,.24,.019),(.72,.095,.018)]:
   w=x-h+(.45-v)*a0+.011*s.dry
   cloth-=57*line(w,b,.012)
   cloth+=28*line(w-.036,.017,.012)
  for shift in [-.039,.036]:
   q=x-.21+.13*(.5-v)-shift+.006*s.dry
   cloth=mix(cloth,33,line(q,.054,.01))
   cloth=mix(cloth,115+32*sin(v*88+q*56)+s.wash,line(q,.034,.005))
  cloth=s.chalk(cloth,1-v,.102,.86,u)
  a=mix(a,cloth,soft(x+.012*s.dry,.013)*soft(1-x+.015*s.dry,.019))
  a*=1-.42*line(x-1.018,.037,.027)
  return a
 def overaxe(s,u,v):
  return mix(188+22*sin(u*68+v*1.4)+s.wash,118+118*soft(u-.86)+s.wash,soft(u-.45,.025))
 def underaxe(s,u,v):return .44*s.overaxe(u,v)
 def poll(s,u,v):return s.chalk(51+s.wash,1-v,.12)
 def rag(s,u,v):
  d=sin(12.56*u+3*v)
  a=141+s.wash+32*d+21*cos(u*26+v*6)-70*bump(v-.87,.12)
  a+=.34*s.wood(u,v)-46*line(d-.68,.084,.07)
  return s.chalk(a,abs(saw(u-.78)),.065,.68,v)
 def plank(s,u,v,k):
  # Three cracked, scrubbed boards beneath one worn strip of felt.
  z=v+.009*s.dry
  w=s.wood(v*1.36,u)
  grain=s.tap(966+211*u,141-28*v)
  a=182+.47*(grain-168)+.87*w+9*noise(u,v,5,7,18)
  a+=17*soft(v-.748,.01)-26*soft(.481-v,.01)
  a-=32*soft(mn(u,1-u)*-1+.034+.016*s.dry,.012)
  for j,p in enumerate([.472,.742]):
   t=v-p+.005*sin(11*u+j)+.0031*s.m+.0017*s.f
   a-=96*line(t,.008,.005)+22*line(t,.022,.014)
   a+=25*line(t-.013,.005,.003)
  for i,(x,y) in enumerate([(.09,.872),(.32,.387),(.88,.55),(.64,.68),(.91,.345)]):
   dx=u-x;dy=v-y+.009*s.m
   knot=length(dx,dy*.52)
   a-=79*line(knot-.014,.003,.004)*soft(.6+s.m,.44)+117*bump(knot,.0095)+65*line(dy+.17*dx,.004,.003)*bump(dx,.064)
  for sign in [1,-1]:
   x=(u if sign>0 else 1-u)
   for j in range(3):
    d=v-.29-.264*j+.044*sign+.005*s.m-.12*sign*x
    a-=113*line(d,.009,.005)*sat(1-x/(.08+j*.026))
  a=s.chalk(a,1-v,.067,1,u)
  a=s.chalk(a,mn(u,1-u),.023,.92,v)
  a-=53*line(z-.219,.032,.02)
  a-=17*line(saw((u+.13*v)*2.6),.12,.035)*sat(.6+.53*s.n)
  a+=18*noise(u,v,4,9,61)
  felt=55+1.16*s.wash+16*noise(u,v,9,4)+18*line(z-.171,.016,.01)
  felt-=26*line(z-.202,.009,.004)
  felt=s.chalk(felt,v,.035,.72,u)
  a=mix(a,felt,soft(.201-z,.007))
  for x in [.218,.5,.782]:
   if not k:a*=1-.55*bump(u-x,.045)*bump(v-.49,.196)
   else:
    for y in [.405,.613]:a=s.rivet(a,(u-x)*.84,(v-y)*.34,.009)
  return a
 def strut(s,u,v,k):
  a=69+s.wood(v,u)+20*cos(6*v)
  a+=47*line(saw(v*4),.073,.04)
  a=s.chalk(a,abs(saw(v*4+.5)),.122,.86,u)
  return a*(.57+.43*soft(mn(u,1-u)-.12,.062))
 def endgrain(s,u,v):
  a=mix(58,126+18*sin(64*v+11*u),soft(u-.2,.013))+s.wash
  a-=61*line(saw((u-.20)*3.69+.5),.055,.04)
  return s.chalk(a,1-v,.21,.76,u)
 def lip(s,u,v,k):return s.chalk((155 if k else 57)+s.wash,v,.26,.88,u)
 def disc(s,u,v,k):
  x=u-.5;y=v-.5
  d=length(x,y);ang=np.arctan2(y,x)
  t=cos(ang*2+1)
  a=(115 if k else 68)+s.wood(u-.33*v,v)+18*t
  a-=18*line(saw(14*d+.065*s.n+.06*s.m),.09,.067)
  a+=56*line(d-.472,.019,.009)
  a-=65*line(d-.427,.005,.005)
  for h in [.36,1.63,-.72,-2.62,2.91]:
   a-=79*soft(d-.32+.04*s.n,.08)*line(ang-h+.013*s.m,.019,.012)
  if k:
   a=mix(a,24,soft(.110-d,.005))
   a=mix(a,147+s.wash-43*line(x-.4*y,.01),soft(.091-d,.004))
   a+=62*line(d-.085,.006)
  else:a*=1-.75*bump(d,.187)
  return s.chalk(a,.50-d,.014,.89,ang)
 def flange(s,u,v,k):return (67 if k==0 else 45)+s.wash+35*line(v-.5,.27,.11)
 def rim(s,u,v,k):
  a=62+s.wood(v*.4,u)+21*cos(u*6.28-.75)
  a+=32*line(v-.19,.076,.031)
  a-=48*line(saw(13*u+.045*s.f+.09*v),.041,.039)
  a+=.95*(s.tap(40+120*abs(saw(u*3))*2,598-12*v)-76)
  return s.chalk(a,1-v,.26,.94,u)
 def rope(s,x,y):
  # two pitched lobes to every twist, dark undercut below each course
  b=saw(y)
  p=x-.47*b+.047*s.m+.032*s.f+.021*s.grit
  f=saw(p)
  a=165+29*cos(b*5.7-1.02)+19*cos(f*6.28-.25)
  a-=54*soft(abs(f)-.364,.129)+77*soft(abs(b)-.38,.071)
  a+=19*line(f-.22,.062,.043)+s.wash*.58
  return a
 def hemp(s,u,v):
  # Broken courses of soft hemp. Flatten the upper crown, knotty fibres just under it.
  t=abs(saw(u*2+.12))*2
  spread=v*8+.037*s.m+.067*sin(u*12.566)
  fib=s.tap(46+111*t,713-105*v+9*(t-.5)**2)
  a=s.rope(u*29+.37*np.floor(spread)+.095*s.n,spread)
  a=.65*a+.52*fib-9+9*s.n+4*s.f
  a-=14*line(saw(spread+.5),.06,.041)
  a+=23*cos(6.28*u-1.8)-21*cos(12.56*u+1.2)
  a*=1-.56*bump(1-v,.061)-.22*bump(v,.046)
  return s.chalk(a,abs(saw(u+.48)),.035,.56,v)
 def end(s,u,v):
  a=s.rope(v*13,u*2.0)*(.86+.22*cos(u*6.28))+9*s.n
  rag=151+s.wood(u*1.7,v)+47*sin(u*38+v*9+.41*s.m)-19*s.n
  rag-=74*soft(v-.93+.08*s.n,.041)
  return mix(a,rag,soft(v-.809+.041*s.dry,.024))
 def quilt(s,u,v,k):
  # UV projection of the embroidery study, with allowances for the roll of the edge
  x=(2*u-1);y=(2*v-1);d=length(.25*x,.28*y)
  f=1+.158*bump(d,.168)
  tx=x*f;ty=y*f
  X=(1388 if k else 997)+tx*(126+7*abs(y))
  Y=785-ty*156
  # Allow space between the flowers and the turning seam.
  Y-=6*soft(y-.56,.12)
  X+=4*x*soft(abs(y)-.55,.1)
  a=s.tap(X,Y)
  # pick out the families of warmth in the patches
  patch=soft(sin(2*pi*u*2+.23)*sin(v*4*pi-.31)+.061*s.n,.19)
  s.brown=(.24+patch*.48)*sat((a-33)/93)
  a=(a-122)*1.16+138+5*s.n+3.4*s.m-9*patch
  a+=9*y-4*x
  a-=15*line(mx(abs(x),abs(y))-.984,.036,.022)
  a-=8*soft(abs(y)-.91,.052)
  if not k:
   a*=1-.29*line(d-.111+.0018*s.m,.008,.004)
  # Small differences in the four hands, pale worn thread against shadow
  for i,(cx,cy) in enumerate([(-.76,.78),(.79,.81),(-.76,-.72),(.74,-.70)]):
   l=length(x-cx,y-cy)
   a+=23*soft(a-164,14)*soft(.214-l,.045)
   if i in (0,3):
    t=np.arctan2(y-cy,x-cx)
    a+=32*line(l-.08,.009,.004)*line(sin(6*t),.28,.2)
  # outside selvedge, no specular streak along seams
  a=s.chalk(a,1-y,.075,.98,u)
  a=s.chalk(a,1+x,.053,.79,v)
  a=s.chalk(a,1-x,.047,.72,v+.2)
  if k:
   # Two compressed, whipstitched channels where the rope rises off the back.
   for q in [0,.54]:
    for r in [-.425,.425]:
     xx=x-q;yy=y-r
     rr=length(xx,yy)+.007*s.f
     a*=1-.61*bump(rr,.164)
     a=mix(a,44+s.wash,soft(.118-rr,.011))
     a+=93*line(rr-.114,.014,.007)*soft(sin(11*np.arctan2(yy,xx)),.27)
  else:
   # The corners are repaired by different hands. A ring of knots, two
   # extra leaves, a single loop of running stitch, and a spray of buds.
   for h,(cx,cy) in enumerate([(-.774,.806),(.802,.826),(-.745,-.754),(.825,-.758)]):
    xx=x-cx;yy=(y-cy)*1.07
    angle=np.arctan2(yy,xx);r=length(xx,yy)
    if h==0:
     stitch=line(r-.111,.013,.007)*soft(cos(9*angle)-.18,.44)
    if h==1:
     stitch=bump(yy+.155-.74*xx,.013)*bump(xx+.042,.054)+bump(yy+.177+.84*xx,.011)*bump(xx-.059,.044)
    if h==2:
     stitch=line(r-.116,.008,.007)*soft(cos(13*angle)+.11,.31)*soft(yy+.036,.01)
    if h==3:
     stitch=0
     for dx,dy in [(-.072,.097),(-.118,.065),(-.124,.013)]:
      stitch+=soft(.017-length(xx-dx,yy-dy),.009)
    a=mix(a,231+s.wash*.5,stitch)
  return a
 def fold(s,u,v,j):
  t=v+.034*noise(u,v,5,4,3+j)+.015*s.m
  if j in (1,3):
   # open layers at the right, a soft folded spine on the left
   a=s.tap(1160+67*np.clip(t,.105,.87),929-u*286)
   a=.59*a+44+16*cos(8*pi*t)+.32*s.wash
   if j==1:a-=35*line(saw(4*t+.54),.094,.071)
  else:
   a=126+11*s.n+7*s.f+10*cos(t*19)-52*line(t-.47,.048,.033)
   a*=.68 if j==0 else 1.18
  for h in [.075,.925]:
   d=u-h+.025*sin(pi*(v+.24))*(1 if h<.5 else -1)+.005*s.dry
   a*=1-.58*line(d,.04,.019)
   a=mix(a,s.rope(7*v,19*d+.5)*.75,line(d,.017,.005))
  if j==2:a=s.chalk(a,v,.144,.86,u)
  if j==1:
   # The returning edges of the eight layers lie in four nested pairs.
   # Alternate narrow nips with deeper, broadly washed clefts.
   warp=v+.021*noise(u,v,5,4,16)+.007*s.m+.049*sin(11*u+v*4)*sin(pi*v)
   fold=saw(warp*4+.5)
   cloth=129+30*cos(fold*6.28+2.87)+s.wash
   cloth-=64*line(fold,.125,.066)
   cloth-=19*line(abs(fold)-.46,.031,.039)
   cloth+=14*line(fold-.29,.088,.079)
   mask=soft(u-.108,.018)*soft(.914-u,.028)
   a=mix(a,.76*cloth+.24*a,mask)
   a-=26*line(warp-.50,.037,.023)
   a+=24*line(warp-.31,.058,.021)
  a=s.chalk(a,1-v,.093,.53,u+.2)
  s.brown=.37
  return a
 def strap(s,u,v,k):
  p=v*4
  s.brown=.55
  a=s.rope(u*17+.21*s.m,p+.5)*(.34+.45*bump(u-.5,.36))+.77*s.wash
  a-=32*line(saw(p+.5),.12,.089)
  a+=20*soft(u-.07,.04)*soft(.93-u,.04)
  a+=36*line(saw(p+.36),.099,.087)*sat(.5+.47*s.n)
  a*=1-.51*soft(.067-mn(u,1-u),.019)
  return a

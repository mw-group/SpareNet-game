"""Author the atlas in sRGB. Run with the workspace's python3 + numpy and Pillow."""
from layout import *
import math, random, json
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from numpy import pi,sin,cos,sqrt,exp,abs,minimum as mn,maximum as mx
rng=np.random.default_rng(431)
random.seed(431)
atlas=Image.new('RGB',(N,N),(115,62,47))
def C(col):
 if isinstance(col,str):return np.array(bytes_to_tuple(col),np.float32)
 return np.asarray(col,dtype=np.float32)
def bytes_to_tuple(h):return tuple(bytes.fromhex(h))
def sat(a):return np.clip(a,0,1)
def mix(a,b,t):return C(a)+(C(b)-C(a))*sat(t)[...,None]
def add(a,t,tint=(1,1,1)):return C(a)+np.asarray(t)[...,None]*C(tint)
def spot(a):return exp(-a*a)
def sm(x): x=sat(x);return (3-2*x)*x*x
def edge(a,b=.003):return sm(.5-a/(2*b))
def line(a,b,e=.002):return edge(abs(a)-b,e)
def grid(w,h):
 y,x=np.mgrid[:h,:w].astype('f')
 return x/(w-1),y/(h-1)
def start(k):return grid(*panels[k][2:])
def noise(x,sx=1,sy=None):
 h,w=x.shape
 if sy is None:sy=sx
 a=rng.standard_normal((max(2,round(h/sy)),max(2,round(w/sx))),dtype=np.float32)
 return np.array(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def store(k,a):
 x,y,w,h=panels[k]
 assert a.shape==(h,w,3),(k,a.shape,(h,w))
 p=np.clip(a+.5,0,255).astype('uint8')
 atlas.paste(Image.fromarray(np.pad(p,((6,6),(6,6),(0,0)),mode='edge')),(x-6,y-6))
def gradient(x,stops):
 a=np.broadcast_to(C(stops[0][1]),x.shape+(3,))
 for (l,_),(r,c) in zip(stops,stops[1:]):
  a=mix(a,c,(x-l)/(r-l))
 return a
def lumber(x,y,seed):
 # long, slightly wavy figure, knots, scratches, fine open pores
 w=x+.017*noise(x,14,130)+.007*noise(x,8,46)+.035*sin(6*x+2*y+seed)+.007*cos(17*y+seed)
 value=2*noise(x,2,16)+1.1*noise(x,1,3)+3*noise(x,12,65)+noise(x)
 for i in range(4):
  px,py=random.uniform(.03,.97),random.uniform(i*3.3+.22,i*3.3+3.08)
  dx=x-px;dy=y-py
  r2=(dx/.17)**2+(dy/.21)**2
  w-=dx*(.77*exp(-r2)+.35*exp(-r2*.2))
  k=sqrt((dx*1.6)**2+(dy*1.22+.14*dx)**2)
  value+=(-25*spot(k/.053)-12*spot((k-.067)/.01)+11*spot((k-.083)/.015)-9*spot((k-.105)/.014))*sat(.84-dx*3)
 for j in range(9):
  a=(y-j*1.5)*1.54
  g=(w-.5-.39*sin(seed+j*7))*sin(j*47+seed)+.43
  f=g*1.6+a*a*.165+.06*sin(3*a+seed)
  value+=sat(1.3-abs(a)*.53)*sat(.9-abs(f-.68))*(6*cos(32*f)+5*sin(18*f)-16*spot(sin(19*f)/.26))
 phase=w*43+sin(w*26+seed)+.43*sin(12*w+y*3)
 value+=3.0*sin(phase)+2.4*sin(2.53*phase)+2*sin(w*25)-6*spot(sin(1.22*phase)/.28)*sat(.5+.5*noise(x,7,70))
 for i in range(16):
  p=random.random();q=random.uniform(.1,13.1)
  value+=(-10 if i%3 else 14)*spot((w-p)/.018)*spot((y-q)/random.uniform(.05,.48))
 return value
def cast(x,y,dx,dy):
 # analytic contact falloff and soft projected geometry shadows
 W,H=panels['deck'][2:]
 data=json.load(open('tmp/projection.json'))
 masks=[Image.new('L',(W,H)) for i in range(4)]
 ds=[ImageDraw.Draw(m) for m in masks]
 for face in data:
  z=sum(v[2] for v in face)/len(face)
  if z<=.001:continue
  layer=0 if z<.13 else 1 if z<.56 else 2 if z<1.25 else 3
  ds[layer].polygon([((a+dx*c-X0)*W/(X1-X0),(b+dy*c+Y)*H/(2*Y)) for a,b,c in face],fill=255)
 shadow=np.zeros_like(x);blur=np.zeros_like(x)
 for i,m in enumerate(masks):
  shadow=mx(shadow,np.asarray(m.filter(ImageFilter.GaussianBlur([1.25,2.55,3.25,5.3][i])),dtype='f')/255)
  blur=mx(blur,np.asarray(m.filter(ImageFilter.GaussianBlur([6,10,12,16][i])),dtype='f')/255)
 contact=np.zeros_like(x); ambient=np.zeros_like(x)
 for s in [-1,1]:
  for j in poles:
   r=mx(abs(x-2.75*s),abs(y-j))-.162
   contact+=.94*exp(-mx(0,r)*42)+.4*exp(-mx(0,r)*11)
   ambient+=.4*spot((x-2.75*s)/.25)*spot((y-j)/.29)
  for j in range(-8,9):
   r=(x-s*3.4)**2+(y-.8*j)**2
   contact+=1.1*exp(-r/.0034)+.48*exp(-r/.014)
  for i in [1.30,1.75,2.15,-1.70]:
   r=sqrt((x-s*i)**2+(y+s*(5.7 if i>0 else 5.5))**2)
   r0=.115 if i>0 else .252
   contact+=1.15*exp(-mx(r-r0,0)*25)
   ambient+=.79*spot(r/(r0+.14))
 return sat(shadow*.79+blur*.21),sat(contact*.8),sat(ambient)
def deck():
 u,v=start('deck')
 x=X0+(X1-X0)*u;y=(v-.5)*2*Y
 w,h=panels['deck'][2:]
 img=np.zeros((h,w,3),'f')
 for j in range(23):
  a=round(j*w/23);b=round((j+1)*w/23)
  U,V=grid(b-a,h)
  p=(y[:,a:b]+6.6)
  joints=(p-j%3*1.1)%3.3
  dx=mn(U,1-U)*.3;dy=mn(mn(joints,3.3-joints),6.6-abs(p-6.6))
  d=mn(dx,dy)
  val=1.17*lumber(U,p,j*2.4)
  val+=rng.uniform(-7,6)
  tint=noise(U,20,300)*2.4
  for g in range(-1,4):
   sect=(np.floor((p-j%3*1.1)/3.3)==g)
   val+=sect*rng.uniform(-8,8)
   tint+=sect*rng.uniform(-4,4)
  c=add('efb06c',val,(.77,1,1.05))
  c=add(c,tint,(-.3,.28,1.3))
  # slivers of sunlight in the chamfer; darker near the board ends
  val=-14*exp(-d*60)-10*exp(-dy*42)
  val+=spot((d-.008)/.004)*(12+35*mx(sat(1-U*7),sat(1-joints*60))+5*noise(U,5,22))
  val+=6*spot((dx-.018)/.008)
  c=add(c,val,(1,1,.82))
  c=mix(c,'7c3d2b',sat(.80-d*176+noise(U,3,17)*.04))
  # round joinery plugs and fine checks
  for rail in (.21,.79):
   dist=sqrt(((U-rail)*.3)**2+(dy-.038)**2)
   c=add(c,-37*spot((dist-.008)/.003)-14*spot(dist/.008)+18*spot((dist-.012)/.003))
  c+=((noise(U,2,14)*3)*exp(-dy*18))[...,None]
  img[:,a:b]=c
 shadow,ao,near=cast(x,y,.746,.52)
 glow=spot((x+.75-.27*y)/2.35)*(.52+.5*spot((y-.7)/4.5))+.12*noise(x,240)
 sun=spot((x+1.42-.38*y)/.65)+.55*spot((x+1.09-.36*y)/.21)+.87*spot((x-1.61-.33*y)/.73)
 # sheen trails break over the wood fibres
 gloss=spot((y-.37*x+1.54+.13*noise(x,120,62))/.46)
 glint=mx(0,noise(x,2.3,29)+noise(x,1.2,18)-1.48)
 shine=sat(sun*.56+glow*.44+.72*gloss)
 img=add(img,glow*14+sun*10+noise(x,86)*2+gloss*8+shine*glint*9,(.72,1,1.39))
 img=add(img,(noise(x,16,116)+noise(x,7,22))*.65,(1,1,.6))
 # warm reflection and cooler skylight in the shade
 shade=sat(.43*spot((abs(x)-3.36)/.66)+.16*(abs(y)/6.6)**5+.32*near)
 img=mix(img,img*[.68,.53,.63]+[6,1,10],shade)
 img=mix(img,img*[.62,.56,.69]+[9,2,14],shadow*.91)
 img=mix(img,img*[.40,.27,.32]+[9,4,9],ao)
 store('deck',img)
def bath(x,y):
 # brush-shaped rising steam and hot spring basin
 X=x-.5;Y=y-.49
 w=(Y+.056)/.293
 m=0*x
 for i in [-1,0,1]:
  a=w+.14*abs(i)
  q=X-i*.118+.022*sin((a-.5)*7)
  m=mx(m,edge(abs(q)-.028*sat(sin(pi*sat(a)))**.72+.001,.003)*edge(-a)*edge(a-1))
 r=sqrt((X/.254)**2+((Y+.078)/.108)**2)
 bowl=edge(r-1)*edge(.70-r-.15*sat(-(Y+.08)*14))*edge((Y+.08)-(.036+.32*abs(X)))*sat((abs(X)-.119)*22+sat(-Y*32-2.6))
 return mx(m,mx(bowl,line(r-.8,.19)*edge(Y+.075)))
def crest(x,y):
 X=x-.5;Y=y-.51
 return mx(edge(sqrt(X*X+Y*Y)-.128),edge(sqrt((abs(X)-.172)**2+(abs(Y)-.134)**2)-.052))
def wave(x,y,r,shift=0):
 a=0*x
 for j in range(3,-1,-1):
  X=(x+shift+j*r*.5)%r-r*.5;Y=y-(j*.23*r+.048)
  d=sqrt(X*X+(Y*1.07)**2)
  a*=1-edge(d-.56*r)*edge(-Y)
  for k in (.55,.395,.236):
   a=mx(a,line(d-k*r,.035*r)*edge(-Y))
 return a
def orb(x,y,r):
 d=sqrt(x*x+y*y)
 return mx(edge(d-r),line(sin(5*np.arctan2(y,x)),.14)*line(d-1.47*r,.19*r,.004))
def fuji(x,y,ink,gold):
 # Fuji bathhouse mural, small gliding swifts, cloudbars
 X=x-.47
 a=.676-mx(0,abs(X)-.067)*.92+.006*sin(34*x)+.016*sin(16*x)-.016*spot((x-.47)/.05)
 peak=edge(y-a)*edge(.307-y)*edge(abs(X)-.378)
 snow=edge(.583-y+.025*sin(78*x)+.028*sin(30*x))*peak
 sun=edge(sqrt((x-.667)**2+(y-.671)**2)-.108)
 c=mix(ink,gold,sun)
 c=mix(c,'34548c',peak)
 c=mix(c,'fff9e1',snow)
 for i in range(4):
  X=x-.46-(.68+1.31*abs(.6-y))*(y-.68)*((i-2)*.42)
  c=mix(c,'6b91ba',.76*edge(.34-y)*edge(y-.59)*peak*edge(abs(X)-.036*sat((.56-y)*5)))
 for p,q,w in [(.29,.414,.173),(.244,.447,.09),(.66,.365,.24),(.78,.398,.071),(.53,.316,.28)]:
  c=mix(c,'fff8dc',edge(sqrt(mx(abs(x-p)-w,0)**2+(y-q)**2)-.016))
 for p,q,s in [(.27,.68,1),(.372,.75,.66)]:
  X=abs(x-p)/s;Y=(y-q)/s
  c=mix(c,'fff9ed',edge(abs(Y-2*X+16*X*X)-.013+X*.16)*edge(X-.071,.004))
 return c
def fabrics():
 for n in range(9):
  u,v=start('t'+str(n))
  x=u+.006*sin(21*u+2*v)*sin(pi*u);y=v+.009*sin(13*x+5*v)*sin(pi*v)
  base=['fff3dd','649ee0','fff6e6','8dc4ea','254489','f28575','fff2dc','2e559c','ffac91'][n]
  blue='396dab';gold='ffb32a';milk='fff9e9';navy='294687'
  c=mix(base,base,x)
  if n in (0,6):
   c=mix(c,blue,line(y-.119,.024)+line(y-.18,.009))
   c=mix(c,'9bbddd',line(y-.085,.005))
   if n==6:c=mix(c,blue,bath((x-.5)*1.55+.5,(y-.535)*1.55+.48))
  if n in (1,5,8):
   if n==8:c=mix(c,gold,edge(sqrt((x-.58)**2+(y-.494)**2)-.174))
   c=mix(c,navy if n==1 else 'cf4d52',.42*edge(y-.36+.05*cos(18*x)))
   c=mix(c,milk,wave(x,y,.403,.1))
   for p,q,r in [(.27,.607,.028),(.31,.696,.015),(.69,.585,.018),(.635,.625,.011)]:
    c=mix(c,milk,edge(sqrt((x-p)**2+(y-q)**2)-r))
  if n==2:
   c=mix(c,'ffac28',orb(x-.5,(y-.53)*1.07,.14))
   c=mix(c,'f28b2e',edge(sqrt((x-.5)**2+(y-.523)**2)-.135)*sat(2.9-y*5))
   c=mix(c,blue,line(y-.115,.014)+line(y-.165,.01))
  if n==3:
   c=fuji(x,y,c,'ff804d')
   c=mix(c,navy,line(y-.153,.02)+line(y-.104,.007))
  if n in (4,7):
   c=mix(c,milk,bath(x,(y-.5)*1.03+.47) if n==4 else crest(x,y))
   c=mix(c,'a7c7fd',.4*wave(x,y+.16,.274)*edge(y-.25))
   c=mix(c,gold,line(y-.086,.009))
  # painted terry weave, sunlit creases, darker tucked areas, piped hem
  k=1 if n%2 else -1
  b=(.02+v*.4)*(u-.5)+.012*sin(v*5+n)
  f=u+b
  val=-10*spot((v-.88)/.04)+14*spot((v-.977)/.028)
  val+=-16*spot((v-.04)/.08)-11*spot((u-.97)/.093)+4*(v-.5)
  for j,(p,w,h) in enumerate([(.054,.028,29),(.224,.052,23),(.586,.058,18),(.824,.032,31),(.975,.024,26)]):
   q=(u-p+.052*sin(3*v+n+j)*(1-v)+.075*(p-.5)*(1-v)+.02*cos(v*3+j)) /w
   val+=(-h*spot(q)+h*.62*spot(q-1.45*k))*((.54+.46*v**2) if j%2 else (.44+.56*(1-v)**2))
   val+=(-h*.53*spot(q*.64+2*v-1))*sat((v-.6)*3)
  val+=6*sin(f*18+v*3+n)+3*sin(f*32+4*v)
  d=mn(mn(u,1-u),v*.85)
  val+=-24*spot((d-.027)/.004)+13*spot((d-.019)/.006)-22*spot(d/.011)
  val+=9*line(d-.036,.002)*sat(.5+sin(335*(u+v)))
  val+=noise(x,3)*1.2+noise(x)*2.4+1.2*sin(680*u)*cos(695*v)
  c=add(c,val,(.99,.97,.9))
  c=mix(c,'613962',.16*sat(-val/50)+.065*spot((v-.05)/.22))
  c=mix(c,'fff1c9',sat(val/32)*.19)
  store('t'+str(n),c)
def grain(x,y):
 p=x+.011*noise(x,12,86)+.004*noise(x,3,33)
 return 3*noise(x,3,56)+3*noise(x,1,14)+noise(x)*2+4*sin(70*p)+4*sin(115*p+sin(165*p))-7*spot(sin(52*p)/.18)
def gold(u,v):
 img=gradient(v,[(0,'5b2c32'),(.07,'aa521d'),(.2,'ee9424'),(.36,'f8b440'),(.56,'ffec8d'),(.67,'f6b332'),(.86,'bd6019'),(.945,'ffdb69'),(1,'fff4ac')])
 return add(img,15*sin(25*u)+18*cos(38*u)+9*noise(u,3,9))
def peg(c,x,y,r):
 u=x/r;v=y/r
 d=sqrt(u*u+v*v)
 c=mix(c,'522432',edge(d-1.32,.08))
 a=gradient(v-.26*u,[(-1,'732e1e'),(-.57,'d77921'),(.24,'ffc346'),(.75,'fff3a2'),(1,'c87915')])
 a=add(a,60*spot((u+.27)/.34)*spot((v-.33)/.32))
 return mix(c,a,edge(d-1,.08))
def linear_parts():
 # chamfered timbers unrolled, first face illuminated
 stops=[(0,'d68146'),(.026,'ffbc70'),(.047,'dc8142'),(.205,'bd5730'),(.226,'f79247'),(.261,'904526'),(.46,'753122'),(.49,'bd5b2d'),(.515,'914321'),(.71,'642d24'),(.74,'ab5331'),(.766,'8c3925'),(.955,'b4532e'),(.985,'d47643'),(1,'d68146')]
 for k in ['wood','rail','cross','trim']:
  x,y=start(k);d=mn(y,1-y)
  a=gradient(x,stops)
  a=add(a,grain(x,y)-11*cos(y*8)+4*noise(x,11,62))
  for u in [.024,.227,.488,.74,.985]:
   a=add(a,19*spot((x-u)/.009)*sat(noise(x,9,34)+.53))
  if k=='rail':
   # v=0 and 1 centred over mortises
   a=add(a,-38*spot(d/.068)*sat(x*4-.4))
   a=mix(a,gold(y,x),edge(abs(y-.036)-.024,.004)*.95)
   for u in [.35,.86]:
    a=peg(a,x-u,(y-.036)*3.35,.039)
  if k in ('wood','cross'):
   band=mn(abs(y-.077)-.045,abs(y-.928)-.044) if k=='wood' else mn(d-.139,abs(y-.5)-.09)
   a=add(a,-37*spot(band/.024))
   a=add(a,-24*spot(d/.06))
   if k=='wood':
    # lashed upper collar
    w=(y-.884)/.09
    wrap=(w*4+.6*x)%1
    a=mix(a,gradient(wrap,[(0,'692c22'),(.25,'b4652d'),(.57,'f3b65d'),(.75,'ffdd81'),(1,'97482a')]),line(y-.929,.044,.0018))
    a=mix(a,gold(x,(y-.032)/.09),edge(abs(y-.077)-.045))
    for u in [.12,.365,.61,.86]:
     a=peg(a,x-u,(y-.079)*5.8,.037)
   else:
    a=mix(a,gold(y,x),edge(band))
    a=add(a,-47*spot((d-.105)/.007)+29*spot((d-.096)/.008))
  if k=='trim':
   a=add(a,-19*spot(d/.065)+7*y)
   a=add(a,-18*spot((y-.03)/.11)-14*spot((y-.965)/.085)+4*spot((x-.135)/.067))
  store(k,a)
 x,y=start('rope')
 w=(y*21+x*1.5)%1
 store('rope',add(gradient(w,[(0,'9d582d'),(.27,'e7a859'),(.61,'ffe3a0'),(1,'c9783c')]),23*sin(2*pi*x)+noise(x)*4))
 x,y=start('brass')
 a=gold(x,y);a=peg(a,x-.5,y-.5,.24)
 store('brass',a)
 x,y=start('cap')
 store('cap',add('553339',10*noise(x,4)))
 x,y=start('rock')
 a=gradient(x,[(0,'be9987'),(.24,'d7b79b'),(.255,'8e6d69'),(.5,'9d8383'),(.525,'8c6e75'),(.74,'775858'),(.77,'b38874'),(1,'c5a187')])
 a=add(a,6*noise(x,6)+6*noise(x)+5*noise(x,13)+14*y-46*spot(y/.18)+22*spot((y-.92)/.073))
 store('rock',a)
 x,y=start('foot')
 r=mx(abs(x-.5),abs(y-.5))
 a=add('e2c3a3',5*noise(x)+6*noise(x,5)+4*noise(x,16)-58*spot(r/.215)-45*spot(r/.146)+19*spot((r-.42)/.05)-12*spot((r-.495)/.033))
 store('foot',a)
 x,y=start('fascia')
 p=(x*8)%1
 r=sqrt((p-.46)**2+(y+1.26)**2*.22)
 a=add('ad5a31',10*sin(83*r+noise(x,4)*.7)+8*noise(x,2,6)+noise(x)*3+18*y-18*cos(y*3))
 a=add(a,-59*spot(mn(p,1-p)/.036)+32*spot((p-.055)/.022)+23*spot((y-.89)/.029))
 store('fascia',a)
 x,y=start('band')
 store('band',add('9d4929',grain(y,x)+37*y+59*spot((y-.8)/.12)-24*spot(y/.07)))
 x,y=start('hems')
 # neutral pale selvedge and cool shadow for bottom folds
 store('hems',gradient(y,[(0,'634150'),(.23,'957681'),(.3,'cda699'),(.51,'ffe7c2'),(.8,'fff7df'),(1,'b0c4dd')]))
def tiles():
 u,v=start('tile')
 # one pan across, incl. two flanks of a ridge tile
 c=gradient(u,[(0,'354367'),(.045,'2a314f'),(.088,'53698d'),(.13,'617aa3'),(.22,'6d88ad'),(.36,'829fc7'),(.48,'7596b9'),(.64,'7591b4'),(.79,'657da1'),(.908,'465b87'),(.951,'202d50'),(1,'354367')])
 t=abs(u-.5)
 y=(6*v-.065*t*t+.013*sin(5*u))%1
 c=add(c,noise(u,9,35)*3.7+noise(u,2,10)*2.6+noise(u)*1.65+10*sin(v*30+1)+6*noise(u,27,90))
 c=add(c,-57*spot((y-.031)/.066)-22*spot(y/.22)+26*spot((y-.92)/.034)-33*spot((y-1)/.029))
 c=add(c,33*spot((u-.326)/.037)*sat(.65+noise(u,14,69))*(.23+spot((y-.8)/.27)),(1,.89,.66))
 c=add(c,27*spot((y-.863)/.026)*spot((u-.34)/.08))
 c=add(c,-27*spot(v/.22)+9)
 c=mix(c,'ffe8c5',.38*spot((u-.375)/.053)*spot((y-.895)/.047))
 c=add(c,25*spot((u-.96)/.055)-13*spot((u-.829)/.08))
 c=mix(c,'313761',.22*spot(v/.203))
 c=mix(c,'ffdbac',.47*spot((u-.14)/.051)*spot((y-.86)/.035))
 store('tile',c)
 u,v=start('medal')
 x=(u-.5)*2;y=v-.51
 r=sqrt(x**2+y**2);t=np.arctan2(x,y)
 f=mn(abs(r-.416),mn(abs(r-.094),abs(r-.229-.053*cos(5*t))))
 c=gradient(r,[(0,'667fab'),(.37,'465c84'),(.43,'405274'),(.47,'7390ad'),(.63,'2a3657'),(1,'485e85')])
 c=add(c,15*y+noise(x)*3-39*spot(f/.027)+32*spot((f-.042)/.018))
 store('medal',c)
def garden():
 x,y=start('bucket')
 p=(x*16)%1
 # rolled lip and two bands of hammered brass
 a=gradient(y,[(0,'7a3221'),(.05,'aa4924'),(.15,'bc622b'),(.4,'dc8642'),(.6,'ec9e4d'),(.71,'cd7132'),(.76,'fcc669'),(.82,'ffe29a'),(.85,'a64e28'),(1,'3c1d26')])
 a=add(a,grain(x,y)+noise(x,11,69)*5+9*sin(2*pi*7*x)-42*spot(p/.078)+21*spot((p-.12)/.061))
 for q in [.184,.614]:
  d=(y-q)/.089
  a=add(a,-57*spot((d+.43)/.25))
  a=mix(a,gold(x,d+.5),line(d,.5,.035))
  a=peg(a,(((x*8)%1)-.5)*5.33,d,.166)
 a=add(a,(-24+39*cos(2*pi*(x-.21))+17*spot((x-.27)/.028))*(.68+.38*cos(pi*y)))
 a=add(a,-26*spot((y-.701)/.042)-20*spot(y/.072)+16*spot((y-.789)/.021))
 store('bucket',a)
 x,y=start('clay')
 a=gradient(y,[(0,'5f2c32'),(.066,'9f4830'),(.19,'b5512f'),(.446,'e67842'),(.51,'9d3625'),(.54,'7b2e23'),(.566,'d14f29'),(.69,'ff9850'),(.73,'ffbe6c'),(.8,'f38c4f'),(.87,'9b3929'),(1,'492533')])
 a=add(a,noise(x,3,3)*3+noise(x)*2+noise(x,7,1)*2)
 a=mix(a,'ffc782',.83*(line(y-.62,.01)+line(y-.192,.01)+line(y-.236,.005)))
 a=mix(a,'ffde9d',.87*crest((x*6)%1,(y-.39)*1.94+.5))
 a=add(a,29*cos(2*pi*(x-.248))-13-37*spot((y-.86)/.184)+31*spot((x-.328)/.037)*spot((y-.66)/.037))
 store('clay',a)
 x,y=start('soil')
 store('soil',add('46232a',noise(x,4)*5+noise(x)*3-27*spot(sqrt((x-.5)**2+(y-.5)**2)/.31)))
 for k in ['leaf','leaf2','green','shade']:
  x,y=start(k)
  u=x+.044*sin(9*y)*sin(pi*x)
  a=gradient(y,[(0,'16333a'),(.29,'18604a'),(.54,'4f933f'),(.79,'89bd41'),(1,'d6df60')])
  f=abs(u-.5)
  a=add(a,-34*sm((u-.47)*21)+19*spot((u-.39)/.17)+32*spot(f/.018)-20*spot((f-.029)/.013)+5*noise(x,8))
  a=add(a,19*spot(sin((y-.56*f+f*f*.34)*21)/.26)+18*spot((y-.66)/.22))
  if k=='leaf2':a=add(a,-12,(2,.62,-.63))
  if k=='shade':a=add(a,-21)
  store(k,a)
 for j,color in enumerate(['ff783f','ff6891','ffcb32']):
  x,y=start('flower'+str(j))
  X=x-.5;Y=y-.5
  r=sqrt(X**2+Y**2);t=np.arctan2(X,Y)
  m=cos(5*t)
  a=gradient(r,[(0,'ffe694'),(.11,'ff9a25'),(.124,'a43524'),(.21,['de3c21','d82458','ff8b18'][j]),(.365,color),(.46,['ffb470','ffb2bb','ffec69'][j]),(.52,'fff4a1')])
  a=add(a,(-24*spot((m+1)/.34)+14*sin(20*t+sin(t*4))*spot((r-.25)/.12)+10*m)*edge(.135-r)+9*sin(t)*r+noise(x)*1.7)
  for i in range(8):
   a=add(a,65*spot((X-.086*sin(i*pi/4))/.021)*spot((Y-.086*cos(i*pi/4))/.021))
  store('flower'+str(j),a)
 for j,color in enumerate(['fff4df','7fbaf5','ff957d']):
  x,y=start('roll'+str(j))
  X=x-.5;Y=y-.5
  r=sqrt(X**2+Y**2);t=np.arctan2(X,Y)
  spiral=sin(pi*(r*5-.5*t/pi+.04*sin(t*4)))
  a=add(color,-27*spot(r/.28)+noise(x)*3-58*spot(spiral/.26)+18*spot((abs(spiral)-.59)/.26)-74*sm((r-.385)*8)+19*Y)
  a=mix(a,'416fab' if j==0 else 'fff5de',.87*(line(r-.322,.023)+line(r-.372,.009)))
  a=add(a,-30*spot(spiral/.28)+20*sin(t-1)*sat(2*r))
  a=mix(a,'6a4257',.38*sat((r-.389)*11))
  store('roll'+str(j),a)
  x,y=start('rolled'+str(j))
  a=mix(color,'855460',.6*sat(1.2-2*y)+.35*spot((x-.5)/.21))
  a=add(a,11*sin(32*x+1.2*sin(12*x+y*4))+noise(x)*2.4-37*spot((x-.662)/.035)+18*spot((x-.63)/.026))
  if j:
   a=mix(a,'fff7d9',.72*wave(x,y+.39,.67)*edge(y-.675))
  else:
   a=mix(a,'486da8',line(y-.7,.044)+line(y-.596,.018))
  a=add(a,-29*spot((y-.4)/.26)+19*spot((y-.87)/.07)-18*spot((y-.99)/.038))
  store('rolled'+str(j),a)
def paint():
 deck()
 fabrics()
 tiles()
 garden()
 linear_parts()
 atlas.save('tmp/veranda.jpg',quality=96,subsampling=0)
if __name__=='__main__':paint()

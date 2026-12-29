"""Paint directly in surface coordinates. All scanned brush sources sampled at native size."""
from shared import *
from studio import pixels
def load_brushes():
 global oxide,mould,grip,oil
 oxide=pixels('paint/oxide.png')[:,:,:3]
 nylon=pixels('paint/mould.png')[:,:,:3];mould=nylon[:len(nylon)//2-10];grip=nylon[len(nylon)//2+10:]
 oil=pixels('paint/contact.png')[:,:,:3]
def sample(tex,u,v):
 def fold(i,n):
  k=i%(2*n)
  return np.where(k>=n,2*n-k-1,k)
 return tex[fold(v,tex.shape[0]),fold(u,tex.shape[1])]
def sat(t):return np.clip(t,0,1)
def mix(a,b,t):
 return a+(np.asarray(b)-a)*sat(t)[:,None]
def hash2(a,b):
 v=np.sin(a*17.175+b*81.382)*83943.866
 return v-np.floor(v)
def noise(x,y):
 i=np.floor(x);j=np.floor(y);f=x-i;g=y-j
 f=f*f*(3-2*f);g=g*g*(3-2*g)
 return (1-f)*((1-g)*hash2(i,j)+g*hash2(i,j+1))+f*((1-g)*hash2(i+1,j)+g*hash2(i+1,j+1))-.5
def soft(d,w=.15):return sat(.5-d/(2*w))
def band(x,r=.4):return np.exp(-(x/r)**2)
def box(a,b,w,h,r=0):
 u=np.abs(a)-w+r;v=np.abs(b)-h+r
 return np.hypot(u.clip(0),v.clip(0))+np.minimum(np.maximum(u,v),0)-r
def paint(tag,p,n,ao,cv,U,V):
 x,s,v=p.T;nx,ns,nv=n.T;X=abs(x)
 a=s+x*.57;b=v+x*.79
 grain=hash2(a*7,b*9)-.5
 f=noise(a*.36,b*.36);dust=noise(a*.13+1,b*.13);big=noise(a*.046,b*.046);sm=noise(a*1.43,b*1.43)
 # The three independent paintings modulate albedo, microsurface, relief and patina.
 steel=sample(oxide,U,V)-[50,54,57]
 nylon=sample(mould,U+114,V-305)-[82,81,67]
 pebbles=sample(grip,U,V)-[34,32,31]
 touch=sample(oil,U-168,V+217).mean(1)-47
 rub=sm+f*.92+grain*.62+dust*.55+touch*.018
 wear=np.maximum(cv,0)*.67
 cut=np.minimum(cv,0)
 C=np.zeros((len(x),3),'f')+[50,55,63]
 R=np.full_like(x,111);M=np.full_like(x,185)
 H=np.zeros_like(x)
 basegrain=steel*.81
 def add(q):
  nonlocal C
  C+=np.broadcast_to(q,x.shape)[:,None]*[1,.994,.98]
 def glaze(col,t):
  nonlocal C
  C=mix(C,col,t)
 def pbr(rough,metal,t=1):
  nonlocal R,M
  R=R+(rough-R)*t;M=M+(metal-M)*t
 def emboss(d,strength=.2,r=.25):
  nonlocal H
  H+=strength*soft(d,r)
 def seam(d,r=.13,gain=1):
  nonlocal H,wear
  H-=.135*gain*band(d,r*1.26)
  add(gain*(16*band(abs(d)-r*1.75,r)-28*band(d,r)))
  wear=np.maximum(wear,band(abs(d)-r*2,r)*.39*gain)
 def recess(d,deep=.23,weight=1):
  nonlocal H,wear
  add((-16*soft(d)-15*band(d,.16)+21*band(d-.23,.14))*weight)
  H-=deep*soft(d,.28)
  wear=np.maximum(wear,band(d-.24,.22)*.49*weight)
 def pin(y,z,r,angle=None,g=True):
  u=s-y;t=v-z;d=np.hypot(u,t)-r
  glaze([13,14,16],soft(d-.4));glaze([68,71,74],soft(d+.08))
  pbr(103,201,soft(d))
  seam(d-.09,.17)
  if g:emboss(d+.28,.27)
  if angle is not None:
   slit=box(u*cos(angle)+t*sin(angle),t*cos(angle)-u*sin(angle),r*.73,.38,.21)
   recess(slit,.48);glaze([12,14,17],soft(slit))
   seam(d+.46,.07,.64)
  else:recess(d+r*.49,.14,.58)
 def dots(u,t,r,color):
  d=np.hypot(u,t)-r
  glaze([10,12,13],soft(d-.43));add(19*band(d-.45,.12))
  glaze(color,soft(d,.075));add(25*band(d+r,r*.73))
  pbr(76,0,soft(d));emboss(d,.08,.13)
 def grooves(u,count,pitch,h):
  delta=(u+.5*pitch)%pitch-.5*pitch
  d=box(delta,v-16.2,1.39,h,.74)
  mask=soft(-u-pitch*.46)*soft(u-(count-.5)*pitch)
  glaze([19,24,30],soft(d)*mask*.88)
  add((17*band(abs(delta)-1.39,.15)+14*band(d-.18,.14))*mask*soft(d-.37))
  pbr(141,137,soft(d)*mask)
 if tag=='blue':
  C[:]=[57,65,76]
  add(6*big+9*band(v-5,4)-7*band(v-24.3,5)+5*band(v-19,.61))
  add(11*band(X-12.4,1.26)+16*band(v-7.03,.25)-13*band(v-27.5,.89))
  d=box(s+.30*(v-13.4)-np.where(x<0,78.5,56),v-13.4,np.where(x<0,51.5,29),4.0,2.1)
  glaze([31,39,47],soft(d)*.74);add(18*band(d,.22)-12*band(d+.75,.31))
  pbr(125,192,soft(d));add(5*np.sin(v*19)*soft(d))
  grooves(s+.28*(v-16.2)-8.25,4,4.42,7.35)
  grooves(s+.28*(v-16.2)-137.85,8,4.82,8.06)
  seam(v-26.42,.125,.68)
  # Broken polish over the shoulders of each flute
  for pitch,loc,num in [(4.42,8.25,4),(4.82,137.85,8)]:
   dx=s+.28*(v-16.2)-loc
   flute=box((dx+pitch*.5)%pitch-pitch*.5,v-16.2,1.55,7.54 if num==4 else 8.28,1.05)
   m=soft(abs(dx-pitch*(num-1)/2)-pitch*num/2)
   add((18*band(flute,.19)-8*band(flute+.43,.21))*m)
   wear=np.maximum(wear,(.46+.46*f+.23*sm)*band(flute-.06,.26)*m)
  add(-11*band(v-27.5,.81)+10*band(v-4.7,.54))
  add(8*band(s-181,1.86)+13*band(s-3,1.37))
  # Hand-burnished upper shoulder, worn at isolated holster contact points.
  wear=np.maximum(wear,(.46+.45*noise(s*.14,v*.11)+.14*sm)*band(abs(v-7.02),.34))
  milled=box(s-138,x-1.65,11.32,4.49,2.05)
  glaze([34,40,48],soft(milled)*.77);pbr(136,161,soft(milled))
  seam(milled-.51,.098,.76)
  # A retained inspection plug and longitudinal machining tracks.
  rad=np.hypot(s-144.5,x-1.65)
  glaze([61,62,64],soft(rad-2.26));seam(rad-2.18,.15)
  recess(box(s-144.5+.57*(x-1.65),x-1.65,.264,1.49,.18),.36)
  H+=.047*np.sin(x*9)*soft(box(s-134,x-1.65,5,2.44,.78))
  add(10*np.sin(x*9)*soft(box(s-134,x-1.65,5,2.44,.78)))
  edge=box(s-49,x,30,6.8,2.8)
  glaze([31,37,44],soft(edge)*.7)
  add(9*np.cos(x*5.95)*soft(edge))
  emboss(edge,-.15);H+=.048*np.cos(x*5.95)*soft(edge)
  seam(edge,.14,.69)
  front=box(s-12,x,5.4,3.6,1)
  add(-24*soft(front-.1,1.4));seam(front,.12)
  e=np.maximum(np.abs(s-106.5)-16.5,np.where(x<0,-6-x,v-18.8))
  add(-12*band(e-1,1.2)+29*band(e-.28,.2))
  wear=np.maximum(wear,.77*band(e-.26,.31))
  pin(129.45,20.7,1.81)
  d=np.where(x>0,box(s-130.25+(v-12.6)*.18,v-12.6,5,3.3,1.32),50)
  glaze([23,28,33],soft(d));seam(d,.135)
  seam(np.maximum(abs(s-132.6)-3.4,abs(v-12.8)-1.44)+np.where(x<0,100,0),.12)
  wear=np.maximum(wear,(.41+.38*noise(s*.066+x*.07,v*.6)+.33*dust+.44*noise(s*.17+x,v*1.7)+.31*sm)*band(np.minimum.reduce([abs(v-7),abs(v-4.6),abs(v-26.4),abs(X-9.8)+v,abs(s-2),abs(s-181)]),.55))
 elif tag in ('tail','nose'):
  C[:]=[47,54,65]
  ed=box(x,v-14.5,12.44,12.16,3.1)
  wear=np.maximum(wear,.85*band(ed+.19,.46));add(21*wear)
  if tag=='tail':
   d=box(x,v-15.9,9.33,10.04,2.15)
   glaze([15,17,21],soft(d));glaze([56,57,58],soft(d+1.19))
   seam(d+1.05,.2)
   rr=np.hypot(x,v-13.5)
   flat=soft(d+1.47)*soft(5.05-rr)
   add((12*np.sin(v*7.2)+3*np.sin(v*14.4))*flat)
   H+=.053*np.sin(v*7.2)*flat
   glaze([20,21,26],soft(rr-4.51));glaze([86,81,70],soft(rr-3.37))
   dots(x,v-13.5,1.87,[30,26,23])
   seam(rr-4.91,.11);seam(rr-2.83,.086)
   recess(box(x,v-21.67,4,.73,.58),.39)
   add(-22*band(v-3,3))
  else:
   dots(x,v-23.6,2.44,[38,42,48])
   seam(np.hypot(x,v-23.6)-2.31,.16)
   add(-24*band(np.hypot(x,v-11.7)-9.85,.62))
 elif tag.startswith('rear') or tag.startswith('post'):
  C[:]=[34,38,45];pbr(143,151)
  add(5*np.cos(3*s)+3*noise(x*3,s))
  if tag=='rear1':
   mask=soft(2.04-np.hypot(X-6.9,v+4.95))
   add(np.sin(10*v)*9*mask);H+=.042*np.sin(10*v)*mask
   dots(X-6.9,v+4.95,1.31,[239,224,162])
   wear=np.maximum(wear,band(np.minimum(abs(X-3.3),abs(v+7.6)),.31)*.87)
  if tag=='post1':dots(x,v+4.95,1.42,[250,94,24])
  if tag=='rear':
   d=np.hypot(X-6.9,s-170)
   glaze([11,12,13],soft(d-1.65));recess(d-1.73,.45)
   seam(d-1.31,.09);seam(d-1.94,.084)
   add(5*np.cos(6*s))
   wear=np.maximum(wear,band(X-10.2,.4))
 elif tag.startswith('frame') or tag in ('spine','chin','strap','guard','deck'):
  C[:]=[68,69,59];basegrain=nylon*.48;pbr(167,3)
  add(4*np.cos(s*.082)+6*big-23*band(v-29.5,2.35)+7*band(v-32.7,.35))
  add(-13*band(v-43,3)*sat((62-s)*.5))
  add(-14*band(v-41,3)*sat((s-156)*.23))
  if tag.startswith('frame'):
   d=box(s-34.5+(v-36.6)*.1,v-36.6,24.35,3.22,1.3)
   glaze([24,27,27],soft(d)*.52)
   t=box((s+1)%10-5,v-37.34,1.62,1.87,.4)
   recess(np.maximum(t,d+.44),.34)
   d=box(s-78+(v-36.2)*.18,v-36.2,11,3,2.31)
   glaze([40,43,37],soft(d)*.39)
   q=s-152.4;z=v-86.9
   u=(q-.31*z)/1.02418;t=(z+.078*q)/1.02418
   t-=sat((89-v)/32)*np.maximum(0,(144-s)*.21)
   field=box(u,t,18.0,27.9,5.4)
   seam(field,.18,.74)
   mask=soft(field+.56)
   glaze([30,31,29],mask);pbr(181,0,mask)
   basegrain=mix(basegrain,pebbles*.83,mask)
   H+=pebbles.mean(1)*.0035*mask
   # micro chequering at the thumb, set into the pebbled side panel
   d=box(u+1,t+15,13,6.35,2.9)
   h=np.minimum(np.cos(u*3.57+t*3.84),np.cos(u*3.57-t*3.84))
   patch=soft(np.maximum(d,field+1.1))
   seam(np.maximum(d,field+1.1),.19,.64)
   H+=.088*patch*h
   add((8*h-3)*patch)
   for i in range(3):
    dz=v-87-i*7
    ds=s-145-.31*(29+i*7)
    r=box((ds-.30*dz)/1.159,(dz+.53*ds)/1.159,11.31,1.48,1.26)
    glaze([62,64,54],soft(r))
    add(10*band(r+.26,.21))
    basegrain=mix(basegrain,.4*nylon,soft(r))
   pin(103,35.8,3.49,-.6,False);pin(91.6,36.3,1.75)
   pin(163,34.25,1.55);pin(119.8,41.5,1.5)
   d=box(s-124+(v-48.7)*.3,v-48.7,5.44,3.86,2.2)
   add(-16*band(d-.4,.71))
   glaze([39,42,42],soft(d));pbr(116,123,soft(d))
   add(11*np.cos(v*5.7)*soft(d+.73));H+=.097*np.cos(v*5.7)*soft(d+.73)
   d=np.minimum(box(s-130,v-34.21,15.29,1.79,1.25),box(s-138.35,v-35.45,8.08,3,1))
   glaze([34,39,43],soft(d));pbr(115,162,soft(d))
   m=soft(d+.4)*sat(s-130)
   add(14*np.cos(v*5.2)*m);H+=.121*np.cos(v*5.2)*m
   dots(s-151,v-34.7,1.35,[188,69,29])
   seam(v-121.25+.08*(s-132))
   # Mould relief at web of the thumb. Recessed grooves radiate away from the pivot.
   rx=s-146.8+.12*(v-48.32);ry=v-48.32+.085*(s-146.8)
   scallop=box(rx,ry,13.13,4.51,3.44)
   glaze([29,32,29],soft(scallop)*.38)
   add(11*band(scallop-.49,.33)-8*band(scallop+1,.63))
   th=soft(box(rx+3,ry,6.5,2.18,1.36))
   H+=th*.058*np.cos(3.95*(rx-ry*.6))
   add(th*9*np.cos(3.95*(rx-ry*.6)))
   # Long scuffs on exposed mould edges
   add(13*band(field+.86,.23)-10*band(field-.36,.53))
   add(9*band(v-31.1,.53)+14*band(v-68.97,.86)*sat((s-69)/5)*sat((119-s)/10))
   wear=np.maximum(wear, .66*band(abs(nx)-.81,.11)*sat(sm*1.4+.71))
   # Mould witness around the locking screw.
   seam(np.hypot(s-103,v-35.8)-4.32,.09,.73)
  elif tag in ('strap','spine'):
   d=box(x,v-88,9.25,29,3.7)
   glaze([31,32,31],soft(d)*.92)
   h=np.minimum(np.cos(v*3.05),np.cos(x*3.24))
   add((15*h+11*grain)*soft(d));H+=.19*h*soft(d)
   seam(d)
  elif tag=='guard':add(-11)
  wear*=.83
  add(12*band(abs(nx)-.68,.23))
  if tag=='spine':
   seam(v-37.6,.16,.71)
   add(6*band(v-36.9,.24))
  if tag=='chin':
   seam(np.abs(x)-4.81,.16,.5)
 elif tag in ('light','switch'):
  C[:]=[39,41,45];pbr(128,152)
  if tag=='light':
   theta=np.arctan2(x,60-v)
   for line in (2.44,11.66,16.8,20,54.7):seam(s-line,.16)
   m=sat((18-s)*2)*(1-soft(abs(s-7)-3.96))
   knurl=np.minimum(np.cos(50*theta+s*3.8),np.cos(50*theta-s*3.8))
   add(m*(15*knurl+9*np.sin(27*theta)));H+=.115*knurl*m
   stripe=np.maximum(soft(abs(s-6)-2.18),soft(abs(s-9.83)-.53))*sat(1.14+rub*.62)
   glaze([184,122,49],stripe);pbr(146,12,stripe)
   add(-21*band(v-44,2.8))
   d=box(s+(v-56)*.14-39,v-57.8,14,7.4,2)
   recess(np.maximum(d,10-X),.32,.76)
   pin(46,57.6,4.28,.62)
   for k in range(3):recess(box(s+v*.15-38-k*3.3,v-58,.77,4,.65),.44)
   seam(v-48.55)
   clamp=box(s-38.27,v-46.2,14.38,1.85,.9)
   glaze([72,75,77],soft(clamp)*.82)
   seam(clamp,.14)
   add(9*band(v-46.5,.29))
   seam(box(s-39.12,v-57.75,16.02,8.65,2.9),.105,.75)
   for spot in (29.3,49.1):recess(np.hypot(s-spot,v-46.27)-.98,.3)
   seam(v-44.26,.126,.76)
   wear=np.maximum(wear,band(s+2.6,.56)+band(s-13,.38))
  else:
   d=box(x,v-57.4,8.53,6.1,1.8);seam(d)
   add(11*np.sin(v*4)*soft(d));H+=.13*np.sin(v*4)*soft(d);pbr(184,0,soft(d))
 elif tag in ('glass','bezel'):
  r=np.hypot(x,v-60);t=np.arctan2(x,v-60)
  if tag=='glass':
   C[:]=[177,149,94];pbr(62,115);basegrain*=.2
   dots(x,v-60,1.63,[249,208,102])
  else:
   m=soft(r-9.77)
   glaze([88,100,114],m);pbr(60,220,m)
   add((18*np.cos(30*t)+34*band(r-6,1.22))*m)
   H+=.11*np.cos(30*t)*m
   seam(r-11.7);wear=np.maximum(wear,band(r-12.55,.8))
 elif tag in ('barrel','crown','breech'):
  C[:]=[99,96,88];pbr(86,215)
  if tag=='barrel':
   add(-8-41*sat((86-s)*.2)-13*band(s-90,2))
   seam(s-114,.26);seam(s-117,.25)
   d=box(s-101,x,8,3.7,1.35)
   recess(np.maximum(d,v-5),.16,.64)
   add(10*noise(s*4,v+x))
  if tag=='crown':
   r=np.hypot(x,v-11.7)
   add(27*band(r-6,.38)-48*band(r-8.2,.36)-48*band(r-5,.26))
   seam(r-6.85,.06,.61)
 elif tag in ('mag','heel','maglip','round'):
  t=(s-162+(121.6-v)*.28)/1.0224;z=v+.08*t
  C[:]=[53,56,62];pbr(124,173)
  for q in (-12,-5,9):
   d=box(t-q,z-85,1.94,22,1.36)
   emboss(d,.39,.48);add(13*band(d,.38)-11*band(d-.6,.33))
  for i in range(6):recess(np.hypot(t-2,z-69-i*7.2)-1.55,.46)
  glaze([162,111,52],soft(abs(z-112)-1.8)*sat(.94+rub))
  glaze([28,29,32],soft(121-z)*.91);pbr(153,12,soft(121-z))
  add(12*band(z-125,.37)-20*band(z-126,.52))
  if tag=='round':
   slot=box(s-142.12,x,14.66,5.42,4.19)
   glaze([13,16,19],soft(slot));seam(slot,.17)
   glaze([170,121,62],soft(slot+1.22))
   pbr(82,213,soft(slot+1.22))
   seam(np.maximum(abs(s-152.61)-.45,slot+1.29),.13)
   add(19*band(abs(x)-3.4,.74)*soft(slot+1.38))
  if tag=='heel':
   d=box(t-2,x,23,11,3);recess(d,.26)
   dots(t-11,x,3,[19,21,21])
 elif tag.startswith('hook') or tag=='bow':
  C[:]=[33,36,40];pbr(127,106)
  if tag=='bow':add(15*np.cos(x*3.8));H+=.092*np.cos(x*3.8)
 elif tag.startswith('cut') or tag=='wellrim':C[:]=[44,45,47]
 else:
  C[:]=[16,18,21];pbr(171,55);basegrain*=.42
  if tag=='lining':add(29*band(s,4))
 # Local contact, burnishing, sand and fine dragged steel.
 C+=basegrain
 H+=basegrain.mean(1)*.00087+grain*.008
 add(6*big+6*dust+6*f+6*sm+8*grain+.46*touch)
 grime=sat((dust*.59+f*.5+sm*.26+grain*.37-.23)*3.76)
 glaze([128,105,80],grime*(.22+.31*(1-ao)))
 chips=sat((wear*(1+.49*big)+rub*.48-.48)*2.1)*sat(wear*1.84)
 metal=M>70
 glaze(np.where(metal[:,None],[176,165,143],[113,108,93]),chips*.77)
 add(23*wear+22*cut)
 # Fine streaks grouped in short fans, dragged across an edge by handling.
 scar=np.zeros_like(x)
 for theta in (.27,-.37,1.01):
  u=(a*cos(theta)+b*sin(theta))/18
  w=(-a*sin(theta)+b*cos(theta))/8
  seed=hash2(np.floor(u),np.floor(w))
  dst=w%1-.12-.54*seed-(.18-.35*seed)*(u%1)
  for offset in (0,.028,.063):
   scar+=sat(1.25-abs(dst-offset)*104)*sat((.42-abs(u%1-.49+offset*2))*5)*sat((seed-.81)*9)
 H-=.032*scar
 add(scar*(28+wear*42));R-=scar*24
 R+=touch*1.57+17*sm+grain*13+f*19+big*19+grime*25-28*chips
 M+=chips*metal*42-grime*metal*47
 for angle,l in ((.19,8),(-.43,4.6),(1.34,2.5)):
  u=(a*cos(angle)+b*sin(angle))/l;w=(-a*sin(angle)+b*cos(angle))/3
  h=hash2(np.floor(u),np.floor(w))
  mark=sat(1.3-abs(w%1-.25-.45*h-.125*(u%1))*38)*sat((.43-abs(u%1-.5))*5)*sat((h-.68)*4)
  add(mark*(16+wear*42));H-=mark*.043;R-=23*mark
 C*=np.maximum(.37,.34+.68*ao)[:,None]
 return np.column_stack([C.clip(4,255),R.clip(41,237),M.clip(0,255),H])

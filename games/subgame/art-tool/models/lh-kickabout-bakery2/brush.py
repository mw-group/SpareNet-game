"""Pigment ramps in display space. Anatomical masks use rest-space millimetres."""
import bpy, numpy as np, os
from numpy import cos,sin,exp,arctan2,pi,sqrt,abs,minimum as mn,maximum as mx
def load(path):
 img=bpy.data.images.load(os.path.abspath(path))
 buf=np.empty(img.size[1]*img.size[0]*4,'f')
 img.pixels.foreach_get(buf)
 f=buf.reshape(img.size[1],img.size[0],4)[::-1,:,:3]
 return f*255
portrait=load('face.png')
costume=load('concept.png')
def sample(img,x,y):
 x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
 i=x.astype(int);j=y.astype(int)
 return mix(mix(img[j,i],img[j,i+1],x-i),mix(img[j+1,i],img[j+1,i+1],x-i),y-j)
def clamp(t):return np.clip(t,0,1)
def S(a,b,t):
 q=clamp((t-a)/(b-a))
 return q*q*(3-2*q)
def G(t,r=1):return exp(-(t/r)**2)
def mix(a,b,t):return np.asarray(a)+(np.asarray(b)-a)*np.asarray(t)[...,None]
def shade(a,t):return np.asarray(a)*np.asarray(t)[...,None]
def ramp(t,*colors):
 t=np.clip(t,0,.999999)*(len(colors)-1);i=t.astype(int);palette=np.array(colors,dtype='f')
 return mix(palette[i],palette[i+1],t-i)
def skin(t):return ramp(t,[121,44,37],[195,77,45],[245,137,84],[255,182,123],[255,216,163])
def hair(t):return ramp(t,[100,34,13],[160,68,14],[205,107,20],[243,151,37],[255,192,64],[255,224,123],[255,246,179])
def ivory(t):return ramp(t,[133,59,45],[184,106,78],[222,162,128],[252,211,176],[255,238,212],[255,253,237],[255,255,250])
def gold(t):return ramp(t,[129,47,10],[188,73,4],[232,114,4],[255,157,13],[255,191,47],[255,225,117])
def red(t):return ramp(t,[95,15,16],[167,24,15],[217,44,20],[248,77,34],[255,150,90])
def cocoa(t):return ramp(t,[44,19,23],[76,33,26],[110,53,33],[137,72,44],[181,106,64])
def leather(t):return ramp(t,[73,21,25],[121,30,19],[169,45,20],[214,67,30],[251,125,69])
def paint(tag,x,y,z,nx,ny,nz,ao,u,v):
 name=tag.rstrip('RL')
 length=mx(.1,sqrt(nx*nx+ny*ny+nz*nz))
 nx=nx/length;ny=ny/length;nz=nz/length
 X=abs(x);sg=np.sign(x)
 front=S(25,-48,y)
 sky=.61+.29*nz-.06*ny-.068*nx-.79*ao
 # dapple and brushed material grain
 fine=sin(x*1.9+sin(z*1.21)-y*2.01)*sin(z*.73+cos(y*1.3)-x*.77)
 fleck=sin(x*1.05+z*1.55-y*.56)*sin(y*.84+z*1.22+x*.55)+fine
 dry=sin(.15*x+.45*cos(y*.3)+.17*z+.12*y)*sin(z*.31-.15*y+.5*sin(x*.17))
 grain=2.06*fleck+1.04*dry
 if name=='face':
  h=np.interp(z,[1057,1125,1170,1195,1268,1315,1380],[1111,936,805,733,555,394,260])
  s=2.29+.19*S(1170,1210,z)+.18*S(83,136,X)*S(1180,1206,z)
  # Wrap the portrait's cheeks around the jaw without borrowing hair at its silhouette.
  border=np.interp(h,[250,350,410,515,700,820,895,960,1020,1090,1112],[103,219,271,335,365,350,312,268,213,124,73])
  dx=mn(X*s,border)
  b=sample(portrait,627+sg*dx,h)
  w=S(159,138,X)*S(1057,1087,z)*S(-65,-142,y)*S(border+12,border-7,X*s)
  # Lashes taper before the temples, with warm half-tones across the zygoma.
  w*=1-S(346,366,X*s)*G(z-1240,27)
  b=shade(b,1-.15*ao)
  c=mix(skin(sky*.87+.02+front*.048),b,w)
  c=shade(c,1-.26*ao-.14*S(1302,1380,z)-.08*S(1101,1060,z)-.03*S(133,165,X))
  # Tucked roots behind the sculpted forelock, extending beneath the hat
  start=1313+.0036*(x+84)**2
  h=z-start
  flow=h*.15+.3*sin(x*.042+h*.13)
  t=.38-.37*ao+.084*cos(flow)+.038*sin(flow*4)+.11*G(h-21,8)
  c=mix(c,hair(t),S(-3,5,h)*S(26,-10,x))
  return c
 if name=='neck':
  return skin(.78*sky+.025)+grain[:,None]
 if name in ('inner','chin'):
  t=.34+.19*nz-.05*ny-.33*ao
  return mix(skin(t),hair(t-.085),S(-98,-41,y)*S(64,105,X))+grain[:,None]
 if name=='hair':
  # Rhythms follow the curl and fan out into thicker locks across the nape
  d=mn(u,1-u);side=S(.21,.1,d)
  q=10*(u-.5)+.19*sin(v*1.22+sin(11*u))+.16*sin(24*u+1.35)
  q+=side*(.25*cos(v*1.05)+.4)*np.sign(.5-u)
  flow=q+.014*sin(16*q+v*.5)
  grooves=G(sin(pi*flow),.20)
  rolls=.054*cos(2*pi*flow+3.2)-.085*grooves+.022*cos(4*pi*flow+1)
  strands=.025*sin(20*pi*flow+2*sin(9*flow+v*.77))+.016*sin(48*pi*flow+v*.8)+.014*sin(77*pi*flow)
  light=G(v-3.89-.34*sin(q*5)-.6*cos(u*7),1.05)+.54*G(v-1.72-.5*side,.38)
  t=.51+.145*nz-.08*ny-.052*nx-.52*ao-.16*G(v-7,.64)-.25*S(2.4,0,v)
  t+=rolls+strands+.17*light+.05*light*sin(25*flow)
  t-=.16*S(.051,0,d)
  t+=.12*G(d-.073,.026)*G(v-3.6,2.8)-.137*G(d-.137-.018*sin(v*1.5),.009)
  t+=.075*cos(q*6.28+2.4)+.046*G(v-2.2-.47*sin(q*4),.53)
  c=hair(t)
 elif name in ('fringe','lockend'):
  # a raised gold highlight along the bend
  u=np.where(v<1,(u+.5)%1,u)
  q=u*4.2+.12*sin(1.24*v)+.06*sin(u*23+v*.51)
  t=.54+.22*nz-.137*ny-.48*ao-.1*G(v,.7)+.04*cos(q*5)-.07*G(sin(q*3),.22)
  t+=.115*G(v-2.85+.51*sin(q*2),.95)+.033*sin(41*q)+.025*sin(64*q+v*.7)+.015*sin(112*q)
  if name=='lockend':t=sky+.06
  t+=.058*G(u-.51,.14)-.063*cos(u*10*pi)-.17*G(v,.81)
  t-=.084*G(u-.59+.015*sin(v*1.5),.012)+.026
  t+=.058*G(u-.53,.055)*G(v-3.05,.97)
  c=hair(t)
 elif name in ('puff','cap','rim','band'):
  H=z-1365+.175*x+.15*y
  a=arctan2(x-21,4-y)
  if name in ('band','rim'):
   t=sky*.82+.14-.19*G(H-43,11)+.13*G(H-12,4)-.12*G(H-5,2)
   t+=.055*G(H-16,2)*S(-.4,.1,cos(120*a))
   c=ivory(t)
   if name=='rim':c=mix(hair(.315+.15*sky+.038*sin(a*33)),ivory(t),S(-18,-1,H))
  else:
   q=10*a-.55+H*.011+.32*sin(4*a+2)-.63*S(115,184,H)
   folds=(.123*sin(q)-.096*G(sin((q+1.55)*.5),.26)+.032*sin(2*q+.82)+.017*cos(3*q-.4))
   folds*=S(15,104,sqrt((x-21)**2+(4-y)**2))
   t=.61+.19*nz-.061*ny-.054*nx-.56*ao+folds-.12*G(H-51,18)
   t+=.017*dry+.048*G(H-130,24)-.061*G(H-182,9)
   c=ivory(t)
 elif name in ('shirt','sleeve','cuff'):
  t=sky-.082
  if name=='shirt':
   yoke=abs(z-960+.34*X)
   side=G(X-139,35)
   t+=.086*sin(.058*z+.057*X+1.5*sin(x*.022))*G(z-729,59)
   t-=.13*G(z-682,13)+.12*G(yoke,30)*front+.068*side*G(z-856,124)
   q=z-731-.27*x-7*sin(x*.046)
   t+=.07*G(q-9,12)-.11*G(q+4,10)
   seam=X-109-9*sin(z*.027+.6)
   t+=.064*G(seam-4,3)-.098*G(seam,2.1)
   t-=.112*G(x,81)*G(z-945,105)+.088*G(z-839-abs(x)*.48,25)*G(X-110,46)
   t+=.047*sin(z*.07-.044*X)*G(z-871,89)
   t-=.086*G(z-965+X*.16,14)+.075*G(z-710+.6*x,8)*G(x,83)
   t+=.056*G(z-724+.6*x,8)*G(x,82)
   # Warm shadow and a fine rolled lip at the kerchief edge
   t-=.161*G(v-11.89,.22)+.083*G(v-11.64,.50)
   t+=.086*G(v-11.517,.058)
   c=gold(t)
  if name=='sleeve':
   a=2*pi*u
   t+=.08*G(v-2.68-.54*sin(3*a),.61)-.074*G(v-1.72-.68*sin(3*a),.53)
   t+=.064*cos(5*a-1+v*.56)*G(v-3.8,1.36)-.1*G(v-5,.71)
   t+=.088*G(v+.68,.14)-.143*G(v+.89,.15)-.075*G(v-4.4,.8)
   t+=.077*sin(3*a+v*2.4)*G(v-3,1.6)-.083*G(v-4.78,.48)
   c=gold(t)
  if name=='cuff':
   t+=.098+.072*G(v-6.68,.22)-.124*G(v-7.7,.062)+.14*G(v-7.82,.11)
   t+=.062*G(v-7.45,.07)*S(-.5,.12,sin(244*u))
   c=mix(gold(t),ivory(t),.18)
 elif name in ('scarf','tie','tiebase') or name.startswith('tieend'):
  t=sky-.013
  if name=='scarf':
   q=z+32*cos(arctan2(x,-y))**3-1000
   t+=.08*G(v-12.27,.17)-.175*G(v-12,.095)+.09*sin(.31*q)+.044*sin(.53*q)-.19*G(q-6,3)-.1*G(q-28,3.5)+.12*G(q-20,6)
  if name=='tie':
   q=X-18
   t+=.20*G(q+9,6)-.11*G(q,4)+.063*G(x,9)
   t+=(-.20*G(z-967+X*.99,7)+.145*G(z-957+X*.98,6))*S(17,32,X)
   t+=.14*G(z-961,17)*G(x,13)-.12*G(z-944,9)*G(x,18)
  c=red(t+.033)
 elif name in ('arm','palm','thumb','end') or name.startswith('finger'):
  t=sky+.036-.115*G(z-753+(.81*(X-332)),26)
  t+=.039*G(x*sg-371,21)-.11*G(z-544,32)
  if name=='palm':t-=.1*G(z-587,17)
  c=skin(t)
  if name.startswith('finger') or name=='thumb':
   rr=G(v-1.66,.26)*G(u-.395,.123)
   c=mix(c,[255,197,153],rr*.87)
   c+=shade([22,23,14],G(v-1.43,.08)*G(u-.41,.081))
 elif name in ('belt','bow','bowbase') or name.startswith(('tail','bowend')):
  t=sky-.03
  if name=='belt':
   t+=.09*G(z-640,4)-.114*G(z-635,2)+.06*G(z-659-.036*x,6)-.09*G(z-666-.036*x,4)
  if name=='bow':
   q=(z-648+.20*X)/mx(25,X)
   t+=.135*cos(10*q)*S(18,37,X)+.107*G(X-11,6)-.151*G(X-23,5)
   t-=.105*G(z-647+.38*X,5)*G(X-59,26)
  if name.startswith('tail'):
   q=X-49+.26*(z-548)
   t+=.095*cos(.12*q)-.097*G(q-7,8)-.14*G(z-604,27)
   t+=.13*G(z-497-.25*(X-65),4)
  c=ivory(t)
 elif name in ('seat','thigh','pant','hem'):
  t=sky*.83-.027
  t-=.18*G(X,57)+.106*G(z-622,26)
  t+=.058*sin(z*.068+.03*X)*G(z-370,87)
  t+=.068*sin(z*.076+sg*.7+x*.039)*G(z-301,39)
  t-=.085*G(z-232,20)
  t+=.08*G(y+11+4*sin(z*.036),5)-.14*G(y+17+4*sin(z*.036),3)
  c=cocoa(t)
  if name in ('seat','thigh'):
   W=np.interp(z,[310,402,479,521,560,605,630],[156,150,143,136,132,124,119])

   d=mn(W-X,(-y-68)*1.8)
   line=X-(5+S(625,378,z)*6)
   dd=mn(d,line)
   if name=='thigh':dd=np.where(u>.78,mn(dd,(u-.997)*991),dd)
   shadecloth=sky*.68+.123-.12*G(z-621,13)
   shadecloth+=.094*G(dd-6,4)-.116*G(dd-2,2.2)-.086*G(dd,10)
   shadecloth+=.039*cos(x*.074+.24*sin(z*.03))-.10*G(X-43,10)*G(z-638,51)
   bottom=z-330-.041*X
   shadecloth+=.12*G(bottom-8,4)-.11*G(bottom-3,2)
   shadecloth+=.043*G(dd-9,1.9)*S(-.4,.15,sin(z*1.1))
   shadecloth+=.046*sin(x*.085+.45*sin(z*.022))*G(z-589,82)
   cloth=ivory(shadecloth)
   stripe=S(10,7,abs(bottom-29))+S(9,6,abs(bottom-55))
   cloth=mix(cloth,gold(shadecloth-.189)*[1,.83,.97],stripe*.96)
   # hand embroidered pocket, flour dust
   a=x-77+.10*(z-545);b=z-541-.09*(x-77)
   sd=sqrt(mx(abs(a)-27,0)**2+mx(abs(b)-40,0)**2)+mn(mx(abs(a)-27,abs(b)-40),0)-19
   pocket=sample(costume,413+a*.54,508-b*.54)
   pocket=shade(pocket,.957+.19*(shadecloth-.45))
   # Raised canvas piping and the double row of running stitches
   pocket=mix(pocket,ivory(.48+shadecloth*.24),S(-14,-2,sd))
   pocket=shade(pocket,1+.12*G(sd+4,3)-.166*G(sd+9,1.85))
   stitch=G(sd+12,2.15)*S(-.4,.1,sin((z+x)*.68))
   pocket=shade(pocket,1-.16*stitch+.08*G(sd+14,2))
   cloth=shade(cloth,1-.25*G(sd-1,7))

   cloth=mix(cloth,pocket,S(3,-5,sd))
   flour=G(x+80-.75*(z-472),45)*G(z-472,60)+.62*G(x-133,33)*G(z-446,34)
   cloth=shade(cloth,1-.117*flour*(1+.5*dry))
   cloth=mix(cloth,[255,249,230],clamp(flour*(.32+.38*dry+1.6*S(.12,.79,fleck))))
   c=shade(c,1-.34*G(dd,9)*front)
   c=mix(c,cloth,S(-2,2,dd))
 elif name=='trim':
  t=.83*sky-.04+.128*G(z-202,9)-.119*G(z-167,3)+.092*G(z-174,4)*S(-.7,.06,sin(288*u))
  t+=.047*sin(7*pi*u+.032*z)-.10*G(z-158,11)
  c=gold(t)
 elif name=='boot':
  q=X-97
  t=sky*.95-.095-.12*G(z-151,21)
  a=y+79+.14*(z-80)-.004*q*q
  t+=.095*G(a+7,5)-.15*G(a,3)-.06*G(y-10,4)+.085*G(y-17,4)
  t+=.27*G(q+16,44)*G(y+159,27)+.102*G(y+180,11)*G(q+19,34)
  t+=.103*G(z-45,2.8)+.092*G(a+12,2)*S(-.3,.12,cos((X+y)*.55))
  t+=.093*sin(.19*z+.026*q)*G(z-109,18)
  t-=.121*G(z-41,4)+.084*G(y-42,19)
  c=leather(t)
 elif name in ('sole','tread'):
  t=.047+.178*sky
  t+=.16*G(z-34,3)+.032*sin(310*u)
  if name=='tread':t=.059+.20*S(-.4,.01,sin((y-.5*abs(X-98))*.24))
  c=cocoa(t)
 else:raise RuntimeError(tag)
 return c+grain[:,None]

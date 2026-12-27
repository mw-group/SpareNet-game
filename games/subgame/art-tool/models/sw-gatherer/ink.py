import numpy as np
from math import pi
from PIL import Image
ground=np.asarray(Image.open('pigment.png').convert('L'),dtype='f')
ground=(ground-ground.mean())/ground.std()
def gouache(x,y):
 return ground[(abs(y)*ground.shape[0]).astype('i')%ground.shape[0],(abs(x)*ground.shape[1]).astype('i')%ground.shape[1]]
from numpy import sin,cos,exp,abs,floor,sqrt
tau=pi*2
def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
 u=sat((x-a)/(b-a));return u*u*(3-2*u)
def fade(a,b,t):return a+(b-a)*sat(t)
def stripe(x,w,f=.012):return smooth(w+f,w-f,abs(x))
def wave(x):return cos(tau*x)
def wrap(x):return (x+.5)%1-.5
grain=np.random.default_rng(117).uniform(-1,1,(256,256)).astype('f')
def noise(x,y,s=0):
 x=x+s*17.9;y=y+s*5.36
 i=floor(x).astype('i');j=floor(y).astype('i')
 a=x-floor(x);b=y-floor(y)
 def f(r,t):return grain[(i+r)%256,(j+t)%256]
 return (1-a)*((1-b)*f(0,0)+b*f(0,1))+a*((1-b)*f(1,0)+b*f(1,1))
def bristle(a,b):
 # broad loaded flats, angular edges, dry tails
 wash=noise(a,b,1)
 tip=noise(a*1.92+b*.31,b*2.3,2)
 scuff=noise(a*2.41,b*8,4)
 return wash*.58+tip*.38+scuff*.25+np.sign(wash+.5*scuff)*.26+noise(a*7,b*14)*.15
def cord(t,along,brush,twist=1):
 # Cross section of one laid cable. Broad strands arrive diagonally
 t=t+.028*brush+.034*noise(along*1.45,t*1.85)
 run=floor(t)
 f=t-run-.5
 rib=along*twist+f*1.05+.032*sin(f*tau)+.153*run+.041*brush
 rib=rib-floor(rib)
 belly=(1-3.97*f*f).clip(0,1)**.6
 cut=smooth(.5,.388,abs(f))
 grooves=smooth(.40,.504,abs(rib-.5))
 ink=(.252+.77*belly-.323*f)*(.90+.132*sin(rib*4.8)+.083*sin(15*rib)-.326*grooves)
 ink+=.125*stripe(rib-.178,.068,.05)+.105*stripe(f+.282,.045,.04)
 ink*=.074+.926*cut
 return ink
def paint(tag,st,P,N,ao,sun):
 u,h=st.T;x,y,z=P.T;nx,ny,nz=N.T
 diffuse=-.52*nx-.22*ny+.79*nz
 ink=noise(31*x+26*z,51*y-19*z,4)+.5*noise(81*z-64*y,78*x+y*35)
 p=noise(4*x+1.2*y,4*z+2.6*y,9)
 chip=noise(x*11-y*7,z*17+y*8)+.33*ink
 dust=.49*ink+.54*chip
 # low frequency lighting, blocked in by a flat brush
 da=sat(ao*1.13-.08)
 light=(.258+.46*sun+.186*sat(.5+diffuse)+.125*sat(nz+.3))*da**.77
 light+=.108*np.floor((light+.04*p+.021*chip)*6)/6
 light+=.037*p+.027*dust
 rim=0;v0=6
 dry=gouache(.48+x*.217+y*.146+z*.07,.46-z*.24+x*.17-y*.19)
 mark=gouache(.37+x*.53-y*.44,.79+z*.62+y*.27)
 light=light*.96+.043*dry+.031*mark
 light=(light-.51)*1.23+.498
 if tag=='winding':
  ang=(u-1/16)*tau
  brush=bristle(u*10,h*25)
  base=h*16.2+.30*sin(ang+.1+h*14)+.18*sin(2*ang-7*h)+.059*brush
  lay=cord(base,19*u,brush)
  dye=.97+.165*sin(floor(base)*2.169)+.069*p
  c=14+dye*(99*lay+9*brush)
  # several loose riding turns, each with a dark cast edge
  for j,(a,b,phase) in enumerate([(.304,.042,0),(.421,-.05,1.9),(.655,-.055,2.8),(.737,.046,2.45),(.873,.059,.7),(.938,.026,.89)]):
   f=(h-a+b*cos(ang+phase)+.011*sin(ang*2+phase))/.073+.019*brush
   c*=1-.68*stripe(f-.093,.57,.095)
   c=fade(c,20+(131+17*sin(j*7.7))*cord(f+.5,19*u+phase,brush)+7*brush,stripe(f,.482,.04))
  c*=.88+.12*sin(h*21)
  # worn canvas grows over arm at shoulder
  border=.225+.026*sin(4*ang)+.024*cos(ang*7)+.018*brush+.018*chip+.033*stripe(wrap(ang*1.41),.064,.061)
  cloth=137+33*wave(6*u+h*1.3+.12*brush)+18*sin(ang*9+h*26)+18*brush
  c*=1-.78*stripe(h-border-.017,.02,.026)
  c=fade(c,cloth+45*stripe(h-border,.009,.006),smooth(.005,-.004,h-border))
  v0=c*(light+.078)+4+3*ink
  rim=stripe(wrap(u-.5625)+.012*sin(h*33)+.003*chip,.008,.005)*smooth(.6,.94,abs(nx)+.28*nz)
  rim*=smooth(-.25,.34,dry)*smooth(.16,.30,h)
  rim+=.22*stripe(border-h-.009,.007,.004)*smooth(.35,.9,nz)
 elif tag=='mantle':
  a=(u-.5)*tau;fore=np.maximum(cos(a),0);back=np.maximum(-cos(a),0)
  drape=h-.22*(1-fore**.43)+.041*sin(3*a+h*9)+.037*sin(a*7-h*7)+.044*sin(a-.7)
  brush=bristle(drape*9,24*u+2*h)
  q=drape*6+.038*brush
  wash=wave(q)*.49+sin(2*tau*q)*.17
  ridge=u*16+.25*sin(a*3+h*8)+.48*h+.08*brush
  c=133+46*wash+27*wave(ridge)+16*sin(ridge*11)+19*brush
  c*=1-.68*stripe(wrap(q-.43),.09,.054)*fore**.74
  c*=1-.72*stripe(wrap(ridge+.442),.06,.052)*(.85-.52*fore)
  # large cowl folds beneath the knot
  for j,v in enumerate([.15,.232,.326,.416]):
   line=h-v-(.195-.018*j)*(1-fore**3)+(.038+.03*j)*sin(a*1.62+.61*j)+.009*brush
   c=fade(c,43+75*smooth(-.03,.02,-line)+16*brush+21*wave(line*17),stripe(line,.046,.02)*fore**.69)
   c*=1-.7*stripe(line-.019,.009,.009)*fore**.57
  c*=smooth(.012,.107,h)*.85+.15
  c*=.67+.33*smooth(.125,.17,h)
  c+=stripe(h-.143+.017*brush,.007,.007)*42
  # diagonal repairs with short irregular overcast stitches
  seam=wrap(4*u-.182+.39*h+.033*sin(14*h)+.022*chip)
  c*=1-.52*stripe(seam,.013,.012)
  c+=52*stripe(seam,.033,.014)*stripe(wrap(h*31+seam*2.8),.087,.067)
  cloth=c*light+4
  low=.682-.273*fore**2.38+.025*sin(a*4)+.014*sin(7*a+1.55)
  rise=h-low+.004*chip
  t=(h-low)/(1-low)*7+.27*sin(a*3+19*h)+.7*sin(a*2+4*h)+.042*brush
  brush=bristle(u*17,t*2)
  ropes=14+(112+11*wave(t*.65))*cord(t,49*u,brush)+6*brush
  # layered windings crossing irregularly and diving under one another
  for j,(lev,tilt,ph) in enumerate([(.026,.053,.33),(.117,.097,3.48),(.168,.063,5.41),(.264,.047,2.9),(.352,.029,2.345)]):
   mid=low+lev+tilt*cos(a*2+ph)+.035*cos(a*3-ph)
   if j>1:mid=lev+.546+tilt*sin(a*2+ph)+.062*sin(a+ph)
   delta=(h-mid)/(.077-.006*j)+.02*brush
   side=smooth(-.93,-.62,cos(2*a+ph))
   ropes*=1-.68*stripe(delta-.04,.638,.13)*side
   ropes=fade(ropes,18+(142+18*sin(3.6*j))*cord(delta+.5,u*(44-j*5)+ph,brush)+10*brush,stripe(delta,.479,.048)*side)
  occl=smooth(.36,.15,sqrt((x+.104)**2+((z-2.861)*1.13)**2))*fore
  c=fade(cloth*(1-.76*smooth(-.069,-.005,rise)),(ropes*(light+.096)+6)*(1-.76*occl),smooth(-.009,.006,rise))
  v0=c+2*ink+2*dry+3*mark
  rim=(stripe(z-3.638+.011*p,.013,.007)*smooth(.2,.81,nz)+stripe(h-.131+.007*brush,.006,.003)*abs(nx)**3)
 elif tag=='winch':
  a=(u-.5)*tau
  stroke=bristle(u*11,h*58)
  r=h*83+.47*sin(12*a+h*12)+.29*stroke+.72*sin(6*a+h*3)
  c=68+22*stroke+10*wave(r)+7*p
  c*=1-.63*stripe(wrap(u*12+.021*stroke),.025,.019)
  c*=1-.7*(stripe(h-.19,.011,.006)+stripe(h-.801,.008,.005))
  # turned wear lines, iron dogs and clinch nails
  for tc in [.243,.792]:
   pt=wrap(u*16)
   d=sqrt((pt*1.4)**2+((h-tc)*2.6)**2)
   c=fade(c,22+93*smooth(.069,.045,d)+55*stripe(d-.064,.012,.009)*smooth(-.009,.019,h-tc),stripe(d,.102,.025))
  c+=46*(stripe(h-.264,.011,.009)+stripe(h-.831,.018,.009)+stripe(h-.227,.004,.004))
  c*=1-.73*stripe(h-.988,.035,.024)
  phase=(h-.315)/.396*7+.09*sin(a*6)+.07*stroke+.17*cos(a*2+9*h)
  lay=cord(phase,u*48,stroke)
  spool=23+lay*(143+21*cos(phase*3.62))+7*stroke
  for j in (0,1):
   delta=(phase-1.12-4.6*j+(.79+.2*j)*sin(a+.38+j*2))
   spool*=1-.45*stripe(delta,.61,.18)
   spool=fade(spool,19+171*cord(delta+.5,u*61,stroke),stripe(delta,.455,.048))
  spool*=.57+.43*stripe(h-.5,.153,.06)
  c=fade(c,spool,smooth(.303,.319,h)*smooth(.723,.707,h))
  block=wrap(u*14+.03*chip)
  stone=106+28*bristle(u*21,h*18)+17*chip
  stone*=1-.74*stripe(block,.031,.016)
  stone+=43*stripe(h-.092+.012*chip,.016,.013)
  c=fade(c,stone,smooth(.15,.134,h))
  c*=.47+.53*smooth(.002,.066,h)
  v0=6+(light+.061)*c+3*mark
  rim=(stripe(h-.856,.008,.004)+stripe(h-.099,.007,.005)*.73+stripe(h-.282,.006,.004)*.69)*(.78+.32*abs(nx))
 elif tag in ('palm','finger','thumb'):
  palm=tag=='palm'
  brush=bristle(h*6+u,15*u+sin(8*h)*.46)
  # knuckle planes and tendon ridges
  c=165+16*p+18*brush+14*sin(6.28*(u*4+sin(h*6)*.16))
  if palm:
   bones=u*8+.16*sin(h*4)+.087*brush
   c+=21*wave(bones)*smooth(.11,.84,h)+15*sin(h*16+u*7)
   c*=.62+.38*smooth(.023,.309,h)
   for j in [0,1,2]:
    y0=h-.12-.071*j+.058*sin(u*tau+j*.7)+.017*brush
    c*=1-.38*stripe(y0,.013,.012)
   for j in [0,1]:
    y0=h-.54-.193*j+.162*sin(u*7.2+j*.63)+.012*brush
    c*=1-.46*stripe(y0,.012,.015)*stripe(u-.25,.173,.06)
  else:
   for j in [0,1,2]:
    l=h-[.286,.467,.718][j]-.032*sin(tau*u+j)+.026*brush
    c*=1-.37*stripe(l,.015,.012)*(.71+.28*wave(u+.5))
    c+=30*stripe(l+.045,.031,.023)
   across=wrap(u-(.754 if tag=='finger' else .40))
   d=((abs(across)/.132)**3+(abs(h-.847)/.116)**3)**.333
   c*=1-.71*stripe(d-1,.087,.08)
   c=fade(c,191+11*brush-36*smooth(.904,.743,h),smooth(.992,.83,d))
  v0=c*(.202+.984*light)*(.57+.43*ao)+3*ink+9+6*mark
  if palm:
   # darken the root of the web and break up the long plane across the metacarpals
   valley=wrap(8*u+.025*brush)
   v0*=1-.28*stripe(valley,.138,.11)*smooth(.58,.95,h)
   v0*=1-.127*smooth(.51,.88,h)
   v0+=6*dry+4*brush
  else:
   v0*=.89+.11*smooth(.0,.18,h)
  rim=stripe(wrap(u-.64),.022,.013)*smooth(.3,.9,nz)*.8
 elif tag=='register':
  r=wrap(2*u-.5)
  val=72+24*bristle(9*u,h*3)+28*sin(h*22)
  val=fade(val,121+26*wave(6*u+20*h),smooth(.411,.44,h))
  f=abs(wrap(u*4-.5))
  hole=sqrt((f*.75)**2+((h-.648)*2.45)**2)
  paper=192+16*chip+11*p-61*stripe(f-.49,.042,.066)
  paper=fade(paper,36+97*stripe(hole-.084,.02,.014),stripe(hole,.11,.017))
  v0=6+fade(val*(light+.299),paper*(.685+.29*light),smooth(.57,.602,h))
  val=smooth(.323,.343,h)*smooth(.385,.36,h)
  v0=fade(v0,75+19*sin(36*u)+7*chip+30*smooth(.347,.362,h),val)
  rim=.46*stripe(h-.325,.014,.01)
 else:
  count={'tow':34,'crown':27,'tail':6,'eye':15}[tag]
  brush=bristle(h*count*.78,u*13+h*count)
  phase=3*u+h*count+.051*brush
  if tag=='tow':phase=4*u+h*15.5+.07*brush
  f=phase-floor(phase)-.5
  layer=.85+.16*wave(f*.94)-.62*smooth(.31,.516,abs(f))+.152*stripe(f+.18,.074,.065)
  layer+=.062*wave(phase*3)+.083*brush
  c={'tow':145,'crown':142,'tail':140,'eye':229}[tag]
  if tag=='tow':layer*=.82+.16*wave(41*h-3*u+.16*wave(phase))
  v0=6+layer*c*((.438+.84*light) if tag=='eye' else (.143+.93*light))
  rim=(stripe(nz-.94,.075,.042)*.94 if tag!='eye' else .25)
 # broken paper reserve
 rim=sat(rim)*smooth(-.29,.21,.6*p+chip+.29*ink+.04)*smooth(.27,.68,ao)
 return fade(v0,238+11*chip,rim)

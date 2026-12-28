"""Colour bake, evaluated in rest millimetres, with highlights, creases and graphics."""
import numpy as np
from numpy import exp,sin,cos,sqrt,arctan2,pi,maximum as mx,minimum as mn,clip
def sat(a):return clip(a,0,1)
def step(x,a=0,b=1):
 u=sat((x-a)/(b-a));return u*u*(3-2*u)
def bell(x):return exp(-x*x)
def oval(x,y,w,h):return exp(-((x/w)**2+(y/h)**2))
def stroke(x,w=1,soft=1):return step(abs(x),w+soft,w-soft)
def disc(x,y,w,h,soft=.06):return step((x/w)**2+(y/h)**2,1+soft,1-soft)
def mix(a,b,w):
 return np.asarray(a,dtype='f')+(np.asarray(b,dtype='f')-a)*sat(w)[...,None]
def lift(rgb,amount,tint=(1,.91,.72)):
 return rgb+amount[...,None]*np.array(tint)
def sun(x,y):
 wave=3.6*sin(x*.13+.45)
 r=disc(x,y-1,27,27,.1)*step(y-wave,2,4)
 for v in (0,-11):
  r=mx(r,stroke(y-wave-v+4,3,1.25)*step(abs(x-v*.23),40,36))
 return r
def face(c,x,y,z,a,nx,ny,nz,ao):
 # sunburn and reflected light
 c=lift(c,13*oval(x,z-1421,96,70)+8*oval(x,z-1368,46,14))
 c=mix(c,[185,69,47],.57*oval(a-101,z-1474,49,30))
 c=mix(c,[251,108,72],.64*oval(a-105,z-1480,35,22))
 c=lift(c,18*oval(a-98,z-1485,23,7))
 for xx,zz,r in [(104,1472,2.4),(87,1478,2.1),(116,1480,1.55),(94,1467,1.7),(128,1474,1.1),(74,1472,1.3),(33,1482,1.3)]:
  c=mix(c,[157,63,39],.78*disc(a-xx,z-zz-sin(x*.3),r,r*.9,.76))
 # sockets, laughter lines
 d=a-66;e=z-1514+.016*d
 c=mix(c,[158,60,35],.53*oval(d,e-11,49,27))
 c=lift(c,20*oval(d,e+18,36,9))
 u=d/41
 h=sat(1-u*u)
 top=26*h**.69+1.6-1*u
 bot=-18*h**.62+1.6-1*u
 def eye(t,b,q):
  return step(e,t+1,t-1)*step(e,b-1,b+1)*step(abs(d),q+1,q-1)
 c=mix(c,[136,63,41],.63*stroke(e-top-10,1.1,1.25)*bell((d+4)/34))
 c=lift(c,24*stroke(e-top-7,1.5,2)*bell(d/35))
 c=mix(c,[143,58,32],.54*stroke(e-bot+6,1.1,1.4)*bell((d-15)/19))
 c=lift(c,19*stroke(e-bot+9,1.4,2)*bell((d-14)/21))
 for offset in [0,-6]:
  c=mix(c,[145,49,32],.62*stroke(e+4-offset-(d-43)*(.22+offset*.085),1,1.4)*bell((d-46)/8))
 # whites, chestnut irides, dark limbal rings and two catch lights
 c=mix(c,[100,38,27],eye(top+5,bot-2,42))
 sclera=mix([255,248,223],[214,176,160],step(e,0,25)+.5*abs(u)**3)
 sclera=lift(sclera,-49*bell((e-top)/6))
 ix=d+5;iy=e-4.7
 r=np.hypot(ix,iy)
 angle=arctan2(iy,ix)
 iris=mix([61,25,24],[188,92,29],step(iy,7,-18))
 iris=lift(iris,45*oval(ix,iy+17,13,6)+bell((r-17)/4)*(7*sin(27*angle+3*sin(angle*8))+5*sin(39*angle)))
 iris=mix(iris,[47,19,24],step(r,19,22))
 iris=mix(iris,[31,18,26],step(r,15,13))
 iris=lift(iris,30*oval(ix,iy-9,17,7),(.61,.75,1))
 ey=mix(sclera,iris,step(r,24,22))
 ey=mix(ey,[255,254,245],disc(ix+np.sign(x)*8,iy-9,5.7,5.9,.27))
 ey=mix(ey,[255,230,172],disc(ix-np.sign(x)*10,iy+9,2.6,2.6,.54))
 c=mix(c,ey,eye(top,bot,40.5))
 c=mix(c,[73,31,22],stroke(e-top-1.6,2.4+1.4*h,1)*step(abs(d),44,39))
 # broad swept pearl eyebrows
 u=(a-67)/46
 line=1554+9*(1-u*u)-5*u+2*np.sign(x)*(1-u)
 th=10*sat(1-u*u)**.48*(1-.32*u)
 c=mix(c,[148,58,25],.68*stroke(z-line+4,th+2,4)*step(abs(u),1.1,.93))
 row=z-line
 brow=mix([174,98,54],[255,239,185],step(row,-11,7))
 brow=lift(brow,8*sin(row*1.52+u*4)+13*bell((row-2)/2))
 c=mix(c,brow,stroke(row,th,.95)*step(abs(u),1,.92))
 # smile dimples and vermilion
 t=clip(a/68,0,1)
 hi=1437+8*t*t
 lo=1391+54*t**2.12
 c=mix(c,[173,69,46],.61*oval(a-65,z-1443,13,13))
 c=mix(c,[142,48,30],.61*stroke((a-71)+.027*(z-1438)**2,1.35,2.8)*bell((z-1438)/14))
 c=mix(c,[202,72,54],.87*stroke(z-lo+1,6*(1-t)+1,4)*step(a,68,56))
 c=lift(c,48*oval(x,z-lo+6,32,4))
 c=lift(c,-20*oval(x,z-1379,32,4))
 aperture=step(a,70,66)*step(z,lo-1.5,lo+1)*step(z,hi+1,hi-1)
 inner=mix([57,17,27],[145,43,43],step(z,1423,1391))
 tongue=mix([202,65,67],[255,142,113],step(z,1395,1408))
 tongue=lift(tongue,-27*oval(x,z-1407,4,6))
 inner=mix(inner,tongue,disc(x,z-1393,38,16,.15))
 teeth=1421+14*(a/57)**2+.000055*a**3
 teeth+=1.4*abs(sin(x*pi/19))**15
 tooth=mix([255,249,221],[198,144,109],step(z-teeth,5,17)+.52*t**3)
 tooth=lift(tooth,13*bell((z-teeth-4)/3))
 inner=mix(inner,tooth,step(z,teeth-1,teeth+1)*step(a,62,56))
 c=mix(c,inner,aperture)
 c=mix(c,[102,29,24],.84*oval(a-67,z-1443,5,4))
 # curled moustache with long strokes, tapered out toward cheek
 u=a/77
 center=1454-2*abs(np.sin(u*pi))+10*u**4
 width=14*sat(1-u*u)**.78*(.8+.25*step(a,0,14))
 dv=z-center
 shadow=stroke(dv+4,width+2,4)*step(u,1.04,.92)
 c=mix(c,[112,41,20],shadow*.72)
 v=dv/(width+3)
 cream=mix([161,91,48],[255,243,197],step(v,-1,.55))
 cream=lift(cream,14*bell((v-.12)/.44)-27*bell(x/7)+5*sin(22*v+7*u)+4*cos(37*v+5*u))
 cream=lift(cream,-28*oval(a-8,z-1467,29,8))
 c=mix(c,cream,stroke(dv,width,1.2)*step(u,1,.95))
 # warm button nose and nostrils
 r=((x/33)**2+((z-1484)/17)**2)
 c=mix(c,[183,69,40],.79*exp(-r)*step(z,1459,1476))
 c=mix(c,[245,120,78],.92*exp(-.6*r)*step(z,1464,1476))
 c=lift(c,-51*oval(x,z-1470,26,5))
 c=lift(c,24*oval(x,z-1492,26,11)+41*oval(x+5,z-1491,9,3.5))
 c=mix(c,[121,50,35],.94*disc(a-16,z-1474-.12*(a-16),5.1,2.6,.6))
 return c
def wave(x,y):
 # Cubic outlines of a breaking wave
 ctrl=[(-146,-3),(-94,-5),(-76,5),(-43,36),
   (-16,62),(3,85),(33,70),
   (54,62),(52,40),(41,39),
   (35,38),(31,46),(30,50),
   (12,48),(10,17),(49,3),
   (28,-5),(3,6),(-9,9),
   (-44,20),(-48,-14),(-146,-8)]
 pts=[]
 for i in range(0,len(ctrl)-1,3):
  a,b,c,d=np.array(ctrl[i:i+4])
  for t in np.arange(8)/8:
   pts.append(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)
 pts.append(ctrl[-1])
 # winding with soft edge
 sel=0
 for (u,v),(s,t) in zip(pts,pts[1:]+pts[:1]):
  if s==u:continue
  sel=sel+np.sign(s-u)*((x>=min(s,u))&(x<max(s,u)))*step(y-(v+(x-u)*(t-v)/(s-u)),-1.75,1.75)
 return abs(sel)
def shader(k,x,y,z,nx,ny,nz,ao,j,p,q,r):
 a=abs(x)
 # diffuse sky on smooth normals, cream key and marine bounce
 l=np.sqrt(nx**2+ny**2+nz**2)+1e-6
 nx=nx/l;ny=ny/l;nz=nz/l
 sunward=-.32*nx-.48*ny+.82*nz
 bounce=.65*ny+.74*nz+.16*nx
 light=.40+.52*sunward+.46*mx(bounce,0)-.98*ao
 light+=.13*step(nz,-.15,.2)
 glint=bell((nx+.4)/.39)*bell((nz-.49)/.34)
 edge=step(abs(nx),.78,1)*step(nz,-.41,.1)
 grain=sin(x*2.32+2*sin(z*1.7))*sin(1.27*z+3.6*y)
 def fabric(bright,shade,mid,t=light):
  c=mix(shade,mid,step(t,-.38,.65))
  return mix(c,bright,step(t,.45,1.3))
 def ivory(t):
  return fabric([255,250,211],[160,85,60],[244,200,151],t)
 if k in ('face','neck','chin','arm','ear','hand','digit','thumb','calf','foot','sole','nape'):
  if k in ['face','nape','chin']:
   f=step(y,8,-51)*step(z,1346,1392)
   light=light*(1-f)+f*(.48+light*.52-.24*step(z,1509,1581))
  if k=='neck':light-=.32
  if k=='arm':light=light+.025-.28*bell((z-717)/21)
  if k=='calf':light-=.58*step(z,421,500)
  if k in ['hand','thumb','digit']:light+=.04-.18*step(z,679,710)
  c=fabric([255,215,166],[122,57,52],[226,144,97],light)
  c=lift(c,11*edge+14*glint+1.5*grain)
  if k=='face':
   c=face(c,x,y,z,a,nx,ny,nz,ao)
   # swept silver temples
   line=133+15*step(z,1544,1482)+3*sin(z*.083)
   temple=step(a-line,-2,1)*step(z-abs(a-155)*.91,1481,1489)
   c=mix(c,[149,69,34],.5*step(a-line,-8,0)*step(z-abs(a-155)*.91,1473,1493))
   c=mix(c,lift(ivory(light),7*cos((a-line)*1.4)),temple)
  if k=='ear':
   c=mix(c,[228,112,75],.33)
   c=mix(c,[163,69,44],.87*step(j,1.35,2.7))
   c=lift(c,24*stroke(j-1.12,.24,.3)+25*oval(a-200,z-1453,13,12))
   c=lift(c,26*oval(y+34,z-1471,7,17)*step(j,2,3))
   c=mix(c,[194,121,78],step(y,0,21)*step(j,.35,-.66))
   c=mix(c,lift([205,147,93],11*sin(y*.22)),step(z,1493,1518)*step(j,.2,-.69))
   c=mix(c,lift([215,157,105],11*sin(z*.22)),step(y,-3,31)*step(j,.1,-.68))
   c=mix(c,[222,136,93],step(y,-12,-42)*step(j,.2,-.7))
   yy=y+11
   zz=z-1475
   dis=np.sqrt(((yy-.11*zz)/42)**2+(zz/44)**2)
   tone=mix([176,95,57],[244,199,137],step(zz,-18,38))
   tone=lift(tone,8*sin(y*.6+z*.14))
   c=mix(c,tone,step(dis,.86,1.09)*step(j,.39,-.5)*step(yy,-32,-14))
   c=lift(c,23*oval(yy+26,zz-8,5,18)*step(j,1,2)+9*oval(yy+36,zz+14,9,10))
   c=lift(c,-24*oval(yy+21,zz+6,7,9)*step(j,1.8,2.5))
  if k=='arm':
   c=lift(c,19*oval(a-235,z-1198,31,40)+13*oval(a-248,z-905,32,69))
   c=mix(c,[195,89,57],.29*bell((z-980)/28))
   c=lift(c,-15*oval(a-224,z-1157+.47*(a-246),40,11)*step(y,-36,-82))
   c=lift(c,10*oval(a-238,z-1095,31,46)*step(y,-25,-77))
   c=lift(c,-14*bell((z-988+.27*(a-263))/5)*bell((a-240)/32)*step(y,-14,-51))
  if k in ['thumb','digit','hand']:
   c=lift(c,8*bell((z-627)/17)-7*bell((z-618)/5))
   c=mix(c,[202,92,60],.26*step(z,635,577))
   if k=='digit':
    c=lift(c,10*bell((z-584)/14))
    for i,(ft,cen) in enumerate([(557,-40),(549,-12),(557,15),(570,40)]):
     u=q-cen
     dv=z-ft
     nail=disc(u,dv-9,6,7,.52)*step(r,8,1)
     c=mix(c,[252,190,151],nail*.68)
     c=lift(c,-12*bell((dv-26+u*.18)/2.8)*bell(u/7))
   if k=='hand':
    for a0 in [-33,-11,13,34]:
     c=lift(c,14*oval(q-a0,z-635,8,12)*step(r,1,-12))
   if k=='thumb':
    c=lift(c,24*oval(q+77,z-618,9,11)*step(r,19,7))
  if k=='calf':
   c=lift(c,16*oval(a-107,z-427,42,25)*step(y,10,-25))
   c=mix(c,[199,98,68],.28*bell((z-411)/32))
  if k=='foot':
   t=a-119+.143*y
   u=y+167-.004*(t+25)**2
   for x0 in [-27,-1,20,38]:
    line=t-x0+.09*u
    c=lift(c,-74*bell(line/3.3)*step(u,39,3)*step(z,7,19))
    c=lift(c,14*bell((line+6)/4)*step(u,40,17)*step(z,16,25))
   for x0,w in [(-41,9),(-14,7),(9,6),(28,5),(46,4)]:
    c=lift(c,32*disc(t-x0,u-10,w,7,.5)*step(z,19,32))
   c=lift(c,-24*bell((z-14)/5))
  if k=='sole':c=mix(c,[164,85,64],.75)
  if k=='nape':
   u=arctan2(x,y)
   s=u*13.7+1.3*sin(z*.04+u*3)-.013*(z-1430)+.7*sin(u*5)
   h=.16+.52*light-.32*step(j,11,15)+.23*bell((j-5)/3)
   hair=fabric([255,251,216],[145,77,49],[244,199,136],h+.19*sin(s)+.08*cos(2*s))
   hair=lift(hair,6*sin(7*s)+3*sin(11*s)+3*sin(17*s)+10*bell((j-6)/1.1))
   c=mix(c,[222,137,95],step(y,2,-42)*step(z,1390,1440))
   c=mix(c,hair,step(y+13*sin((z-1410)*.061)-6,-39,-14)*step(j,0,.9))
   c=mix(c,[213,148,93],step(z,1496,1516)*step(y,0,-34))
   c=mix(c,lift(ivory(light),6*cos(y*.76+z*.2)),step(z,1496,1516)*step(y,6,-49))
  if k=='face':
   c=mix(c,[221,139,94],step(a,134,163)*step(z,1516,1483)*step(z,1382,1428))
  return c
 if k=='crest':
  # flowing axial locks

  t=arctan2(q,p)+.4*sin(5*j)+1.13*j
  v=light*.6+.32*step(j,0,.52)-.25*bell(j/.21)-.15
  c=fabric([255,255,222],[133,72,46],[246,205,146],v)
  c=lift(c,(17*cos(t*4)+9*sin(8*t+.47)+6*cos(t*16)+2*cos(27*t))*step(j,0,.23)*step(j,1,.8))
  c=lift(c,20*bell((j-.47-.03*sin(t*4))/.11)+7*bell((j-.68)/.04))
  return c
 if k in ['visor','bill','billend']:
  t=light+.07
  if k=='visor':
   t+=.16*bell((j-2.63)/.29)-.25*bell((j-3)/.06)-.26*bell((j-1.2)/.34)
  c=fabric([91,207,251],[14,47,91],[19,134,190],t)
  if k=='visor':
   c=lift(c,17*stroke(j-2.85,.024,.027)-19*stroke(j-1.96,.07,.09))
   logo=sun((x-49)*1.31,(j-2.5)*54)*step(y,-80,-125)
   c=mix(c,[255,246,201],logo)
  if k=='bill':
   c=lift(c,26*stroke(j-2.22,.063,.085)+15*bell((j-1.9)/.16))
  return c
 if k=='band':
  c=ivory(light+.22+.10*grain)
  d=mn(abs(j-12),abs(j-13))
  c=lift(c,24*bell((d-.12)/.06)-29*bell((d-.21)/.046))
  return c
 if k=='jersey':
  # bias folds on front, shorter bunching toward the back
  front=step(y,8,-10)
  ss=x*(2*step(y,-64,64)-1)
  v=light-.45*bell((j-17)/.42)-.24*step(j,16,18)-.17*bell((j-4.98)/.11)
  v+=.25*oval(x,z-1137,136,68)+.09*bell((a-107)/34)
  v-=.11*step(a,107,162)*step(z,1129,1083)
  def fold(t,span,amt,width=11):
   return (bell((t+width)/width)-1.3*bell(t/(width*.68)))*span*amt
  v+=fold(z-(900+.21*ss+7*sin(ss*.02)),bell((ss-67)/95),.24)
  v+=fold(z-(924-.41*ss-.0016*ss**2),bell((ss+101)/73),.29,13)
  v+=fold(z-(996-.2*ss+7*sin(ss*.017)),bell((ss-122)/97),.34,14)
  v+=fold(z-(986+.31*ss-.0018*ss**2),bell((ss+138)/68),.17,10)
  v+=fold(z-(889-.42*ss),bell((ss+84)/67),.19,10)
  v+=fold(z-(1128+.32*(a-133)),bell((a-157)/28),.14,11)
  v+=.033*grain+.018*sin(x*1.7)*sin(z*1.51)
  c=fabric([255,134,73],[136,20,42],[237,62,42],v)
  c=lift(c,8*bell((j-17.7)/.16)+8*bell((j-16.75)/.1)-17*bell((j-16.92)/.09))
  # contrast binding, raglan stripes, lower chest band
  distance=mn(q,abs(j-10.5)*28)
  trim=mx(step(j,5.06,4.94),mx(step(q,13,9),stroke(j-10.5,.53,.045)))
  c=lift(c,-26*bell((distance-16)/3)-18*bell((j-5.13)/.14))
  panel=(a-72)-(1306-z)*.62
  stripe=stroke(panel,5,2)*step(z,1200,1240)*step(j,17,16.8)
  stripe=mx(stripe,stroke(j-16.65,.14,.075))
  t=light+.14-.31*bell((j-3.85)/.23)
  binding=ivory(t)
  binding=lift(binding,17*bell((distance-10)/2)-9*bell((distance-7)/1.4)+14*bell((j-4.77)/.1))
  c=mix(c,binding,mx(trim,stripe))
  logo=sun(x*.69,(z-1202)*.69)*step(y,68,95)
  c=mix(c,[255,234,181],.94*logo)
  return c
 if k in ['short','trunks']:
  side=arctan2(a-108,-y)
  outside=step(a,105,146)
  t=light-.56*step(z,766,853)-.62*step(a,60,4)*step(z,768,649)
  t+=.11*bell((a-99)/52)-.18*step(a,129,195)
  t+=.09*sin(side*6+z*.013)*step(z,719,541)
  t+=.032*grain
  def crease(line,amt,w=10):
   d=z-line
   return (bell((d-w*1.5)/(w*1.35))-bell(d/w))*amt
  t+=crease(729+.39*a,.32*oval(a-83,y+96,57,73))
  t+=crease(708-.48*a,.36*oval(a-50,y+76,48,52))
  t+=crease(812-.32*a,.24*bell((a-167)/51))
  t+=crease(722-.24*a,.29*oval(a-92,y-96,79,66))
  t+=crease(640+.32*a,.18*oval(a-163,y-76,63,85))
  t+=crease(553-.21*a,.16*bell((a-44)/29))
  c=fabric([185,61,72],[54,13,38],[126,26,56],t)
  c=lift(c,(14*bell((a-5)/2)-20*bell(a/3))*step(z,653,733))
  if k=='trunks':
   yy=z-497-5*sin(side)-2*sin(side*3)
   # wrap the surf print without a break at the inseam
   u=(side*98+46)
   dist=abs(y)*outside
   base=28+8*sin(2*side+.6)+3*sin(5*side)
   band=stroke(yy-base,10,2)
   c=mix(c,lift([224,83,62],(t-.52)*55),band)
   for off,flip in [(67,1),(345,-1)]:
    # local increasing from side seam towards inside
    v=(off-u+154)%(196*pi)-154
    if flip==-1:v=-v

    fade=step(abs(v),151,135)
    alt=flip*np.sign(x)
    v=v*alt
    hero=step(x*flip,-3,3)
    v+=np.where(hero>0,0,8)
    h=(yy-base)/(.73+.46*hero)
    # cinnamon swell and foam; contour of curling lip with droplets
    small=bell((v-81)/37)
    tide=9+21*small-9*bell((v-23)/33)
    c=mix(c,lift([255,136,68],(t-.56)*48),stroke(h-tide+6,7,1.8)*fade)
    crest=wave(v,h)*hero+stroke(h-27*bell((v+14)/49),6,2)*(1-hero)
    c=mix(c,lift([255,188,124],(t-.5)*51),crest*fade)
    inner=wave(v+2,h*1.2+5)*step(v,39,11)*crest*hero
    c=mix(c,lift([248,99,69],(t-.51)*48),inner*fade)
    c=mix(c,lift([255,178,105],(t-.45)*48),stroke(h-38*bell((v+17)/34),3.3,1.8)*step(v,21,-4)*step(v,-107,-80)*fade*hero)
    for xx,zz,rr in [(61,62,5),(48,80,6),(74,74,3)]:
     c=mix(c,lift([255,171,98],(t-.5)*50),disc(v-xx-.3*(h-zz),h-zz,rr*.92,rr*1.1,.45)*fade*hero)
   c=lift(c,-26*bell((yy-7)/2.2)+11*bell((yy-12)/2.2))
   c=lift(c,9*bell((yy-9)/1.7)*cos(side*91))
  stripe=outside*step(abs(y),10,6)
  c=lift(c,-22*outside*bell((abs(y)-11)/3))
  c=mix(c,ivory(t),stripe)
  return c
 raise Exception(k)

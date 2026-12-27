"""Surface painting in atlas space. The design painting supplies lead flecks,
knotted thongs and the noise of the brush. Tone and edge passes follow the cut."""
import numpy as np
from layout import pack
from math import pi
from rig import hero
from pathlib import Path
sin,cos=np.sin,np.cos
def sat(x):return np.clip(x,0.,1.)
def ramp(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def bell(x,w):return np.exp(-(x/w)**2)
def lerp(a,b,u):return a+(b-a)*u
def lookup(im,x,y):
 x=np.clip(x,0,im.shape[1]-1.001);y=np.clip(y,0,im.shape[0]-1.001)
 i=x.astype(int);j=y.astype(int)
 a=x-i;b=y-j
 if im.ndim==3:a=a[...,None];b=b[...,None]
 return lerp(lerp(im[j,i],im[j,i+1],a),lerp(im[j+1,i],im[j+1,i+1],a),b)
grain=np.random.default_rng(93).standard_normal((512,512))
def noise(x,y):
 return lookup(grain,x%510,y%510)
def paint(tag,u,v,ref,art,copy):
 if tag in copy:
  (x,y),(a,b)=copy[tag]
  old=lookup(ref,x+u*a-.5,y+v*b-.5)
  if tag=='face':return old*(1-.16*ramp(.26,.008,v))[...,None]
  if tag=='fringe':return old
 x=230*u;y=310*v
 n=noise(x+.17*y,y)
 fiber=noise(x*.72-.15*y,y*.12)
 wash=noise(x*.078-.022*y,y*.026)
 pat=n*3+fiber*3.1+wash*4.5+3.2*noise(x*.25,y*.13)
 # Pull the bristles across two scales, with interruptions from the paper.
 def stroke(q,d,w=.014,cover=.57):
  rag=noise(d*55,q*17)+.6*noise(d*104,q*48)+.54*noise(d*16,q*18)
  c=noise(d*13,q*180)+.75*noise(d*48,q*370)+.51*n
  return ramp(w*1.36,w*.09,abs(q+w*.24*rag)+.12*w*c)*ramp(.25-cover,1.01-cover,c+.23*rag+.46)
 def cut(z,w,a=1):
  return (27*bell(z-.02,w)-19*bell(z+.015,w*1.5)+21*bell(z-.005,.007))*a
 wood=0
 if tag in ('front','back'):
  front=tag=='front'
  # Compress the center of the painting gradually as the cloth turns away.
  q=(u-.5)*2;h=abs(q);c=sin(q*1.52)
  if front:
   yy=833-592*v
   cx=np.interp(yy,[233,358,528,682,837],[334,337,333,330,331])
   width=np.interp(yy,[233,358,528,682,837],[81,84,92,99,106])
   xx=cx-width*c*.95
  else:
   yy=830-585*v+3*ramp(.65,.92,v)+6*q*ramp(.61,.93,v)
   cx=np.interp(yy,[235,365,490,685,836],[1212,1213,1217,1219,1220])
   width=np.interp(yy,[235,393,630,840],[83,83,95,111])
   xx=cx+width*c*.94
  rgb=lookup(art,xx,yy)
  tone=rgb[...,1]
  # Keep the portrait of the two panels, with a warm paper wash.
  base=98+10*noise(6*q+v*1.7,v*3)+6*wash
  val=lerp(50+.89*tone,base,ramp(.68,.915,h))+.72*pat
  val+=5*q+5*bell(q-.48,.24)-24*ramp(.42,.96,h)
  val+=6*bell(h-.77,.082)-9*bell(h-.93,.07)
  val+=8*ramp(.16,-.05,v)+3*fiber
  val=lerp(val,75+.76*pat+5*wash,ramp(.933,.988,v))
  val-=5*bell(v-.941,.056)
  # The dark edge of a broken plane follows its long, raking brush stroke.
  for vc,sl,r in ([(.43,.165,.92),(.168,.155,.55),(.804,.14,.6)] if front else [(.55,.175,.67),(.269,-.189,.41)]):
   plane=v-vc-sl*q
   val+=r*bell(q,.72)*(17*bell(plane-.029,.048)-17*bell(plane+.017,.036))
  val-=17*bell(v-.018,.006)
  val+=stroke(v-.006,u,.005,.40)*96+18*stroke(v-.026,u,.005,.49)
  if not front:
   # Leather bindings, with the contact shadow under each hand-tied knot.
   knot=np.maximum.reduce([bell(yy-vv,11) for vv in (265,320,376)])*ramp(.26,.19,h)
   val=lerp(val,16+.32*pat,ramp(.045,.012,h)*(1-.87*knot))
   val=lerp(val,15+.33*pat,ramp(.602,.522,v)*ramp(.056,.024,h))
   val=lerp(val,1.36*tone+pat*.6-9,knot)
   val+=6*bell(h-.078,.025)
  if front:
   val+=ramp(120,184,tone)*7
  val=np.maximum(12,val)
 elif tag=='hood':
  q=2*u-1;h=abs(q)
  # Long slant of the nap starts at the front and turns over the crown.
  a=v+.28*q+.07*sin(q*4+2*v)
  tooth=6*noise(34*a,q*5)+5*noise(a*93,q*6)+4*noise(53*q,85*v)
  val=104+10*bell(q+.18,.55)-22*h+tooth+pat*.62
  val+=35*bell(v-.435+.13*q,.25)*bell(q+.19,.61)
  val-=18*bell(v-.24-.115*q,.09)*ramp(.25,.68,h)
  val+=17*bell(a-.412,.125)*bell(q+.21,.52)
  val+=13*stroke(a-.37,q,.089,.57)*bell(q+.2,.39)
  # Refracted planes kept broad, including the dark fold behind each ear.
  val-=15*bell(q+.84-.14*sin(v*6),.13)*ramp(.1,.29,v)
  val-=12*bell(q-.74+.13*sin(v*5),.10)*ramp(.1,.29,v)
  val+=12*bell(q-.61+.24*(v-.9),.17)*bell(v-.85,.25)
  val+=20*bell(v-.707+.21*q*q,.095)*bell(q+.22,.56)
  val+=8*noise(19*(v+.2*q),4*q)*bell(v-.50,.36)
  # The light crosses the back of the hood on a bias down to the nape.
  arc=.92-v+.31*q-.025*sin(q*6)
  val+=33*bell(arc,.068)*bell(q-.35,.33)*ramp(.60,.86,v)
  val-=21*bell(arc-.124,.12)*ramp(.57,.87,v)
  emp=bell(v-.76,.27)*bell(q,.78)
  val+=emp*12*noise(21*(v-.53*q),q*6)
  val-=15*ramp(.37,.87,h)
  val+=15*stroke(a-.501,q,.16,.48)*bell(q+.17,.56)
  val=lerp(val,79+4*wash+4*fiber+pat*.65+17*bell(q-.43,.2),ramp(.91,1,v))
  val+=23*bell(v-.071,.023)-11*bell(v-.158,.048)
  val+=9*noise(56*(v-.28*q),q*19)+5*noise(107*v-31*q,36*q)
  val=lerp(16+pat*.38,val,ramp(.025,.06,v))
 elif tag=='nape':
  val=78+.73*pat+4*v+6*noise(19*v-8*u,u*5)
  val+=28*bell(v-.17-.75*u,.16)*ramp(.85,.33,u)
 elif tag in ('lip','collar'):
  val=81+pat*.81+5*cos(u*6*pi)+6*v
  if tag=='lip':val=lerp(14+pat*.44,val,ramp(.21,.96,v))
  else:val-=36*ramp(.22,.68,v)
 elif tag=='lining':val=12+5*wash+3*fiber+4*u
 elif tag=='yoke':
  # Scallop softly catches a rubbed edge. The shoulder is a single
  # expanse, brushed from the nape down to the shallow points.
  q=2*((2*u)%1)-1;h=abs(q)
  a=(v-.225)/.775
  dd=a-.46*q
  sc=dd+.12*sin(q*5)
  val=102+pat*.88+6*noise(30*dd,u*14)+5*noise(51*dd,u*9)
  val+=16*bell(q+.55,.36)+14*bell(q-.66,.24)
  val+=24*bell(dd-.14,.165)*bell(q-.29,.46)
  val+=15*bell(dd-.36,.19)*bell(q+.45,.22)
  val-=19*bell(q+.19+.24*a,.25)-10*bell(q+.39+.24*a,.13)
  val-=24*bell(a-.82,.37)*bell(q,.64)
  val+=8*noise(29*sc,7*q)+6*sin(q*8-3*v)
  # A broad oblique brush laid across the pleat-free cape.
  # Pull the brush sample around the shoulders along the arched cut.
  back=u<.5
  loc=np.interp(h,np.arange(15)/14,[0,13,26,39,52,65,78,90,102,113,125,133,139,142,143])
  edge=np.interp(loc,[0,13,26,39,50,62,77,91,104,115,126,136,144],
                 [204,207,216,225,232,233,226,217,210,210,213,220,231])
  xx=np.where(back,1206,337)-np.sign(q)*loc*(1-.15*sat(a))
  yy=edge-5-82*sat(a)-np.where(back,0,7+7*bell(loc-57,27))
  ink=lookup(art,xx,yy)[...,1]
  # Avoid sampling paper outside the silhouette.
  support=ramp(.94,.61,h+.38*sat(a))*ramp(1,.53,a)
  ink=np.minimum(ink,121.)
  support*=1-(1-back.astype(float))*ramp(.39,.66,a)
  val=lerp(val,41+ink*1.03+pat*.63,support*.84)
  val+=9*noise(37*u+1.6*a,6*a)+5*noise(113*u-14*a,7*a)
  val-=16*bell(a-.70+.29*q,.32)*bell(q-.11,.54)
  val+=18*bell(a-.31+.44*q,.126)*bell(q+.35,.34)
  side=99+8*wash+9*noise(21*a-2*cos(6.28*u*2),13*sin(12.56*u))+pat*.85
  side+=18*bell(a-.42,.24)
  val=lerp(val,side,ramp(.68,.97,h))
  val=lerp(val,83+pat*.69+3*wash,ramp(.76,1,a))
  val+=8*bell(a-.041,.044)-8*bell(a-.1,.018)
  val+=73*stroke(v-.235,u*3,.013,.52)+16*stroke(v-.249,u*3,.011,.29)
  under=62+pat*.69+7*cos(u*26)-40*ramp(.01,.132,v)
  under=lerp(74+pat*.81+5*wash,under,ramp(.0,.136,v))
  under+=15*bell(q,.38)*ramp(.154,.03,v)
  under=lerp(under,15+pat*.3,back*ramp(.039,.011,h))
  val=lerp(under,val,ramp(.217,.234,v))
  val+=4*noise(227*u+v*19,v*14)+4*noise(u*169,v*74)
  # The oblique bend at the nape travels from the crown into the cape.
  crease=q-.24-.55*(1.-a)
  shade=bell(crease,.21)-.58*bell(crease+.21,.18)
  val+=back*shade*31*ramp(.335,.926,a)
  val+=back*bell(q+.48+.36*(a-.38),.14)*16*bell(a-.4,.31)
  val-=12*bell(h-.978,.14)*ramp(.33,.44,v)
  # Join the back slit to the centre of the cape underside. Match the
  # values of the first row to the folded transition above the armholes.
  edge=70+5*wash+pat*.72
  edge=lerp(edge,17+pat*.2,back*ramp(.026,.006,h))
  val=lerp(val,edge,ramp(.101,.012,v))
  val=lerp(val,99+8*noise(31*a,41*a)+11*bell(a-.43,.22),ramp(.931,1,h)*ramp(.25,.38,v))
 elif tag=='neck':
  val=82+pat*.9+8*noise(21*u-6*v,8*v)-13*ramp(.28,.73,v)
  q=4*(u-.25)
  val+=34*bell(q-.26+.24*v,.21)-19*bell(q-.04+.24*v,.19)+6*noise(72*u+6*v,14*v)
 elif tag.startswith('sleeve') or tag.startswith('glove'):
  sleeve=tag.startswith('sleeve');s=1 if tag.endswith('R') else -1
  q=u-.5625 if sleeve else u-.5
  a=cos(q*2*pi);h=abs(q)
  mid=103+13*a+pat*.95+7*noise(x*.06+y*.015,y*.019)+12*bell(h-.19,.08)
  if sleeve:
   val=mid-39*ramp(.39,-.01,v)
   val+=cut(v-.35-.135*sin(q*11+s),.083,.84)+cut(v-.66+.124*sin(q*10+s),.11,.78)
   val+=8*noise(v*17-11*q,3*q)-18*bell(v-.489+.16*sin(q*11+s),.1)
   val=lerp(val,88+.73*pat+12*a,ramp(.80,.98,v))
   val-=18*ramp(.89,.99,v)
  else:
   cuff=44+8*a+pat*.68+5*noise(14*q-v,3*v)+8*bell(q+.19,.087)-9*bell(q-.145,.066)
   cuff+=10*bell(q-.11,.081)*ramp(.91,.53,v)-7*bell(q+.09,.056)
   cuff+=cut(v-.88+.044*sin(q*12+s),.051,.54)
   cuff-=20*bell(v-.35,.047)+6*bell(v-.429,.019)
   cuff+=54*bell(v-.396,.012)+84*stroke(v-.396,u,.011,.55)
   ext=mid-24*ramp(.14,0,v)+cut(v-.202-.061*sin(q*10),.075,.9)
   ext-=39*ramp(.254,.35,v)
   val=lerp(ext,cuff,ramp(.283,.337,v))
 elif tag.startswith('fist') or tag.startswith('palm'):
  val=11+old[...,1]*.24+pat*.49
  if tag=='fistR':
   wear=((u-.235-.088*(v-.28))/.096)**2+((v-.276)/.209)**2+.13*fiber+.10*n
   val=lerp(val,old[...,1]*.72+42+pat,ramp(1.17,.85,wear))
   val-=13*bell(wear-1.1,.14)
 elif tag=='seat':val=37+.6*pat+9*v
 elif tag.startswith('pants'):
  q=u-5/12;h=cos(q*2*pi)
  val=37+pat+9*h+7*noise(x*.07,y*.02)+11*bell(q-.21,.08)
  val+=cut(v-.425+.056*sin(q*10),.049,.69)+cut(v-.59-.043*sin(q*10+1.4),.051,.9)
  val-=16*bell(v-.792,.041)
  val+=17*bell(q-.03*sin(18*v),.085)
  gaiter=80+15*h+pat+7*noise(y*.24-.14*x,x*.06)
  gaiter+=cut(v-.865+.02*sin(10*q),.025,.94)+cut(v-.96-.023*sin(q*16),.039,.86)
  gaiter+=13*bell(v-.843,.016)
  val=lerp(val,gaiter,ramp(.816,.839,v))
 elif tag.startswith('shoe'):
  t=2*pi*(u-2/12);l=cos(t)
  val=31+pat*.7+14*sin(t+.63)+13*bell(v-.36,.13)
  val+=cut(v-.35+.061*sin(t*3),.082,.67)+56*stroke(v-.49+.045*cos(t*4),u,.024,.3)
  val-=23*bell(v-.625,.045)
  val+=84*stroke(v-.58,u,.019,.41)+57*stroke(sin(t-.85),v,.082,.54)
  wood=ramp(.66,.69,v)
  sole=151+24*sin(t+.63)+1.28*pat+7*noise(x*.03,y*.26+.1*sin(t*6))-45*ramp(.85,.995,v)-20*bell(v-.727,.041)
  val=lerp(val,sole,wood)+84*stroke(v-.695,u,.028)
  cool=0
 elif tag.startswith('sole'):val=66+8*sin(25*v)+pat;cool=0
 elif tag=='flyR':
  val=36+.7*pat-9*u
  val-=24*bell(v-.50+.051*u,.031)
  val+=31*stroke(v-.54+.051*u,u,.015,.55)
 else:val=19+pat*.47+7*u
 val=np.clip(val,9,239);c=sat(1-abs(val-76)/115)
 return np.stack([val+4*c+4*wood,val,val-4*c-9*wood],-1)
def dome(m,key,u,v,rgb,art):
 # Brush across the nape and hood using one continuous projection in 3-space.
 mask=m.tags==key
 p=np.zeros((*v.shape,3))
 uv=m.uv[mask]*[u.shape[1]-9,u.shape[0]-9]+4
 for tri,points in zip(uv,m.p[m.f[mask]]):
  x,y=np.floor(tri.min(0)).astype(int);X,Y=np.ceil(tri.max(0)).astype(int)
  jj,ii=np.mgrid[y:Y+1,x:X+1]
  b=(np.stack([ii,jj],-1)-tri[0])@np.linalg.inv(tri[1:]-tri[0])
  sel=(b.min(-1)>=-1.e-6)&(b.sum(-1)<=1.000001)
  p[jj[sel],ii[sel]]=points[0]+b[sel]@(points[1:]-points[0])
 if key=='hood':
  p[:4]=p[4];p[-4:]=p[-5];p[:,:4]=p[:,4:5];p[:,-4:]=p[:,-5:-4]
 x,y,z=np.moveaxis(p,-1,0)
 q=1206.+.451*x
 t=13+(1800-z)*.534
 ref=lookup(art,q,t)[...,1]
 a=ramp(-54,-112,y)*ramp(1777,1733,z)
 # The nape crease and low brush on the crown come from the drawing.
 bias=(z-.86*x)*.011
 base=46+np.clip(ref,24,122)*.93
 grain=6*noise((x+z*.43)*.48,bias*3)+5*noise(q*.57,t*.61)
 base+=grain
 base+=9*bell(z-1612-.84*x,24)*bell(x+43,51)
 return lerp(rgb,(base[...,None]+[4,0,-4]),a[...,None])
def atlas(models,ref,art):
 layout=pack()
 img=np.zeros((768,768,3))+25
 for m in models:
  m.map=np.zeros_like(m.uv)
  for key in set(m.tags):
   x,y,w,h,rot=layout[key];mask=m.tags==key
   uv=m.uv[mask]*[w,h];m.map[mask]=[x,y]+(uv[...,::-1] if rot else uv)
   vv,uu=np.mgrid[-4:h+5,-4:w+5]
   pix=paint(key,sat(uu/w),sat(vv/h),ref,art,m.copy)
   if key in ('hood','nape'):pix=dome(m,key,uu,vv,pix,art)
   if rot:pix=pix.transpose(1,0,2)
   a=int(y)-4;b=int(x)-4;img[a:a+pix.shape[0],b:b+pix.shape[1]]=pix
 return np.uint8(np.clip(img,0,255))

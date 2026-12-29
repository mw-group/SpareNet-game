"""Finish layers, object-space paint, oxide bloom and microrelief at atlas resolution."""
import numpy as np
from math import pi
from numpy import abs,maximum as mx,minimum as mn,exp,sin,cos,sqrt
def sat(x):return np.clip(x,0.,1.)
def col(x):return np.asarray(x)[...,None]
def gauss(x,w):return exp(-(x/w)**2)
def box(x,y,w,h,r=.4):
 u,v=abs(x)-w+r,abs(y)-h+r
 return mn(mx(u,v),0)+np.hypot(mx(u,0),mx(v,0))-r
def band(x,d):return (x+d/2)%d-d/2
def noise(x,y,z,d):
 # Smoothed random field tile, independent of UVs
 q=np.stack([x,y,z],1)/d
 f=np.floor(q);i=f.astype(np.int32) % 64
 a,b,c=((q-f)**2*(3.-2*(q-f))).T
 u,v,w=i.T
 s,t,r=(i.T+1)%64
 def lerp(a,b,c):return a+(b-a)*c
 return lerp(lerp(lerp(grid[u,v,w],grid[s,v,w],a),lerp(grid[u,t,w],grid[s,t,w],a),b),lerp(lerp(grid[u,v,r],grid[s,v,r],a),lerp(grid[u,t,r],grid[s,t,r],a),b),c)
grid=np.random.default_rng(425).standard_normal((64,64,64)).astype('f')
paints={}
def loadpaint():
 import bpy,os
 for name in ['grind','oxide','resin','twill','patina']:
  im=bpy.data.images.load(os.path.abspath('art/'+name+'.png'))
  im.colorspace_settings.name='Non-Color'
  w,h=im.size;raw=np.empty(w*h*4,'f');im.pixels.foreach_get(raw)
  paints[name]=raw.reshape(h,w,4)[:,:,:3].mean(axis=-1)*255
  bpy.data.images.remove(im)
 for name,x,y in [('chip',0,1),('mark',1,1),('dust',0,0),('folds',1,0)]:
  tex=paints['patina'];w=len(tex)//2
  paints[name]=tex[y*w+12:y*w+w-12,x*w+12:x*w+w-12]
def sample(name,u,v):
 # mirrored sampling of the secondary weathering patches avoids cut lines
 im=paints[name]
 def addr(a,n):return abs((a.astype('i')+n)%(2*n)-n)
 return im[addr(v,len(im)-1),addr(u,im.shape[1]-1)]
rng=np.random.default_rng(923)
def surface(part,P,E,C,ao,labels):
 x,y,z=P.T;ax=abs(x)
 cloud=noise(x,y,z,16).astype('f')
 oil=noise(x,y,z,6.7).astype('f')
 grit=noise(x,y,z,2.03).astype('f')
 grain=noise(x,y,z,.51).astype('f')
 speck=rng.standard_normal(len(P),dtype='f')
 v=(z+.72*x)*9.36
 u=(y-.58*x)*9.36
 rolled=sample('oxide',u+185,v+75)-43
 ground=sample('grind',u*.96+240,v+378)-70
 finger=sample('mark',u+.33*v,v-.25*u+225)-73
 chips=sample('chip',u-.29*v,v+.25*u+300)
 abrasion=sat((chips-54)*.018)
 mask=grain*.67+speck*.37+grit*.56+.27*oil
 dust=sat(.16*cloud+.14*oil+.22*grit+.18*grain-.18)
 metal=np.full_like(x,.70);rough=np.full_like(x,.455)
 base=np.tile(np.array([54.,59.,67.],'f'),(len(x),1))
 tint=np.ones_like(x);ink=np.zeros_like(x)
 bump=np.zeros_like(x)
 plastic=np.zeros_like(x);fib=np.zeros_like(x);brass=np.zeros_like(x)
 wear=E.copy();cut=C.copy()
 def blend(color,strength):
  t=col(sat(strength))
  base[:]=base*(1-t)+t*color
 def add(a):ink[:]+=a
 def dark(k):tint[:]*=1-sat(k)
 def edge(a):wear[:]=mx(wear,a)
 def valley(a):cut[:]=mx(cut,a)
 def height(a):bump[:]+=a
 def seam(d,zone=1,w=.9):
  t=d/w+mask*.027
  a=gauss(t,.34)*zone
  dark(a*.72+.19*gauss(t,1.17)*zone)
  height(-a*.91)
  edge(zone*gauss(abs(t)-.65,.31)*.47)
  valley(a*.58)
 def roll(d,zone=1,w=1.,lift=1.):
  t=d/w+.033*mask
  height(sat(.5-t)*zone*lift)
  dark(zone*(.39*gauss(t-.38,.69)+.22*gauss(t,1.6)))
  edge(zone*gauss(t+.54,.37)*.78)
 def mill(d,zone=1,depth=.38,w=.95):
  t=d/w+.026*mask
  height(-sat(.5-t)*zone*1.28)
  dark(zone*(depth*sat(.25-t)+.32*gauss(t+.36,.65)))
  edge(zone*gauss(t-.32,.42)*.74)
 def screw(u,v,r,a=0,zone=1,slot=True):
  t=np.hypot(u,v);q=t/r
  ring=gauss(q-.98,.10)
  dark((.79*ring+.26*gauss(q-1.03,.29))*zone)
  edge(zone*mx(gauss(q-1.15,.081)*.66,gauss(q-.76,.1)))
  height(zone*(.86*sat((.9-q)*6)-1.1*ring))
  add(zone*sat((.88-q)*7)*(11+2*sin(19*t)))
  metal[:]+=zone*sat(1-q)*.31
  rough[:]-=zone*sat(1-q)*.16
  if slot:
   d=box(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),r*.71,r*.141,r*.065)
   mill(d,zone,.79,w=.47)
  else:
   mill(t-.407*r,zone,.74,.45)
 def polymer(zone):
  plastic[:]=mx(plastic,zone)
  blend([48,71,68],zone)
  metal[:]*=1-zone*.985
  rough[:]+=.134*zone
 def enamel(color,zone):
  blend(color,zone)
  metal[:]*=1-zone*.95
  rough[:]+=.082*zone
  height(.24*zone)
 if part=='receiver':
  top=sat((z-99)*.42);side=sat((ax-14)*.25)
  guard=mx(mx(136-y,y-274),z-76.17)
  polymer(sat(.5-guard))
  seam(guard,w=1.3)
  seam(y-265.9,plastic);seam(y-146,plastic)
  seam(z-49.72,plastic*sat((ax-18)*.3),.69)
  # diagonal louvres, deep soot at the floor
  dist=y-169
  a=np.clip(np.round(dist/15),0,5)
  vv=z-62.2;uu=dist-15*a
  vent=box(uu*cos(.55)+vv*sin(.55),vv*cos(.55)-uu*sin(.55),3.6,10.9,3.49)
  dark(sat(-vent*.76)*side*.52)
  edge(gauss(vent-.15,.37)*side*.71)
  screw(y-256,z-64,3.95,.82,side);screw(y-154,z-59,3.11,-.42,side,False)
  # twin swages, welds and a narrow depressed spine
  roll(box(y-113,x,156,7.42,3.1),top,.76)
  mill(box(y-127,x,122,3.32,2.82),top,.265,.82)
  seam(ax-4.18,top*sat(y+53)*sat(274-y),.59)
  for a in [-45,-6,255]:screw(y-a,x,2.38,.46,top,False)
  # chipped inventory stripe over the crown
  stripe=abs(y+6.2+(mn(z,106)-82)*.61)-8.62
  coat=sat(.53-stripe+grain*.31)*sat(z-74.65+mask*.34)
  coat*=sat(2.37+mask*1.19+.48*cloud-1.26*E-3.4*abrasion)
  enamel([212,142,47],coat)
  add(-coat*gauss(stripe+1.08,.37)*7.3)
  dark(.16*gauss(y+52,4))
  seam(y+53.4,w=1.15);seam(y+58,w=.9)
  seam(y-276.4);seam(y-287.7)
  left=sat((-x-14)/3)
  mill(box(y-73,z-98,9.45,1.38,1.24),left,.53,.68)
  channel=box(y-155,z-86.95,99.5,7.7,5.4)
  dark(left*sat(-channel-2.28)*.52)
  edge(gauss(channel+1.2,.52)*left*.63)
  seam(channel,left,.64)
  add(left*sat(-channel-3)*gauss(z-84.9,.43)*89)
  roll(box(y-124,z-87,34,2.3,2.16),left,.74)
  add(left*sat(-channel-3.56)*sat(154-y)*gauss(z-87.2,2.08)*(29+ground*.46))
  # Horizontal machining on the two lips, inset flats over the tube.
  add(sat(-channel)*left*gauss(abs(z-86.95)-5.7,.33)*18)
  for j in (37,193):
   d=box(y-j,ax-13.45,13.7,1.74,1.52)
   mill(d,top,.26,.68)
   add(top*sat(-d)*ground*.66)
  for j in (22.3,231.6):
   screw(y-j,ax-17,1.96,-.47,sat((z-98)*.45),False)
  polish=gauss(ax-13.6,3.5)*sat((z-98)*.45)*sat(y+48)*sat(272-y)
  add(polish*(ground*.41+5.3))
  rough[:]-=polish*.06
  # fine parallel guide grooves
  for h in [69.3,73.16]:
   mill(box(y-44,z-h,84,1.14,1.08),side,.27,.59)
  seam(y-132,(z<75)*side)
  screw(y+36,z-84,4.55,-.73,side)
  screw(y-47,z-84,3.15,.45,side,False)
  screw(y-282,z-79,4.4,.28,side)
  right=sat((x-16)*.65)
  seam(box(y-90.5,z-86.5,31.2,9.23,3.56),right)
  mill(box(y-192,z-86.4,53.36,4.34,4.13),right,.31)
  dark(((labels=='portfloor')|(labels=='port'))*.75)
  # Quarter-turn cap. The exposed rear is especially visible when aiming.
  end=sat(-y-55)*sat((z-81)*.28)
  seam(y+67)
  seam(ax-5.56,end,.65)
  screw(ax-11.65,y+60.8,2.29,.82,end,False)
  retainer=box(x,y+62,3.38,2.93,1.16)
  mill(retainer,end,.34,.68)
  height(end*sat(-retainer)*sin(3.84*x)*.33)
  add(end*sat(-retainer)*sin(3.84*x)*8)
  add(end*gauss(y+65,1.46)*9)
  screw(x,z-71,7.2,-.28,sat(-72-y),False)
  seam(box(x,z-78,11,10,3.5),sat((-y-73)*2))
  # hand-oil traces on the left shoulder below the rib
  rub=sat(gauss(y-66,43)*gauss(z-96,8)*left+gauss(y-159,27)*gauss(z-94,7)*left)
  rough[:]+=rub*(.006*finger-.079)
  add(rub*finger*.29)
 elif part=='frame':
  grip=mx(y-16-.27*z,z-28-mn(0,y+19)*.22)
  polymer(sat(.52-grip));seam(grip,w=1.28)
  side=sat((ax-9)/4)
  g=y-.345*z+10
  ins=box(g,z+17,15.45,36,9)
  mill(ins,side,.13,.96)
  knurl=sin(x*4.2+z*3.5)*sin(x*4.2-z*3.5)
  for h in [-31,-19,-7,5]:
   u=y+10-h*.345;v=z-h
   d=box(u*cos(.333)+v*sin(.333),v*cos(.333)-u*sin(.333),13.1,3.1,2.83)
   dark(side*sat(-d)*.41)
   edge(side*gauss(d,.58)*.51)
  heel=z+58-.16*(y+12)
  seam(heel,y<12,1.26);blend([30,32,34],sat(-heel))
  screw(g,z+46.6,3.94,.59,side)
  strap=sat(13-ax)*sat((-z-5)/8)*sat((z+57)/6)
  height(strap*knurl*.42);add(strap*(knurl*13-8))
  under=(abs(z-15)<.3)*(y>75)
  well=box(x,y-102,13.6,21.9,3.1)
  mill(well,under,.84,.71)
  seam(y-74,side*(z<57));seam(z-21,side*(y>74));seam(z-55,side)
  for h in [30,40]:roll(box(y-102,z-h,20.34,3.14,3),side,1.17,.27)
  screw(y-57,z-48.4,4,.35,side,False);screw(y+29,z-47,4.8,-.48,side);screw(y-119,z-49.6,3.29,.59,side,False)
  u=y+.5;v=z-44.8
  seam(np.hypot(u,v)-7.42,side)
  a=u*.95-v*.312;b=u*.312+v*.95
  d=box(a-7,b,11,3.44,3.33)
  roll(d,side);height(sin(a*4)*side*sat(-d)*sat(a-8)*.41)
  screw(u,v,3.44,-.16,side)
  enamel([190,62,37],sat(1.82-np.hypot(y-15,z-50))*side)
  enamel([222,201,147],sat(1.78-np.hypot(y+8,z-35))*side)
 elif part=='magazine':
  blend([52,58,65],1)
  s=5+299*np.arctan2(9.85-z,401-y)
  u=299-np.hypot(401-y,9.85-z)
  side=sat((ax-8)*.43)
  for c in [-12,12]:
   d=box(u-c,s-72,4.3,58,4.28)
   dark(sat(-d*.66)*side*.41);edge(gauss(d,.41)*side*.58)
  roll(box(u,s-72,4.37,58,4.33),side,.91,.12)
  seam(s-138,w=1.38);seam(s-6);seam(s-134,w=.81)
  for c in range(25,126,20):screw(u,s-c,1.62,0,side,False)
  add(gauss(s-12,5)*15-gauss(s-28,14)*6)
  lip=labels=='lip'
  blend([26,27,29],lip)
  brass=box(x,y-102,5.9,16,5.85)
  blend([163,111,52],lip*sat(.6-brass))
  height(lip*sat(-brass)*(.5+1.22*cos(x*.26)))
  seam(y-111,lip*sat(-brass))
  edge(lip*gauss(abs(x)-7.67,.46))
  # Drawn longitudinal joint and twin witness scratches below the well
  spine=sat((8-ax)*.5)*sat(s-6)*sat(137-s)
  roll(box(x,s-72,3.02,60.7,2.4),spine,.81,.31)
  seam(ax-4.35,spine,.59)
  add(spine*gauss(ax-2.6,.46)*22)
  seam(box(x,y-135,9,14,6),labels=='base')
 elif part=='stock':
  side=sat((ax-5)*.25)
  seam(y+97,w=1.5);seam(y+92,w=.72)
  screw(y+86.4,z-65.7,8,.41,side,False)
  screw(y+86.4,z-65.7,3.63,-.56,side)
  lock=sat((z-78)*.5)*sat(y+97)
  mill(box(x,y+82,8.8,4.1,2.6),lock,.58,.86)
  roll(box(x,y+82,6.8,2.35,1.52),lock,.74)
  height(sin(x*2.84)*lock*sat(6-ax)*sat(2-abs(y+82))*.43)
  for u,v,w,h,angle in [(-195,67.5,75,8.6,-.083),(-188,-1.46,111,7.84,.418)]:
   a=(y-u)*cos(angle)+(z-v)*sin(angle);b=(z-v)*cos(angle)-(y-u)*sin(angle)
   d=box(a,b,w*.5,h*.5,h*.48)
   dark(side*sat(-d)*.39);edge(gauss(d,.63)*side*.52)
  pad=y+248+z*.093
  seam(pad,w=1.6);enamel([32,32,34],sat(-pad));seam(pad+4,w=.91)
  rough[:]+=.196*sat(-pad)
  height(sin(z*1.7)*sat(-pad-3)*.41)
  # ochre webbing, with a fraying bias-cut selvage
  t=y+.141*(z-56)+sin(z*.32)*.37+sin(x*.61)*.33
  fabric=mx(t+102,-t-156+mx(51-z,0)*.94)
  fib=sat(.52-fabric+grain*.59)
  fray=band(t+.22*oil+1.6,13.24)
  weave=sample('twill',13.25*t,(x+z)*11.75)-88
  folds=sample('folds',t*10.8+338,10*(x+z))-108
  enamel([134,92,51],fib)
  rough[:]+=.235*fib
  add(fib*(weave*.73+folds*.36+7.5*sin(t*.47)+grit*5))
  height(fib*(weave*.012+folds*.006+sin(t*.47)*.68))
  dark(gauss(fabric-.8,1.3)*.52);seam(fray,fib*.78,1.03)
  dark(fib*gauss(fray+2,1.5)*.22);add(fib*gauss(fray-1.13,.76)*34)
  dark(fib*sat((60-z)/45)*.42)
 elif part=='handle':
  r=np.hypot(y-156,z-89);theta=np.arctan2(z-89,y-156)
  blend([62,61,58],1);metal[:]=.83
  k=sin(theta*18+.1+x*2.62)+sin(theta*18-x*2.62)
  zone=sat(mn(-x-36,x+47.5)*1.7)
  add((k*16+9)*zone);height(k*.45*zone)
  edge(sat(k-.94)*zone)
  for j in [31,35,47]:seam(x+j,w=.69)
  seam(r-6,x<-48)
  screw(y-156,z-89,4.11,-.7,x<-49)
 elif part=='crown':
  r=np.hypot(x,z-82)
  blend([46,49,56],1)
  dark(.92*sat(9.4-r)*sat(y-311))
  dark(.44*np.char.startswith(labels,'window'))
  for j in [296,313,318,354]:seam(y-j,w=.83)
  seam(r-9.8,y>358)
 elif part=='backsight':
  blend([44,48,56],1)
  rear=labels=='face0'
  v=z-116.5
  mill(box(x,v,9.86,4.04,3.15),rear,.37,.69)
  screw(ax-13.43,v,2.28,-.64,rear)
  windage=rear*sat(9.5-ax)
  ticks=gauss(band(x,1.93),.14)*sat((1.32+.88*gauss(ax,.92)-abs(z-121.89))*3.9)*windage
  add(56*ticks);height(-.42*ticks)
  ribs=(.5+.5*sin((z-114)*4.73))*rear*sat(z-123)*sat(ax-4.2)*sat(10.7-ax)*sat(131.8-z)
  height(.32*ribs);add(14*ribs)
  add(18*sat(1.16-abs(v))*sat(6-ax)*rear)
  seam(z-110,w=.77);seam(z-121.86,(ax>5)*.77,.76)
  dot=np.hypot(ax-7.41,z-127.47)
  dark(gauss(dot-1.48,.31)*.8*rear)
  edge(gauss(dot-1.98,.2)*rear)
  roll(box(x,v,6.7,1.57,1.35),rear,.55)
  height(.29*sin(6.53*x)*rear*sat(1.72-abs(v))*sat(5.8-ax))
  seam(y+30,sat((112-z)*.5));screw(y+26,z-116,3.74,.73,ax>15)
  brass=sat((1.46-dot)*3)*rear
 elif part=='foresight':
  blend([39,43,48],1);seam(z-111,(ax>5))
  brass=sat(1.53-ax)*sat((z-122.6)*2)*(z<127.2)*(y<277)
  screw(y-277,z-111.8,2.62,.92,(ax>7)*(z<115))
  screw(x,z-111.45,2.66,.63,(ax<5)*(z<115))
 elif part=='bolt':
  blend([128,125,117],1);metal[:]=.9;rough[:]=.365
  seam(y-75);seam(y-115);screw(y-97,z-86,3.07,-.3)
  add(sin(z*8.6)*4+ground*.61)
 else:blend([52,50,47],1)
 varnish=1-plastic-fib
 v=(z+.72*x)*9.36;u=(y-.58*x)*9.36
 raw=sample('resin',u+27,v+113)-51
 chalk=sample('dust',u+212,v+105)-72
 add((.67*rolled+.34*ground+.17*finger)*varnish+plastic*(raw*.89+chalk*.29))
 add(1.74*speck+2*grain+1.19*grit+oil*1.45+cloud*1.59)
 add(plastic*5.6*speck)
 height((ground*.004+rolled*.0031)*varnish+plastic*(raw*.011+chalk*.003)+.018*speck)
 rough+=.035*oil+.027*cloud+.017*grit+.025*grain+.015*speck+.002*finger
 # Exposed edge metal shows a different BRDF as well as a different colour.
 use=sat(wear*1.66)
 lost=sat((use-.74)*2.4+.52*mask+.19*cloud)*use
 chips=sat(abrasion*(.17+use*.73)*sat(.42+.35*grit+.4*cloud))
 scuff=sat((rolled-13)*.036)*sat(.45+.24*cloud)
 # Light, short scratches dragged along the grain of rolled sheet
 scratch=gauss(band(z+.74*x+.102*y+.036*grain+sin(.086*y)*.14,3.28),.084)
 scratch*=sat((grit*.37+oil+.37*cloud-.59)*1.23)
 rub=sat(.25*wear+.47*lost+1.05*chips+.42*scuff+.40*scratch)
 bare=sat(metal*1.8)
 rough-=rub*.184
 metal+=(1-metal)*rub*bare
 height(-chips*.34-.23*scuff-.25*scratch)
 add((17*wear-15*cut)*(1-fib*.73))
 shade=(1-.73*sat(ao))**1.11*tint
 color=base+col(ink)
 color+=col(rub*(.34+.66*bare)*(1-fib*.8))*[108,101,91]
 color+=col(dust+sat(mask+.47*cloud-1.14)*.37)*[26,17,9]
 color*=col(shade)
 if part in ('backsight','foresight'):
  color=color*col(1-brass)+col(brass)*[248,211,132];metal*=1-brass
 return color,np.c_[1-sat(ao+.174*cut)*.94,np.clip(rough,.19,.92),sat(metal)],bump

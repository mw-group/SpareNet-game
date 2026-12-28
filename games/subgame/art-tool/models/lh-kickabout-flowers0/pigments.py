# Materials and colour bake for the unlit renderer
import numpy as np, bpy, os
from numpy import sin,cos,pi,exp,abs,sqrt,maximum as mx,minimum as mn,clip as clamp,interp,arctan2
tau=pi*2
def load(name):
 im=bpy.data.images.load(os.path.abspath(name));w,h=im.size[:]
 a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a)
 return a.reshape(h,w,4)[::-1,:,:3]*255
picture=load('concept.png');portrait=load('face.png')
def C(v):return np.array(v,dtype=float)
def rgb(s):return C(list(bytes.fromhex(s)))
def f(v):return np.asarray(v)[...,None]
def mix(a,b,q):return a+f(q)*(b-a)
def sat(x):return clamp(x,0,1)
def sm(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def g(x,w):return exp(-((x/w)**2))
def sample(img,x,y):
 h,w=img.shape[:2];x=clamp(x,0,w-1.1);y=clamp(y,0,h-1.1)
 i=x.astype(int);j=y.astype(int)
 return mix(mix(img[j,i],img[j,i+1],x-i),mix(img[j+1,i],img[j+1,i+1],x-i),y-j)
def seam(c,d,l=1,s=1):
 return c+f((g(d-3*l,2*l)*21-g(d,2.1*l)*34-g(d+2*l,5*l)*6)*s)
def cloth(c,x,y,amount=1):
 return c+f(amount*(2.7*sin(1.3*x-.7*y+sin(.5*x))+2.0*sin(.52*x+1.51*y)+1.9*cos(.54*x+.81*y)+1.25*sin(y*.28-x*.14)))
def color(k,u,v,x,y,z,nx,ny,nz,ao):
 norm=np.maximum(.01,np.sqrt(nx*nx+ny*ny+nz*nz))
 nx,ny,nz=nx/norm,ny/norm,nz/norm
 light=(-.29*nx-.33*ny+.89*nz)
 edge=sat(nx*.8+ny*.3+nz*.66)
 ambient=sat(nz*.86+.51)
 luma=.737+.288*ambient+.136*light+.108*edge**4
 depth=ao*.81
 S=abs(x)
 albedo=rgb('fba463')
 detail=0.
 front=arctan2(x,-y)
 a=front
 skin=rgb('e67f48')
 gold=rgb('ffb314')
 cream=rgb('ffe7c4')
 mint=rgb('aeebd4')
 pink=rgb('de326e')
 shirt=rgb('3dc3b0')
 plum=rgb('89275d')
 brown=rgb('632d23')
 def finish(c,l=luma,d=depth,glow=0):
  lit=c*f(l)+f(mn(0,l-.95))*C([1,26,19])+f(edge**4)*C([11,9,16])+f(glow)*C([1,.95,.7])
  lit=mix(lit,lit*C([.48,.19,.30])+C([7,1,6]),sat(d*1.6))
  return lit
 def hair(x1,x2):
  t=tau*x1+.53*sin(tau*x2*1.25+sin(4*x1))+.32*sin(tau*x1*2+3*x2)
  strand=sin(t*6+1)+.44*sin(t*10)+.23*cos(t*20-4*x2)+.14*cos(t*41+x2*8)
  sheen=(g(x2-.36-.07*cos(t*2),.15)+.6*g(x2-.79+.06*sin(t*3),.12))
  c=rgb('482021')+f(strand)*C([13,7,6])+f((.38+.62*sat(.42+strand))*sheen)*C([48,25,15])+f(2.5*sin(t*52)+2.8*sin(t*83)+5*sin(t*24+3*x2))
  return finish(c,luma+.025,depth,.0)
 if k=='head' or k.startswith('nose'):
  # registration of the portrait to the front planes of the face
  ix=627+x*2.42
  iz=interp(z,[1235,1245,1270,1300,1326,1353,1380,1419,1453,1490,1528,1560],[1117,1080,1004,918,852,790,705,622,523,422,315,250])
  face=sample(portrait,clamp(ix,277,978),mn(iz,1101-abs(ix-627)**1.88*.0034))
  a=abs(front);hairline=interp(a,[0,.38,.64,.81,1.01,1.18,1.29,1.41,1.71,1.87,2.05,2.42,pi],[1501,1504,1499,1488,1450,1370,1361,1382,1360,1337,1311,1289,1280])
  hairline+=4*sin(a*11)+3*sin(front*18)
  albedo=mix(finish(skin,luma*.95),finish(face,1.02+.05*light-.055*sm(98,157,S),depth*.69),sm(.09,.6,-y/159)*sm(1232,1258,z))
  if k.startswith('nose'):albedo=finish(face,.99+.074*light,depth*.41)
  sw=sm(hairline-2,hairline+1,z)
  albedo*=f(1-.21*g(z-hairline,11))
  a1=(z-1280)/381
  flowing=front*1.25+1.8*(a1-.7)**2*np.sign(front)
  h=hair(a1+.065*sin(flowing*2)+.027*sin(flowing*4),a/pi)
  albedo=mix(albedo,h,sw)
  albedo=mix(albedo,finish(skin,.72*luma+.21,depth*.85),sm(1276,1232,z)*sm(.84,1.,cos(a)))
 elif k.startswith(('ear','concha')):
  t=clamp((S-155)*.82+(y+36)*.39,0,53)
  ix=627+np.sign(x)*(378+t*2.02)
  iz=751-(z-1369)*2.50
  c=sample(portrait,ix,clamp(iz,642,857))
  c=mix(skin*.88,c,sm(17,-14,y))
  c=mix(c,skin*.83,sm(68,112,c[:,2]))
  albedo=finish(c,.7+.32*luma,depth*.72)
 elif k=='jaw':albedo=finish(skin,.72*luma+.21,depth*.85)
 elif k in ['bang','curl','sidelock','sideTip','tail','tailEnd']:
  if k in ['bang','sidelock']:
   albedo=hair(u+.024*sin(8*v),v*.82+.09)
   albedo+=f(9*g(v-.32-sin(15*u)*.052,.053))*C([1,.64,.4])
   albedo*=f(1-.23*g(v,.15))
  elif k=='tail':
   albedo=hair(u+.05*sin(8*v),v)
   albedo=mix(albedo,finish(rgb('b966c7')+f(19*sin(v*139)+9*sin(tau*u*6))),sm(.145,.125,v))
  else:
   radius=np.hypot(u-.5,v-.5)
   angle=(arctan2(u-.5,.5-v)/tau)%1.
   if k=='tailEnd':albedo=hair((angle-1/8)%1.,1.06-.12*radius)
   elif k=='curl':albedo=hair((angle-3/8)%1.,.98-.14*radius)
   else:albedo=hair((angle-.5)%1.,.98-.14*radius)
 elif k in ['crown','beret']:
  a=arctan2(x+14,-y);r=sqrt((x+20)**2+y*y)
  t=(v if k=='beret' else 1+(110-r)/310)
  p=a*7+1.4*t+sin(3*a+t*4)*.55
  pleat=sin(p)*.67+.3*sin(2*p)+.32*sin(5*a+2.2*t)+.19*sin(14*a-.6*t)
  c=mix(rgb('673392'),rgb('a551c7'),sm(.14,.93,t))
  c+=f((30*pleat-24*g(t-.22,.086)+10*g(t-.52,.2))*sm(.08,.26,t)*sm(1.32,.86,t))
  c+=f(17*g(t-.074,.039)-21*g(t-.005,.024))
  c=seam(c,(t-.11)*227,.8,.65)
  c=cloth(c,x-y*.65,z+y*.44)
  albedo=finish(c,luma-.005,depth,4*sat(light)**3)
 elif k.startswith('petals'):
  a=((u*5+.5)%1)-.5
  c=mix(rgb('ffcb8f'),rgb('fff9ec'),sm(.98,.56,v))
  c=c+f(-56*g(a,.075)-14*g(v,.19)+8*sin(a*tau*3)*sm(.36,.9,v))
  albedo=finish(c,luma+.04)
 elif k=='daisy':
  r=np.hypot(u-.5,v-.5)*2
  c=mix(rgb('ffd731'),rgb('f08a05'),r**1.8)
  albedo=finish(c,1+.14*light,depth,.44*sat(1-2*np.hypot(u-.38,v-.67))*74)
 elif k=='bodice' or k.startswith('leg'):
  # rolled blouse, gathered back, belt and split apron
  b=k=='bodice'
  ty=interp(z,[460,478,512,587,647,702,753,779,813,844,887,953,1013,1060,1100,1144,1162,1186,1192,1224],
    [664,653,630,573,533,500,476,461,444,431,412,381,355,334,312,292,284,272,267,249])
  wid=interp(z,[478,647,753,813,1000,1144,1186,1224],[.635,.595,.54,.54,.532,.499,.53,.61])
  flower=sample(picture,clamp(294+x*wid,177,410),ty)
  red=sm(0,25,flower[:,0]-flower[:,1])
  flower=mix(flower*C([.90,1.14,1.17]),flower*C([1.035,.94,1.32])+C([9,1,11]),red)
  flower=mix(flower,skin,sm(275,285,ty)*sm(322,305,ty)*sm(24,12,S)*red)
  fld=sin(a*3.0+z*.011)
  pants=plum+f(9*fld+7*sin(x*.05+y*.02+z*.018)+5*sin(y*.07-z*.015))
  if not b:
   phi=arctan2(S-99,-y-3)
   seamline=cos(phi)*83+6
   pants=seam(pants,seamline,1,.59)
   pants+=f(-30*g(z-303-5*sin(phi*2),6)+16*g(z-320-sin(2*phi)*8,11)-17*g(z-361-14*cos(phi*2),7)+10*g(z-381-12*cos(phi*2),10))
   pants*=f(1-.32*g(S,58)*sm(440,630,z))
  pants=cloth(pants,S+y*.55,z,.91)
  c=pants
  if b:
   c=shirt+f(8*fld+8*sin(a*8+z*.023)+5*sin(x*.035-z*.074+1.3*cos(y*.04)))
   c+=f(-30*g(z-834-10*cos(a*3.6),6)+14*g(z-850-13*cos(a*3.6),12))
   c=mix(pants,c,sm(687,690,z))
   c=seam(c,z-695,1.25,.74)
   fold1=z-867-cos(3.2*a)*15-16*sin(a*4.3)
   fold2=z-948-52*abs(sin(a))+sin(a*3)*18
   c+=f((-21*g(fold1,11)+9*g(fold1-13,14)-13*g(fold2,14)+9*g(fold2-16,13))*sm(.4,1.3,abs(a)))
   c*=f(1-.13*g(z-775,21)-.13*g(z-691,10))
   # back waist tie from the turnaround
   c=mix(c,pink+f(16*cos((ty-449)*.22)-20*g(ty-459,3)),sm(443,445,ty)*sm(462,460,ty))
   bx=1244+x*.51
   by=interp(z,[570,647,702,753,783,800,813,850,860],[591,538,503,480,461,450,443,425,420])
   bow=sample(picture,clamp(bx,1162,1326),interp(by,[420,435,450,478,507,522,535,591],[420,435,450,478,546,581,594,600]))
   bowmask=sm(6,28,bow[:,0]-bow[:,1])*sm(52,79,bow[:,0])*sm(529,522,by)*sm(150,127,S)*sm(29,78,y)*sm(567,608,z)*sm(850,830,z)
   bowmask*=sm(64,57,abs(bx-1244))*sm(485,476,by)+sm(32,24,abs(bx-1244))*sm(476,485,by)
   c*=f(1-.17*sm(0,75,y)*g(z-766,37)*g(S-83,57))
   c=mix(c,bow*C([1.065,.98,1.24]),bowmask)
   backstraps=abs(S-78-7*sin((z-930)*.014))
   c*=f(1-.23*g(backstraps-19,6)*sm(798,824,z)*sm(3,65,y))
   c=mix(c,pink+f(10*cos(backstraps*.23)-20*g(backstraps-11,1.9)),sm(17,14,backstraps)*sm(812,815,z)*sm(-25,29,y))
   neckline=z+maxzero(-cos(a))*4-1156
   c=mix(c,mint,sm(0,5,neckline)*sm(125,92,S))
   c=seam(c,neckline,1.0,sm(118,90,S)*.66)
   c=mix(c,skin,sm(1184,1191,z+sm(-44,-75,y)*19))
   c=cloth(c,x+y*.5,z)
   ff=sm(-22,-70,y+sm(103,70,S)*-10)
   # soft falloff at the outer edge of the torso to exclude the arms in the projection
   end=interp(z,[647,779,900,1013,1091,1144,1178,1192],[133,127,118,115,125,122,79,37])
   tab=sm(2,12,flower[:,0]-flower[:,1])
   shadowS=abs(S-88-8*g(z-1025,64))
   c*=f(1-.20*g(shadowS,13)*ff*sm(826,839,z)*sm(1080,1030,z))
   tab*=sm(125,108,S)*sm(817,835,z)*sm(92,86,S-17*sm(838,868,z))
   collar=sm(1025,1066,z)*sm(115,96,S)
   # keep the projected details within the garment
   ex=sm(90,82,S)*sm(870,825,z)
   c=mix(c,flower,ff*sm(end+10,end-2,S)*sm(1193,1181,z)*sm(802,815,z)*mx(tab,mx(collar,ex)))
   c=mix(c,skin,sm(-26,-62,y)*sm(1107,1114,z-1.14*S)*sm(59,43,S))
  # Two patch pockets; embroidery on the right panel keeps clear of the zip.
  aper=sm(817,811,z)*sm(-50,-59,y)
  if not b:aper*=sm(.47,.393,v)
  hem=interp(z,[474,587,648,710,782],[156,141,129,116,105])
  d=hem-S
  aper*=sm(-5,2,d)
  basepink=pink+C([-7,0,4])+f(10*cos(x*.048+z*.018)+7*sin(x*.086+.007*z)-22*g(d-4,9))
  basepink=cloth(basepink,x,z)
  basepink=seam(basepink,d-9,1.15,.87)
  basepink=seam(basepink,z-493+cos(.03*x)*4,1.35,1.08)
  basepink=seam(basepink,S-10-.12*mx(0,626-z),1,.77*sm(700,577,z))
  basepink+=f(12*g(z-485,6)-15*g(z-476,4)+10*g(z-509,.7))
  basepink+=f(13*g(z-792,11)-29*g(z-775-sin(x*.027)*5,6)-14*g(z-814,2.5)+11*g(z-807,4))
  basepink+=f(10*g(d-15,1.5)*np.sign(cos(z*.47))+12*g(z-499+4*cos(.03*x),1.3)*np.sign(cos(x*.46)))
  # pocket with curved hem
  ox=S-77
  pocket=mx(abs(ox)-49,abs(z-665)-71)
  pocket=mx(pocket,np.hypot(mx(abs(ox)-25,0),mx(621-z,0))-24)
  plain=pink+f(4*sin(x*.09+z*.026)+18*g(z-728,9)-17*g(z-716,4))
  plain=seam(plain,pocket+5,1.,.8)
  embroidery=sample(picture,clamp(295+ox*.96,240,350),clamp(537+(665-z)*.70,480,590))
  dyed=embroidery*C([1.07,.94,1.23])+C([8,0,8])
  dyed=mix(dyed,embroidery*C([1.03,1.04,1.08]),sm(74,148,embroidery[:,1]))
  pocketpaint=mix(plain,dyed,sm(-2,1,x))
  pocketpaint=seam(pocketpaint,pocket+4,.82,.60)
  pocketpaint+=f(14*g(z-731,4)+g(pocket+9,2)*np.sign(cos(x*.52+z*.43))*8)
  basepink*=f(1-.40*g(pocket-4,6))
  basepink=mix(basepink,pocketpaint,sm(2,-1,pocket))
  c*=f(1-.31*g(d,6)*sm(-30,-90,y)*sm(785,740,z))
  if b:c*=f(1-.18*g(z-981,80)*sm(108,159,S))
  c=mix(c,basepink,aper)
  if not b:
   c=mix(c,pink*.54,sm(.371,.43,v)*sm(.52,.46,v)*sm(10,-78,y)*(1-aper))
  if not b:
   # shadows at the gathers, a pressed seam and light creasing below the bib
   fall=sm(496,459,z)*sm(266,279,z)
   c+=f((-21*g(z-451+9*sin(phi*3),14)+9*g(z-429+6*cos(phi*2),9)-21*g(z-277,13))*fall)
   c+=f(g(z-350,68)*(9*g(phi-.67,.27)-8*g(phi-1.45,.22)))
   c+=f((-17*g(z-480+10*cos(phi),14)+9*g(z-510,22))*sm(-23,59,y))
  albedo=finish(c,luma*.92+.108,depth)
  if b:albedo+=f(13*g(z-1062,58)*sm(0,85,y)*g(S-5,94))
 elif k.startswith('arm'):
  t=v*393
  angle=(u+.1)*tau
  c=shirt+f(10*sin(angle*3+.17*t)+6*cos(angle*5+.04*t)-20*g(t-113-6*cos(angle*2),7))
  c=seam(c,t-32-sin(angle)*6,1.3,.82)
  plain=shirt+f(-14*g(t-3,31)+5*cos(angle*2))
  c=mix(plain,c,sm(1,31,t))
  c=mix(c,mint+f(-16*g(t-177-sin(angle*2)*3,4)+13*g(t-182,7)+5*sin(angle*3)),sm(148,151,t))
  c=seam(c,t-159,.8,.6)
  c=cloth(c,u*470,t)
  c+=f(-18*g(t-61-14*cos(angle*2),8)*(.5+.5*cos(angle*3))+8*g(t-71-14*cos(angle*2),7))
  c+=f(-22*g(t-3,12)*sm(.5,.95,cos(angle)))
  c+=f(-20*g(t-143,9)+12*g(t-167,8)+9*g(t-193,6))
  c=seam(c,t-199,1.12,.67)
  c=mix(c,skin+f(6*cos(angle*2)-19*g(t-212,13)),sm(206,209,t))
  c=mix(c,cream+f(-17*g(t-299-sin(angle)*5,4)+13*g(t-307,7)),sm(264,268,t))
  c=seam(c,t-316,.8,.67)
  c=mix(c,gold,sm(324,327,t))
  # stitched back pad on top of gloves
  h=abs(u-.4)*295
  d=mx(h-39,abs(t-355)-19)
  c+=f((-37*g(t-357+3*cos(h*.05),2.2)+22*g(t-361+3*cos(h*.05),2.6))*sm(0,-6,d))
  c+=f(g(t-386,8)*sm(57,36,h)*(-25*g(abs(h-12)-12,2)+9*sin(h*.25)))
  c+=f(-15*g(t-381,3)*sm(57,32,h))
  c+=f(-18*g(t-323,6)+10*g(t-332,4))
  c+=f(15*sm(4,-7,d)+18*g(d+3,2)-44*g(d,2.4)-11*g(d-3,4))
  albedo=finish(c,luma,depth,18*sat(light)**3)
 elif k.startswith(('digit','thumb','tip')):
  c=gold+f(7*cos(tau*u)+8*sin(pi*v)-9*g(v,.24))
  if 'tip' not in k:
   c+=f(-25*g(v-.42,.054)+12*g(v-.49,.07))
   c+=f(-19*g(u-.75,.035)+12*g(u-.68,.055))
  albedo=finish(c,luma,depth,22*sat(light)**4)
 elif k.startswith('boot'):
  t=v*172
  band=cream+f(-14*g(t-30-2*sin(3*tau*u),3)+7*cos(t*.36))
  c=mix(band,gold,sm(40,44,t))
  c+=f(-31*g(t-48,7)+8*g(t-84,17)-22*g(t-100+cos(u*12)*5,11))
  c+=f((g(u-.41,.021)*23+g(u-.435,.009)*10+g(u-.61,.026)*13)*sm(45,54,t)*sm(93,73,t))
  c=seam(c,t-35,1.,.72)
  c+=f(12*g(t-23,6)-15*g(t-38,4))
  c=seam(c,t-55,.88,.64)
  c=seam(c,abs(y-4)-2,1.4,.90*sm(65,79,t)*sm(151,147,t))
  c+=f(7*g(t-67,11)*sin(u*22+sin(t*.17)))
  c=seam(c,(y+117-14*nz)*.45,1.,.93*sm(151,147,t))
  c+=f(21*g(t-113,8)*g(u-.47,.065)+23*g(t-139,4)*g(u-.45,.05))
  c+=f(-17*g(t-146,5)+19*g(t-149,2))
  c+=f(-38*g(t-152,2)+23*g(t-149,2))
  c+=f(10*g(t-144,1.5)*np.sign(cos(55*u*tau)))
  c=mix(c,rgb('573139')+f(5*sin(tau*u*42)),sm(154,156,t))
  albedo=finish(c,luma-.007,depth,42*sat(-.55*nx-.71*ny+.46*nz)**22)
 elif k.startswith('sole'):
  albedo=rgb('40212a')+f(10*sin((v+abs(u-.5)*.22)*tau*9))
 return albedo
def maxzero(x):return mx(x,0)

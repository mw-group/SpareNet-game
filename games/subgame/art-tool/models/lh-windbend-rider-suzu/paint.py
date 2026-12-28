"""Paint in the local panels of the pattern, then bake the sky, two softboxes and rim lights."""
from numpy import sin as sn, cos as cs,abs as ab,minimum as mn,maximum as mx,sqrt as sq,exp,arctan2 as angle,hypot as length
def sat(a):return np.clip(a,0,1)
def smooth(a):
 a=sat(a);return a*a*(3-2*a)
def bell(a):return exp(-mn(40,a*a))
def rgb(a):
 if isinstance(a,str):return np.array(list(bytes.fromhex(a.lstrip('#'))),float)
 return a
pink='fc5199';rose='ca2466';white='fff6fc';plum='503675';black='20172f';navy='302449';purple='644689';ice='e5efff';gold='ffbd58';metal='afadbf'
def paint(name,uv,p,n,ao):
 x,y,z=p.T;u,v=uv.T;X=ab(x);nx,ny,nz=n.T
 N=len(x)
 base=np.tile(rgb(white),(N,1));gl=np.ones(N)*.18
 light=np.ones(N);add=np.zeros((N,3));chrom=np.zeros(N)
 def fill(col,gloss=.25,chrome=0):
  base[:]=rgb(col);gl[:]=gloss;chrom[:]=chrome
 def mix(m,col,gloss=None,chrome=None):
  t=np.broadcast_to(sat(m),x.shape)
  base[:]+=t[:,None]*(rgb(col)-base)
  if gloss is not None:gl[:]+=t*(gloss-gl)
  if chrome is not None:chrom[:]+=t*(chrome-chrom)
 def glow(t,col='ffffff'):
  add[:]+=np.broadcast_to(t,x.shape)[:,None]*rgb(col)
 def stroke(d,w,col,sharp=1,g=None):mix(sat((w-ab(d))/sharp+.5),col,g)
 def layer(d,col,g=.8,w=1):
  # inset line, shadow, leather piping, bevel
  mix(sat(2.4+d/w),black,.08)
  mix(sat(.55+d/w),col,g)
  light[:]*=1-.24*bell((d+3*w)/(3*w))-.13*bell((d-1.4*w)/w)
  glow(.38*bell((d-3.7*w)/(1.05*w))+.115*bell((d-5*w)/(3*w)),'fff2ff')
 def stud(dx,dy,r,bolt=True):
  a=length(dx,dy)/r
  for b,c in [(1.05,black),(.9,'c4c4d6'),(.69,'5e5975'),(.56,'27203e'),(.33,'cdc4d4')]:
   mix(sat(.5+(b-a)*r),c,.15)
  glow((a<1)*bell((a-.77)*16)*sat((-dy-dx*.3)/r))
  if bolt:mix((a<.35)&(ab((dx+dy*.5)/r)<.09),black)
 def sakura(dx,dy,r,t=0,bg='fffaf8',edge='98225e'):
  # five cleft petals, stamens and gold central boss
  rr=length(dx,dy);an=angle(dx,dy)+t;th=(an+pi/5)%(2*pi/5)-pi/5
  a=rr*cs(th)/r;b=rr*ab(sn(th))/r
  petal=mn(.995-a-mx(0,.135-b*1.45),mn(.281-b-.82*(a-.576)**2,a*.584-b-.014))*r
  mix(sat(1.55+petal),edge,.3)
  mix(sat(.52+petal),bg,.48)
  mix(sat(.3+petal)*sat(1.2-a*2.2)*.7,'ffaccc')
  mix((a<.48)&(b<.016),rose)
  mix((a<.41)&(b<.012),gold)
  mix(length(a-.422,b)<.046,gold)
  mix(rr<.14*r,edge);mix(rr<.096*r,gold)
  glow(.49*bell(length(dx+2,dy-2)*.28))
 def fleck(a,b,w,h,t,col):
  A=(cs(t)*a+sn(t)*b)/w;B=(cs(t)*b-sn(t)*a)/h
  mix(sat(.6+(1-ab(A)**.78-ab(B)**1.4)*w),col,.67)
 def fold(d,cont,width=1):
  light[:]*=1+cont*(-.25*bell(d/width)+.13*bell((d-width*1.53)/width))
 if name=='face':
  # register features to the orbital and chin loops, keep UVs inside the painted skin
  row=np.clip((z-1442)*5.63+13,11,1210)
  bound=np.interp(row,[0,40,100,160,250,355,480,600,820,980,1220],[22,92,197,288,372,441,499,533,552,535,305])
  xx=627+np.clip(x*5.45,-bound,bound)
  colour=facepaint[row.astype(int),xx.astype(int)]
  shd=sat((X-72)/37)*.38+sat((z-1578)/43)*.65+sat((1459-z)/24)*.35
  colour=colour*(1-shd[:,None]*[.54,.82,.77])
  hair=mx((z-1618+X*.117)/2,(X-104)/2)
  colour+=sat(hair)[:,None]*(rgb(black)-colour)
  return colour*(1-.44*ao[:,None])
 if name in ('helm','brow','crownL','crownR','fin','finend','finstart'):
  fill('44306f',.87)
  light*=.81+.28*sat((z-1510)/140)
  # dark lower lip, double violet and rose pinline
  if name=='helm':
   cut=z-1475-.275*(y+235)-.0014*(y+195)**2
   mix(cut<11,black,.3)
   stroke(cut-13,2,'9660be',1)
   stroke(cut-18,1,'382047')
   stroke(cut-23,1.6,'ed80b4')
   # face gasket
   d=mn(u,1-u)*500
   mix(d<13,black,.28);stroke(d-16,1.8,'9c80ae')
   stroke(d-8,1,'574967')
   # helmet hinge
   stud(y+246,z-1577,23)
   sa=length(y+156,z-1625)
   q=(y+156)*.93
   sakura(q,z-1621,63,-.28,'ffcee8','391838')
   for a,b,r in [(-213,1669,7),(-205,1569,6),(-99,1581,8),(-76,1653,7),(-100,1568,3)]:fleck(y-a,z-b,r,r*1.48,-.4,pink)
   # aft badge and vents
   aft=(y>-86)&(ab(x)<94)
   mix((y>-113)&(X<24),'251834')
   mix((y>-113)&(X<20),pink)
   stroke(np.where(y<-113,100,X-16),1.2,'ffabcf')
   dy=z-1605-.155*(X-55)
   mi=mn(26-ab(X-56),7-ab(dy))
   mix(aft&(mi>-2),'ba8bb7');mix(aft&(mi>.2),'20182d')
   mix(aft&(mi>3),'100d20')
   glow(.33*bell((z-1660-.15*(y+205))/2.4)*bell((y+224)/33))
  if name in ('brow','crownL','crownR'):
   mix(X<27,'261835')
   mix(X<21,pink)
   if name=='brow':
    mix(v<.19,black,.4);stroke(v-.213,.022,'c7abc6',.02)
    glow(.61*bell((z-1677-.5*(x+68))/3)*bell((x+68)/20))
  if name=='fin':
   fill('31204a',.53)
   mix((u>.249)&(u<.751),pink,1)
   stroke(u-.305,.013,'ffafd2',.011)
   stroke(u-.701,.013,'ff95ba',.011)
   glow(.26*bell((u-.4)/.11))
  if name=='finend':fill('271837')
  if name=='finstart':fill(pink,.65)
 elif 'lock' in name:
  fill('24132f',.36)
  phase=u+.04*sn(4*v+1.6)
  light*=1+.125*cs(phase*40)+.12*cs(phase*76)
  glow(bell((v-.55+.075*sn(u*23))/.12)*(.03+.14*bell((u-.25)/.14)),'f195e6')
  glow(.21*bell((v-.55+.04*sn(phase*40))/.04)*bell((u-.25)/.12),'ffcafb')
  stroke(phase-.148,.012,'53305c',.01)
  stroke(phase-.385,.011,'190c23',.008)
  if name.startswith('rootlock'):
   add[:]*=.19;gl[:]=.24;light[:]=.85+.10*v
 elif name in ('jaw','throat','under'):
  fill('ad5e57',.07)
  d=y+312+.69*X
  mix(d>7,black)
  stroke(d-12,3,'4c395e')
  if name in ('throat','under'):
   mix((y<-180)&(z<1420),'603f78')
   light*=.78
 elif name in ('suit','seatpants'):
  a=ab(u-.5);b=.5-a
  fill('faf3ff',.18)
  if name=='seatpants':fill('423158')
  else:
   # violet inserts sweeping under the ribs
   d=(.194+.037*sn(12*v)-a)*760
   mix(d<0,plum,.2)
   stroke(d-5,1.7,'95829e',1.1)
   stroke(d+6,2,'cf8cca')
   mix(b<.166,white)
   line=b*780-119+12*sn(18*v)
   stroke(line,2,'b3a1b9',1.5)
   stroke(line+7,1.35,'d9b7ce',1.4)
   # zipper
   mix(b<.012,navy);mix(b<.005,'8e7ca1')
   mix((b<.006)&(sn(v*367)>.1),'e7c5da')
   # patterned flank
   mix((a>.27)&(b>.178)&(v>.3)&(v<.8)&(sn(292*u)*sn(255*v)>.45),black)
   for i in range(5):
    fold(v-.276-i*.044-(.029+i*.008)*sn(a*20+i*.41),bell((a-.18)/.085),.009)
   for i in range(4):fold(v-.09-i*.037-.028*cs(a*21+i*.4),bell((a-.17)/.078),.007)
   # waistband
   t=v-.21+.042*cs(a*15)
   layer((.037-ab(t))*428,plum,.29)
   mix((ab(t)<.014)&(a<.105),pink,.72)
   stroke(np.where(ab(t)<.036,a-.105,1),.004,black,.003)
   # back aero pad
   dist=mn((.149-.045*cs((v-.34)*9)-a)*720,(.301-ab(v-.6))*470)
   dist=mn(dist,(v-.288-a*1.22)*360)
   dist=mn(dist,(.864-v-(a**2)*5.2)*356)
   dist=mn(dist,(.147-a-.56*(v-.638)**2)*808)
   layer(dist,pink,.77,1.36)
   mix((dist>5)&(dist<10),rose)
   glow(.12*bell((a-.04)/.04)*sat(dist/6))
   sakura((u-.5)*954,(v-.613)*469,83,.01)
   fleck(a*760,(v-.399)*453,8,17,0,'ffc2da')
   mix(v>.874,navy,.24)
   stroke(v-.902,.007,'8e729f',.005)
   stroke(v-.93,.005,pink,.004)
   light*=1-.15*bell((v-.95)/.025)
   # chest chevrons
   d=v-.58-b*.32
   mix((b<.15)&(ab(d)<.027),pink,.55)
   mix((b<.15)&(ab(d+.045)<.008),purple)
   sakura(np.where((x>0)&(b<.16),x-84,170),(v-.737)*520,29,-.09,pink,plum)
 elif name.startswith(('arm','thumb','tip','knuckle')):
  fill('322643',.31)
  if name.startswith('arm'):
   # outside sleeve seam and compressed folds 
   fill('f7f2ff',.16)
   d=ab(u-.55)
   seam=ab(u-.83-.036*sn(v*18))
   mix(seam<.062,plum)
   stroke(seam-.065,.006,'937798',.005)
   stroke(d-.197,.005,'9d849f',.005)
   stroke(d-.219,.0035,'cfafbb',.005)
   for i in range(7):
    fold(v-.34-i*.042-.032*sn(u*9+i*.89),.3+.7*bell((d-.37)/.15),.01+.003*sn(u*27+i))
   shoulder=mn((.29-v-.08*cs(14*u+1))*463,(.268-ab(u-.571)-.15*ab(v-.14))*471)
   shoulder=mn(shoulder,(v-.048-1.24*(u-.54)**2)*480)
   layer(shoulder,pink,.86,1.26)
   glow(.2*bell((v-.131)/.055)*bell((u-.603)/.088))
   stroke(shoulder-10,1.55,'ffb1ce')
   # articulated forearm shell
   cuff=(v-.56+.063*cs((u-.61)*8))*600
   layer(mn(cuff,(.815-v)*574),pink,.83,1.15)
   mix((v>.57)&(v<.80)&(ab(u-.61)>.31),navy)
   d=(u-.629-.05*cs(v*18))
   glow(.52*bell(d/.009)*bell((v-.68)/.084))
   mix((v>.746)&(v<.805)&(ab(u-.61)<.27),rose)
   stroke(v-.78,.006,'ffa2c5',.005)
   mix(v>.803,black,.31)
   stroke(v-.825,.008,purple,.006)
   stroke(v-.845,.006,'ba97c5',.008)
   mix((v>.852)&(ab(u-.52)<.214),'47375e')
  if name.startswith(('arm','knuckle')):
   # Four glove fingers gripping each handle
   mask=(y< -405)&(X>272)
   q=(X-337+(.23*(z-976)).clip(-4,8))/27
   wave=ab((q+.5)%1-.5)
   d=mn((.465-wave)*26,mn((1020-z)+13, z-925))
   d=mn(d,52-ab(X-337))
   mix(mask,'1f172e',.22)
   mix(mask&(d>0),'53406b',.39)
   light*=1+mask*(.23*cs(q*2*pi)-.2*bell((z-986)/4))
   stroke(np.where(mask,d-2,50),1,'8c7399')
   mix(mask&(ab(z-979)<2.55),black)
   mix(mask&(ab(z-984)<1.2)&(d>4),'aa90b9')
   glow(.26*mask*bell((z-1005)/4)*bell((wave-.19)/.16))
   d=length(wave*27,(z-1011)*.58)
   mix(mask&(d<10),'34264e',.7)
   mix(mask&(d<8),'746085',.78)
   glow(mask*bell((d-7)/1.55)*sat((z-1010)*.14)*.46)
 elif name.startswith(('leg','sole')):
  if name.startswith('sole'):
   fill('251e33',.11)
   mix(sn(v*72+ab(u-.5)*6)>.04,'483753')
   mix(ab(u-.5)>.39,black)
  else:
   fill('faf4ff',.18)
   a=ab(u-.25)
   seam=(u-.524+.078*cs(v*12))*547
   mix(ab(seam)<17,plum,.26)
   mix(ab(seam)<10,'664886')
   stroke(seam+25,1.6,'a18da5',1.4)
   stroke(seam-23,2,'c8b2cb',1.5)
   stroke(seam-11,1.25,'e6a2ca',1.3)
   stroke(a-.195,.003,'aa92a8',.003)
   for i in range(6):
    fold(v-.305-.046*i-.025*cs(u*15+.76*i),bell((a-.47)/.182),.006)
   fold(v-.196-.083*sn(u*10),bell((u-.53)/.077),.007)
   # patella shell
   d=1-((ab(u-.291)/.208)**2.36+(ab(v-.438)/.112)**2.36)**(1/2.36)
   mix(d>-.18,navy)
   stroke(d+.124,.015,'b38ab6',.019)
   layer(d*99,pink,.89,1.3)
   stroke(d-.135,.017,'ffbcd8',.018)
   glow(.49*bell((d-.201)/.033)*sat((.42-v)*17))
   # boot
   shaft=v-.71-.041*cs(6.28*u+1.55)
   layer(shaft*810,'332746',.3)
   stroke(shaft-.019,.003,'876799',.003)
   shin=mn((.19-a-.08*sn(v*31))*369,mn((v-.607)*787,(.861-v)*854))
   layer(shin,white,.56)
   stroke(shin-10,2,'bfaccd',1)
   line=ab(u-.554-.066*sn(v*21))
   mix((v>.748)&(v<.927)&(line<.059),'55426e')
   stroke(np.where(v>.76,line-.064,10),.005,'927392',.004)
   sel=(v>.749)&(v<.965)&(a>.246)
   fold((v-.832+.013*sn(u*14))%.034-.017,sel,.006)
   stud(np.where(u>.4,y-193,100),z-497,16)
   toe=mn((.923-v)*919,(.152-a)*507)
   mix((v>.864)&(toe>0),plum,.45)
   stroke(np.where(v>.871,toe-3,40),1.8,'edaccf',1.4)
   mix(v>.965,black,.15)
   stroke(v-.945,.0045,pink,.005)
   stroke(v-.966,.004,'ad93af',.004)
 elif name in ('tank','tail','radiator','tailrim'):
  fill('292339',.19)
  if name=='tank':
   # crank case with turned centre and cooling fins
   w=np.interp(mn(u,1-u),[0,.042,.081,.122,.24,.401,.465,.5],np.arange(8))
   casing=(z-713-.128*y)
   mix((w>3.5)&(z<812),'312c40')
   fins=(z+.32*y)%23
   cooling=(y< -20)&(z>519)&(z<704)
   mix(cooling&(fins<9),'151322')
   mix(cooling&(fins>17),'71677a')
   D=length(y+61,z-523)
   layer(139-D,'544b62',.45,2.5)
   layer(108-D,'383348',.36,2)
   layer(73-D,'494054',.47,1.9)
   stroke(D-64,2,'77647b',1.8)
   light+=.44*bell((D-83)/10)*sat((z-523)/80)
   glow(.22*bell((D-69)/3)*sat((z-503)/68))
   glow(.145*bell(D/57)*sat((z-493)/75))
   for a in np.arange(6)*pi/3:stud(y+61-88*cs(a),z-523-88*sn(a),8)
   light-=.25*sat((494-z)/90)
   for a in np.arange(6)*pi/3:
    stud(y+61-122*cs(a),z-523-122*sn(a),10)
   stud(y-124,z-577,28)
   # dark rear subframe
   br=ab(z-677+1.55*(y-124))
   layer(83-br,'494458',.48,2.8)
   stud(y-143,z-641,21)
   # belly pan
   fair=mx(378-z-32*cs(y*.014),-y-210-.15*(z-527))
   fair=mx(fair,(-y-256)+.62*(z-407))
   fair=mx(fair,mn(z-849+.46*y,161-y))
   fair=mn(fair,203-y+.33*(z-806))
   layer(fair,pink,.82,2.76)
   mix((fair>0)&(z<357),plum,.56)
   glow(.27*bell((z-905-.16*(y+270))/8)*bell((y+295)/91))
   stroke(np.where(fair>0,z-361+13*cs(y*.022),100),4.6,rose,3)
   # swept primary graphics
   side=mn((z-813-(y+230)*.288+.00054*(y+230)**2)*.95,w*112-173)
   d=z-747-.65*(y+237)+.00094*(y+200)**2
   mix((fair>3)&(d< -41)&(d> -144),plum,.7)
   stroke(np.where(fair>6,d+44,600),5.5,gold,2)
   stroke(np.where(fair>4,d+132,600),5,rose,3)
   mix((fair>2)&(d< -158)&(d> -185),'ffa2ca')
   q=z-925-.19*(y+245)+.00088*(y+245)**2
   layer(mn(q+11,(w-1.48)*166),navy,.36,1.7)
   mix((q>-3)&(w>1.58),plum,.6)
   glaze=(z-1035+.00092*(y+127)**2)
   glow(.52*bell(glaze/5.5)*bell((y+214)/139))
   # top bevel and pinstripe
   glow(.67*bell((q+29)/4.25)*bell((y+248)/162))
   glow(.22*bell((q+48)/18)*bell((y+262)/124))
   glow(.35*bell((fair-22)/6)*bell((z-605)/136))
   mix((w<1.5)&(X<22),navy)
   stroke(np.where(w<1.5,X-27,90),3,'fff1f8')
   stud(np.where(w<1,y+119,100),x,43)
   sakura((y+255)*1.05,z-754,95,.34)
   for a,b,r,t,col in [(-370,797,14,-.39,white),(-168,853,12,-1.14,plum),(-150,778,9,-1,purple),(-321,621,11,-.75,white),(-294,600,6,-.63,white),(-345,699,13,-.97,plum),(-122,868,7,-1,'ffdbec')]:
    fleck(y-a,z-b,r,1.75*r,t,col)
   # saddle 
   line=mn((y-102)+.36*(z-954),(2.4-w)*81)
   layer(line,'232031',.22,1.82)
   stroke(line-13,2.2,'8b718c',1.74)
   mix((w>5.65)&(z<480),'262137')
  elif name=='tail':
   w=mn(u,1-u)*14
   layer((5.16-w)*69,pink,.82,1.7)
   d=3.64+.64*sn((v-.21)*5)-w
   mix((d<0)&(w<5.12),plum,.58)
   mix(sat((.18-v)*8)*sat((w-2.3)*5),navy,.4)
   stroke(d+.04,.062,gold,.045)
   stroke(d-.18,.037,rose,.04)
   glow(.72*bell((w-2.36+.27*sn(v*5))/.05)*bell((v-.686)/.345))
   mix((w<.58)&(v>.50),white)
   layer(mn((.53-v)*527,(2.75-w)*77),'282237',.22,1.83)
   stroke(np.where(v<.5,w-1.92,99),.041,'946e91',.067)
   mix((w<1.7)&(v<.5),'40344c')
  elif name=='radiator':
   mix(z>861,navy,.36)
   mix((z<861)&(z%13<4),'605775')
  else:
   fill('441932',.24)
   stroke(v-.24,.12,'e32d61')
 elif name.startswith('light'):
  d=length(2*u-1,2*v-1)
  if name=='lightTail':
   fill('fb153d',.14)
   t=ab(v-.46-.48*ab(u-.5))
   mix(d>.88,'ac1031')
   mix(t<.152,'ff563c')
   mix(t<.067,'ffb7a1')
   return base
  fill('fff9e6')
  mix(d>.73,'ceeaff');mix(d>.88,'7283ac')
  return base
 elif name=='nose':
  fill(pink,.77)
  # windscreen surround
  screen=mn(z-1011-.83*X,123-X+.04*(z-1102))
  layer(screen,navy,.39,1.82)
  mix(screen>6,'6e9acc',.7)
  glow(.56*bell((X-.28*(z-1160)-57)/8)*sat(screen/26))
  glow(.45*bell((X-.28*(z-1160)-41)/3.6)*sat(screen/26))
  glow(.37*bell((z-882-.48*X)/3.6)*sat((X-79)/80)*sat((-.70+y/(-913))/0.2))
  glow(.72*bell((screen+12)/4.1)*sat((z-1006)/109))
  # headlights wrap around both sides of the nose
  a=mn(u,1-u)*12
  eye=mn(mn((a-1)*79,(2-a)*91),mn((v*7-2)*67,(3-v*7)*65))
  line=z-875-.4*X
  mix((eye>-14),navy,.33)
  mix((eye>-7),'4e506d',.4)
  stroke(eye+17,1.9,'a62965',2)
  glow(.68*bell((eye+23)/3.2)*sat((v-.25)*7))
  # undertray
  d=z-836-.36*X+.13*(y+730)
  mix(d<0,navy,.37)
  stroke(d-4,2.2,rose,2)
  mix((a>3.48)&(v<.87),black,.34)
  stroke(a-3.41,.033,'b43677',.04)
  glow(.29*bell(X/13)*bell((z-930)/100))
  fleck(x,z-975,18,27,0,white)
  fleck(X-26,z-1005,6,23,-.83,gold)
 elif name.startswith('glass'):
  fill('459dd4',.48)
  mix(.75*v,'bdf2ff')
  glow(.32*bell((X-.28*(z-1160)-57)/8))
  glow(.54*bell((X-.28*(z-1160)-41)/3.6))
  stroke(X-94,2.75,'cde9ff')
  stroke(v-.963,.023,'f7faff')
  glow(.16*bell((v-.76-.133*cs(x*.024))/.065))
  light*=.83+.24*sat(v*3)
 elif name.startswith(('mirror','wing')):
  fill(pink,.74)
  if name.startswith('mirror'):
   w=mn(u,1-u)
   mix(v<.5,'302a40',.32)
   stroke(v-.477,.018,'171328')
   layer(mn((.131-ab(u-.43))*217,(.18-ab(v-.746))*202),'86bff1',.4)
   glow(.49*bell((v-.77-.57*(u-.46))/.03)*bell((u-.423)/.14))
   glow(.36*bell((u-.085)/.027)*bell((v-.797)/.19))
 elif name in ('guard','chin','aft','beak'):
  fill('f7f3ff',.46)
  if name=='guard':
   light*=.91
   mix(X<30,pink,.64);stroke(X-36,3,plum)
   glow(.36*bell((X-19)/4))
   stroke(v-.073,.018,plum)
   stroke(v-.102,.007,gold)
   mix(ab(u-.5)<.208,'302738')
  if name=='beak':fill(navy)
  if name in ('chin','aft'):fill('292238')
 elif name.startswith('fork') or name=='pipe':
  fill('c1c1d1',.37,1)
  if name=='pipe':
   # polished aluminium with welded heel, straps, dark double-wall end
   mix(v<.5,'888290')
   mix(v>.887,'777485')
   mix((v>.877)&(v<.892),black,.15,.25)
   stroke(v-.90,.0037,'f7f3ff')
   stroke(v-.542,.008,black)
   stroke(v-.574,.006,'51495e')
   mix((v>.926)&(v<.959),'efe5de')
   mix(v>.959,'292336',.14,.02)
   diag=ab(u-.257+.27*(v-.62))
   mix((v>.564)&(v<.707)&(diag<.073),'292438',.2,.1)
   mix((v>.59)&(v<.672)&(diag<.012),pink,.35,.25)
   glow(.34*bell((u-.191)/.028)*bell((v-.73)/.18))
  else:
   mix(v>.495,'ffc358')
   mix(v<.146,'383243',.18,.18)
   stroke(v-.146,.013,black)
   stroke(v-.52,.011,'7d4731')
   stroke(v-.55,.01,'fff5c7')
   stud(np.where(ny<-.38,X-108,90),z-341,15)
   stud(np.where(ab(nx)>.64,y+740,90),z-338,17)
 elif name.startswith(('swing','bar','peg','weight','pedal','axle','hub')):
  fill('39364f',.35,.31)
  if name.startswith('swing'):
   stroke(u-.268,.083,'5d596d')
   stroke(u-.181,.018,'aea4ae')
   stud(y-697,z-335,27)
   stud(y-319,z-436,17)
  if name.startswith('bar'):
   mix(v>.58,black,.17,0)
   stroke(v-.697,.046,'b5adc3')
  if name.startswith(('hub','weight','pedal')):stud((u-.5)*38,(v-.5)*38,16)
 elif name=='plate':
  fill('28233a',.22)
  mix((u<.425)&(v>.631),white)
  if len(u):
   sakura(np.where((u<.425)&(v>.63),x,200),z-652,45,.04,pink,plum)
   stroke(np.where(v>.63,z-705,80),5,plum)
   stroke(np.where(v>.63,z-594,80),5,plum)
 elif name=='exhole':fill('150f23',.01)
 else:fill('2b2339',.31)
 # custom colour lighting. High chroma bounce in shadows, secondary rim, graphic bands of reflection
 key=n@[-.436,-.334,.827]
 kd=sat(.5+.5*key)
 rimlight=sat(.08+.58*nx+.61*nz-.16*ny)**5
 bounce=sat(-nz-.12)
 sheen=n@[-.49,-.574,.653]
 shine=bell((sheen-1)/.079)
 strip=bell((sheen-.82)/.033)*sat(nz+.32)
 out=base*(np.array([.596,.533,.674])+kd[:,None]*[.47,.56,.389])
 out+=rimlight[:,None]*[42,38,48]+bounce[:,None]*[29,12,27]
 out=out*light[:,None]
 out+=(gl*(shine*.46+strip*.18+rimlight*.27))[:,None]*[253,222,246]
 out+=(gl*bell((nz-.21)/.082)*sat(-ny+.45)*.105)[:,None]*[242,209,255]
 # bands in brushed and polished metal, kept in local rolling direction
 ref=1+.177*cs(4*pi*u)+.535*cs(4*pi*(u-.103))+.164*cs(10*pi*(u-.031))
 ref=ref*.784+.24*bell((u-.218)/.021)+.255*bell((u-.139)/.025)
 steel=base*ref[:,None]+(sat(.48-ref)*.78)[:,None]*[74,81,129]
 steel+=bell((ref-.903)/.071)[:,None]*[19,4,-15]
 out+=chrom[:,None]*(steel-out)
 out+=add
 out*=1-ao[:,None]*[.78,.856,.74]
 return out

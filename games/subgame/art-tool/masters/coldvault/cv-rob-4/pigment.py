import numpy as np
from numpy import sin,cos,pi,sqrt,exp,abs,clip
def blend(a,b,f):
 f=clip(f,0,1)[...,None]
 return a*(1-f)+b*f
def col(*a):return np.array(a,'f')
def add(a,b):return a+b[...,None]
def mul(a,b):return a*b[...,None]
def bell(a,w=1):return exp(-(a/w)**2)
def smooth(a):
 x=clip(a,0,1)
 return x*x*(3-2*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def image(n,x,y):
 p=images[n];h,w=p.shape[:2]
 return p[np.clip(y.astype('i'),0,h-1),np.clip(x.astype('i'),0,w-1)].astype('f')
def tile(n,x,y):
 x=abs((x+590)%1180-590)+17+627*(n%2)
 y=abs((y+590)%1180-590)+17+627*(n//2)
 return image('materials',x,y)
def noise(x,y,size):
 u=x/size;v=y/size
 i=np.floor(u);j=np.floor(v);a=smooth(u-i);b=smooth(v-j)
 i=i.astype('i');j=j.astype('i')
 return ((R[i%512,j%512]*(1-a)+R[(i+1)%512,j%512]*a)*(1-b)+(R[i%512,(j+1)%512]*(1-a)+R[(i+1)%512,(j+1)%512]*a)*b)
R=np.random.default_rng(3141).normal(size=(512,512)).astype('f')
def shade(c,P,J,I,U,T):
 key=c['key']
 x,y,z=P.transpose(2,0,1);X=abs(x)
 # two oblique axes to cross all UV seams
 p=x-y*.65;q=z+y*.32
 grain=noise(p,q,.63);fine=noise(p,q,1.86);coarse=noise(p,q,16);dirt=noise(p+z*.54,q+x*.44,5)
 m=0;rough=158;height=grain*.021;shade=1.;k=.00152
 def seam(d,along,width=1,alpha=1):
  nonlocal shade,height
  t=d/width
  stitch=(.5+.5*np.tanh(3*cos(along*1.45/width)))*bell(abs(t)-2.15,.57)
  shade=shade*(1+alpha*(stitch*.58-.46*bell(t,1.42)+.14*bell(abs(t)-3,2)-.09*bell(t,6)))
  height=height+width*alpha*(-1.1*bell(t,1.77)+stitch*.43+.29*bell(abs(t)-3,2))
 def wrinkle(r,g):
  nonlocal shade,height
  shade=shade*(1+g*(.084*bell(r-4,6)-.145*bell(r+3,5)-.062*bell(r+4,9)))
  height=height+g*(.82*bell(r-3,7)-.85*bell(r+3,5.4))
 leather=lambda: tile(0,p*2.93+x*.72+90,q*2.88+p*.4)
 dark=lambda: tile(2,p*2.5+367,q*2.53)
 if key=='face':
  Z=z+21
  # measured portrait landmarks at chin, mouth, nostrils, temples
  fy=np.interp(Z,[1546,1562,1574,1585,1593,1603,1611,1623,1644,1664,1694],[1185,1080,977,899,831,706,635,575,449,313,95]).astype('f')
  fx=637+7.03*x
  fy+=17*bell(X-27,13)*bell(Z-1585,11)+.49*X*ramp(1585-Z,0,30)
  fy=fy+55*bell(fy-597,52)*ramp(X,9,21)
  c0=image('portrait',fx,fy)
  # dissipate sunglass projection outside the lenses
  region=ramp(Z,1624,1632)*ramp(Z,1668,1660)*ramp(X,7,15)
  c0=blend(c0,image('portrait',fx,fy*0+673+coarse*8),.77*region)
  base=add(col(169,108,78),coarse*5+fine*4+grain*4)
  color=blend(c0,base,ramp(y,-58,-27))
  fur=image('shell',760+p*7,610+abs((z-1680)*2.6))
  color=blend(color,fur,np.maximum(ramp(y,-30,0),ramp(X,58,68)*ramp(Z,1588,1625)))
  k=.00082;rough=146+26*bell(y-10,37)
 elif key in ('hand','finger','skin'):
  skin=image('portrait',928+abs((p*5+130)%245-122),663+abs((q*6)%388-194))
  color=add(skin*.76+col(31,19,15),coarse*5+fine*4)
  if key=='hand':
   shade=.96+.07*sin(y*.26+z*.04)*bell(z-867,28)+.036*coarse-.21*bell(z-941,13)
   for j in [860,893,924]:
    wrinkle(z-j+4*sin(.08*y),.26)
  if key=='finger':
   wrinkle((I-3)*7,.54);wrinkle((I-5)*6,.32)
   nail=ramp(abs((J-2.5)/1.15)**2+abs((I-6.1)/1.15)**2,1.2,.7)
   color=blend(color,col(194,135,112),.65*nail);height+=nail*.5;shade*=.82+.17*ramp(I,0,2)
  if key=='skin':shade=.86+.12*cos(2*pi*U)
  rough=163;k=.001
 elif key=='enamel':
  Z=z+21;ang=np.arctan2(y+9,Z-1671)
  X2=x+grain*.16
  u=768+np.sign(X2)*np.interp(X,[0,23,66,94,106],[0,135,350,630,755]).astype('f')
  v=18+abs((ang+.08)*232)
  v+=ramp(abs(x),61,100)*32
  v=np.maximum(v,488-150*I)
  color=image('shell',u,clip(v,6,499))
  side=image('shell',np.where(x>0,1220,317)+y*2.18,clip(435-(Z-1624)*2.9,4,495))
  color=blend(color,side,ramp(X,64,90))
  color=add(color,dirt*3.4+fine*2.7)
  m=14;rough=111; k=.00083
  shade=.82+.18*ramp(I,.1,1)
 elif key in ('hair','wisp'):
  color=image('shell',(U*580+X*3+y+650)%1520,542+435*T)
  color=mul(color,1.02+.12*sin(p*.76+coarse))
  height+=sin(p*3+coarse)*.09;rough=151
 elif key in ('glass','frames','temple'):
  z0=z+21
  fw=abs(x)-40
  gloss=image('portrait',np.where(x>0,866,396)+np.sign(x)*fw*5,467-5.1*(z0-1640))
  if key=='glass':
   color=gloss*.94+col(7,6,7);rough=37;m=54;k=.00008;height*=.09
  else:
   color=dark()*.28+col(9,8,9)
   shade=.84+.44*bell(I-2,1.4)+.3*bell(I-4,.4)
   rough=81;k=.0011
 elif key in ('rim','flap','gasket'):
  color=dark()*(.68 if key=='rim' else 1.04)
  rough=128
  if key=='gasket':color*=.39
  elif key=='rim':seam((I-4.4)*6,U*650,.75);shade*=.6+.49*ramp(I,2,4)
  else:
   seam((J-2)*10,z);seam((J-6)*10,z);seam(z-1550,y)
 elif key=='silk':
  color=tile(3,p*4.65+221,q*4.61+65)*col(.92,.92,1.04)
  seam(8*(I-1.8),U*590,.82)
  shade*=.82+.22*ramp(I,0,2)
  height+=sin(p*1.71+q*2.2)*.05;rough=192
 elif key=='welt':
  color=leather()*.75
  seam((J-2)*2,T*260,.74)
 elif key in ('jacket','sleeve','pocket'):
  color=leather()*col(1.08,1.02,1.02)
  color=add(color*.57+col(56,26,17),coarse*3.5)
  rough=163
  if key=='jacket':
   j=J+(15 if c['part']==2 else 0)
   gap=np.interp(z,[990,1050,1100,1190,1250,1330,1400,1460],[70,63,54,46,40,35,31,26]).astype('f')
   tx=np.interp(z,[995,1027,1110,1270,1360,1430],[139,124,99,71,63,78]).astype('f')
   ty=np.interp(z,[990,1030,1180,1317,1400,1454],[1216,1096,735,354,150,21]).astype('f')
   u=np.where(j<4,tx*X/gap,tx+(j-4)*71)
   u=np.minimum(u,382+31*ramp(z,1133,1333))
   ty=np.where(j<3.37,ty*.876+49,np.minimum(ty,1180))
   src=image('jacket',626+np.sign(x)*u,ty)
   src=blend(src,leather(),ramp(X,92,70)*ramp(X,42,54)*ramp(z,1281,1292)*ramp(z,1320,1307))
   color=blend(color,src,ramp(j,9.1,7.8)*ramp(z,1414,1386))
   seam(z-1026,x-y,.95,ramp(j,7,9))
   seam(z-996,x-y,.8,ramp(j,7,9))
   # arched back yoke and darts 
   seam(z-1347+X*.058,p,1.24,ramp(y,0,45))
   seam(X-62-.00014*(z-1080)**2,q,1.13,ramp(y,12,60)*ramp(z,1350,1338)*ramp(z,1020,1043))
   seam(y-2,z,1.08,ramp(X,84,127))
   mask=ramp(j,4.8,5.2)*ramp(z,1022,1044)
   for t in (1077,1122,1195,1255):
    wrinkle(z-t-20*sin((p+t)*.032)+coarse*1.7,mask*(.3+.4*sin(p*.02+t))**2)
   bx=626+np.sign(x)*np.minimum((24-j)*50,327+48*ramp(z,1235,1330))
   by=np.interp(z,[990,1031,1349,1418,1460],[1239,1130,262,152,91]).astype('f')
   src=image('back',bx,by)
   color=blend(color,src,ramp(j,16,18.2)*ramp(z,1442,1400))
   shade=1+(shade-1)*(1-.88*ramp(j,14,17))
   stripe=ramp(abs(y+14),13,10)*ramp(z,1394,1409)
   color=blend(color,color*.69+col(105,114,100),stripe)
   shade*=.6+.4*ramp(z,981,1000)
  elif key=='sleeve':
   # ivory inset and contrast double top stitching
   D=(J-12)*13
   stripe=ramp(abs(D),13,11)*ramp(I,3,5)
   color=blend(color,color*.59+col(114,115,103),stripe)
   color=mul(color,.54+.46*ramp(I,2,4))
   seam(abs(D)-12,q,.91);seam(abs(D)-77,q,.86,.53)
   seam((I-6.7)*13,U*268,.94);seam((I-4.7)*10,U*268,.8);seam((I-42.48)*20,U*370,.85,.6)
   for j in [1031,1066,1101,1133,1161,1196,1228,1277,1324]:
    wrinkle(z-j+sin(.032*y+.033*x+j)*16+7*sin(.037*x)+coarse*1.35,.64*bell(z-1150,136)+.2)
  else:
   seam((I-1.4)*4,X,.7);seam((I-5.65)*4,X,.7)
   zipper=ramp(abs(I-3.5),.74,.5);teeth=(sin(X*2.34+2*np.sign(I-3.5))>.0)*ramp(abs(I-3.5),.55,.25)
   color=blend(color,add(col(32,19,17),teeth*146),zipper);height+=teeth*.7;m=teeth*170
  color=add(color,dirt*3+coarse*3)
 elif key in ('hips','jeans','loop','turnup'):
  color=tile(1,p*2.17+117,q*2.24)*col(1.04,1.08,1.17)
  color=add(color,coarse*3+grain*2)
  color=color*.39+col(45,37,33)
  rough=201;k=.00145
  if key=='jeans':
   seam((J-12)*21,z,1.45);seam((J-12)*21-7,z)
   seam((J-6)*19-36,z,.91,ramp(y,2,-16)*ramp(z,467,524))
   seam(z-581-6*sin(p*.036),p,.92,ramp(y,45,-66))
   shade*=1+.17*bell(z-552,42)*ramp(y,10,-44)
   for t in [282,314,366,431,474,510,546,615,709,759,789,819]:
    wrinkle(z-t+20*sin(.032*x+.016*y+t)+.13*y+coarse*1.85,.88-.61*bell(t-651,87))
   # rectangular workwear pocket on left thigh
   if np.mean(x)>0:
    D=np.maximum(abs(y+4)-59,abs(z-710+.04*y)-65)
    seam(D,q);seam(z-764+.04*y,y,1.16,ramp(abs(y+4),59,51));shade*=1-.09*ramp(D,1,-2)
  elif key=='hips':
   seam(X-6,z,1.2);seam(X-23,z,1,ramp(z,856,871)*ramp(y,0,-50))
   seam(z-895+(X-141)*.7,p,1.4,ramp(y,10,-35)*ramp(X,66,103))
   # rear patch pockets with pointed seats
   D=np.maximum(abs(X-91)-52,np.maximum(z-915+.1*X,820+abs(X-91)*.36-z))
   seam(D,p+q,1.5,ramp(y,20,85))
   seam(D+6,p+q,.83,ramp(y,20,85))
   for t in [856,877,908]:
    wrinkle(z-t-.16*x+10*sin(p*.032+t),.56*ramp(y,47,-19))
  else:
   color*=1.24
   seam((I-2)*9,U*300,.92);seam((I-4)*10,U*300,.92)
   seam((J-12)*19,z,1.3)
  if key in ('jeans','hips'):
   fy=np.interp(z,[253,485,581,815,885,948],[1418,943,735,349,163,78]).astype('f')
   x0=np.interp(z,[253,485,581,695,773,815],[155,133,124,112,102,93]).astype('f')
   xc=np.interp(z,[253,485,581,695,773,815],[251,225,215,192,185,165]).astype('f')
   ux=xc+1.69*(X-x0)
   ux=np.where(z>811,1.56*X,xc+1.3*(X-x0))
   fx=512+np.sign(x)*np.minimum(ux,np.where(z>887,261,308))
   front=image('denim',fx,fy)*col(.9,.95,1.)
   front=blend(front,color,ramp(front.min(axis=2),119,143)*ramp(abs(X-x0),32,55))
   wt=ramp(y,-12,-56)*np.where(z>811,1.,ramp(X-x0,-67,-36))*ramp(ux,304,281)
   color=blend(color,front,wt)
   by=np.interp(z,[253,489,634,817,883,944],[1423,963,704,374,215,112]).astype('f')
   ux2=np.where(z>811,1.59*X,xc+1.35*(X-x0))
   bx=512+np.sign(x)*np.minimum(ux2,296)
   rear=image('seat',bx,by)*col(.94,.97,1.)
   rt=ramp(y,24,76)*np.where(z>811,1.,ramp(X-x0,-70,-43))*ramp(ux2,297,275)
   color=blend(color,rear,rt)
   height=height*(1-.65*(rt+wt))+grain*.011
   shade=1+(shade-1)*(1-.91*(wt+rt))
 elif key in ('sole','tread','lace','boot','bag','lid','belt'):
  color=dark()
  if key=='boot':
   rough=143
   u=J-6
   seam((abs(u)-2.4)*13,z-y,.99)
   seam(y+108,x+z,1.25);seam(z-72+.31*(y-24),x-y,1.14,ramp(y,-28,6))
   seam(z-42,x-y,.75)
   shade*=1-.48*ramp(abs(u),2.4,1.9)*ramp(z,65,78)
   for t in [118,146,164,188]:
    wrinkle(z-t+6*sin(.08*y+t),.54)
  elif key=='lace':color=color*.8+col(52,40,26);height+=.12*sin(U*21+T*85)
  elif key in ('sole','tread'):
   color=color*.51+col(8,9,10)
   tread=ramp(sin(U*246+z*.07),-.35,.15)*ramp(z,18,11)
   height-=tread*2;shade*=1-.5*tread;rough=192
   seam(z-23,p,.96)
  elif key=='belt':
   seam(z-949,x-y,.9);seam(z-977,x-y,.9)
   color=mul(color,.87+.16*ramp(z,931,946))
  else:
   seam((J-6)*14,q,1.3);seam((J-14)*14,q,1.3)
   seam((I-2.2)*11,p,1.24);seam((I-5)*13,p)
   if key=='lid':color*=1.34
 else:
  color=dark()*.62+col(108,103,95)
  rough=94;m=211; k=.0011
  if key in ('brass','eyelet'):color*=col(1.18,1,.76);rough=128
  if key=='zip':
   t=ramp(sin(z*2.23+2*sin(2*pi*U)),.02,.22)
   color=mul(color,.24+t*.85);height+=t*.53
  else:shade=.7+.55*bell(I-2.85,.72)
 lum=color.mean(axis=2)
 height+=k*lum
 return color,shade,height,clip(rough+6*fine+3*dirt+4*grain-.27*(lum-100),26,245),m

"""Paint one mip-padded trim sheet. All colors below are artist sRGB."""
from PIL import Image
import numpy as np
from numpy import sin,cos,pi,abs,sqrt,arctan2,exp,maximum,minimum
from tiles import boxes
S=3
rng=np.random.default_rng(982)
tau=pi*2
clip=lambda a:np.clip(a,0.,1.)
def smooth(a):
 a=clip(a);return a*a*(3-2*a)
def col(c):
 if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype='f')
 if isinstance(c,(float,int)):return np.array([c,c,c],'f')
 if len(c.shape)==2:return c[:,:,None]
 return c
def mix(a,b,f):
 f=col(clip(f));return col(a)*(1-f)+col(b)*f
def ramp(t,*cs):
 k=int(len(cs)-1)
 out=col(cs[0])
 for i in range(k):out=mix(out,cs[i+1],t*k-i)
 return out
def band(t,mid,r,soft=.01):
 return smooth((r-abs(t-mid))/soft+.5)
def ga(t,r):return exp(-(t/r)**2)
def rnd(a,b=0):
 return (sin(a*23.454+b*103.28)*143.417)%1
def noise(x,y,fx,fy):
 u=x*fx;v=y*fy
 i=np.floor(u);j=np.floor(v)
 s=smooth(u-i);t=smooth(v-j)
 return ((rnd(i,j)*(1-s)+rnd(i+1,j)*s)*(1-t)+(rnd(i,j+1)*(1-s)+rnd(i+1,j+1)*s)*t)-.5
def paint(c,f):
 global rgb
 rgb=mix(rgb,c,f)
def add(k,a=1):
 global rgb
 rgb=rgb+col(k)*(col(a) if isinstance(a,np.ndarray) else a)
def dist(x,y,rx,ry=None):return sqrt((x/rx)**2+(y/(ry or rx))**2)
def goldbutton(x,y,rx,ry):
 r=dist(x,y,rx,ry)
 paint('431e20',.92*ga(dist(x,y+ry*.22,rx,ry),1.18))
 paint(ramp(r,'f2a322','ffc635','ab4e12','ffd764'),smooth((1.08-r)*9))
 paint('fff7b5',ga(dist(x+rx*.28,y-ry*.4,rx,ry),.36))
def strokes(u,v):
 return noise(u,v,26,5)*15+noise(u,v,64,12)*10+noise(u,v,145,28)*8
def wood(u,v,freq=9):
 t=u+.017*sin(11*v+u*28)+.035*noise(u,v,10,4)+.011*noise(u,v,36,8)
 return sin(t*tau*freq+sin(t*17+v*7))*8+sin(t*freq*12+v*5)*3+strokes(t,v)+noise(t,v,19,3)*24-23*ga((t*freq%1)-.5,.057)
def ball(t):return .54+.35*cos((t-.39)*tau)+.09*sin(t*tau*2)
def mould(y,*pal):
 return ramp(y,*pal)
def shade(x,y):
 return cos((x-.35)*tau)*.38+.53+.08*sin(x*4*tau+y*1.5)
def plaster(x,y):
 k=x*.78-y*.41+noise(x,y,14,15)*.06
 return strokes(k,y)*.6+noise(x,y,12,10)*14+noise(x,y,23,16)*8+noise(x,y,4,4)*13
def door_window(n):
 # x across, y up. The arched edge is modeled over the upper portion.
 u=x-.5
 isdoor=n=='door';arched=n!='window'
 h=1.55 if isdoor else (1.35 if arched else 1.13)
 v=y*h
 arc=sqrt(u*u+maximum(0,v-(h-.5))**2) if arched else maximum(abs(u),v-h+.5)
 a=maximum(arc,.5-v)
 d=.5-a
 paint(ramp(y,'37212b','734531','542622','38202b'),1)
 paint(ramp(d,'422129','986142','ffcc74','773822'),band(d,.09,.077))
 if n=='arch':
  t=np.where(v>h-.5,arctan2(u,maximum(v-h+.5,.00001))*5/pi+.5,v*4)
  paint(ramp(d/.165,'6e3540','cca482','fff2c2','ffedc1','a86545','5c2830'),band(d,.086,.083))
  add(-50,band(t%1,.02,.034)*band(d,.09,.068))
  add(45,band(t%1,.09,.032)*band(d,.09,.058))
 else:
  paint(ramp(d/.147,'452132','935034','ffbd60','b85e2d','8e3b24','572028'),band(d,.072,.075))
  add(wood(arc*2,y)*.48,band(d,.078,.055))
 if isdoor:
  f=(u*5+.5)%1
  paint(ramp(y+.08*cos(x*12),'083039','0b6366','149b9a','1fc4ba','137782'),smooth((d-.124)*150))
  add(wood(x,y,14)*.66-59*ga(f,.048)+31*ga(f-.09,.054)-52*ga(d-.14,.06),smooth((d-.135)*180))
  # porthole with brass lip
  r=dist(u,v-.982,.22)
  paint('39212a',.96*ga(dist(u,v-.944,.22),1.2))
  paint(ramp(r,'e79620','ffe56e','ffcf53','873124','fff4a5','e28b16','ffdf6c'),smooth((1-r)*18))
  paint(ramp((v-.84)*3.6,'ff9425','fff587','ffa22c'),smooth((.678-r)*28))
  paint('96401a',maximum(band(u,0,.012),band(v,.98,.012))*smooth((.68-r)*30))
  goldbutton(.17-u,v-.60,.048,.048)
  r2=dist(u-.17,v-.50,.067,.084)
  paint('44242a',ga(r2-1,.37))
  paint(ramp((v-.4)*5,'ec8b17','fff068','b25817','fff4af'),band(r2,1,.225,.16))
  for vv in [.31,.79]:
   paint('26333a',band(v,vv,.025)*band(u,-.312,.081))
   goldbutton(u+.26,v-vv,.016,.016)
 else:
  g=.168 if arched else .139
  f=smooth((d-g)*130)
  t=.30+.6*ga(y-.49,.31)+.13*cos(x*16)+.08*sin(y*12)-.5*ga(d-g,.065)
  paint(ramp(t,'d0560b','ff9921','ffdc4a','fff7ae','fffed2'),f)
  add(26,band((x-y*.46)%1,.21,.035)*f)
  for b in [abs(u),abs(v-h*.548)]:
   paint('dc5710',.45*ga(b,.052)*f)
   paint(ramp(b/.028,'743126','a4431b','ffbb44'),band(b,0,.026)*f)
  if not arched:
   for b in [.065,h-.063]:
    v2=(v-b)/.137+.5
    paint(ramp(v2,'3a1825','763127','bc582a','ee9840','ffd780'),band(v2,.5,.5))
    add(wood(v*2,x)*.43,band(v2,.5,.32))
    for z in [-.41,.41]:goldbutton(u-z,v-b,.024,.024)
def tile(n):
 global rgb
 if n=='roof':
  # Layered clay shingles. Rounded noses, warm lower rim, dark undercuts.
  paint('641f29',1)
  for i in range(5):
   a=x*7+.5*(i%2)
   f=a%1-.5
   t=5*y-i-.31*abs(f*2)**3+.022*sin(13*a)
   p=t+.08*cos(f*6)
   c=ramp(p,'842127','e24324','ff6932','f75125','d83623','922129','741a26')
   c+=col(wood(x+.004*sin(y*33),y,20)*.53+noise(x,y,9,6)*18+rnd(np.floor(a),i)*21-10)
   c+=col(38*ga(t-.126,.04)+16*ga(abs(f)-.40,.044)-46*ga(abs(f)-.502,.044)-28*ga(t,.046))
   c+=col(16*ga(f+.21,.09)*ga(t-.35,.3))
   paint('531932',ga(t,.14)*.84)
   paint(c,smooth(t*46+.5))
  add(-61,ga(y-1,.04))
 elif n in ('door','window','arch'):door_window(n)
 elif n in ('lime','red'):
  bright=shade(x,y)
  # courses of irregular, limewashed stone
  a=y*6+noise(x,y,13,8)*.063; b=x*17+np.floor(a)*.46+noise(x,y,12,8)*.08
  d=minimum(abs((a+.5)%1-.5)*1.5,abs((b+.5)%1-.5))
  s=noise(x,y,13,4)*.09+bright*.72+.245-.44*ga(y-1,.184)-.18*ga(y,.116)
  paint(ramp(s,*(['782234','a3222f','d8322a','f94e2b','ff7640'] if n=='red' else ['725059','b88773','dfbb96','ffe4ba','fff5d8'])),1)
  add(plaster(x*1.8,y)+rnd(np.floor(b),np.floor(a))*8-4)
  add(-28,ga(d,.025)*clip(.32+noise(x,y,7,8)*1.7))
  add(16,ga(a%1-.04,.027))
  if n=='red':
   # Frieze just under the top and bottom reveal
   for yy in [.157,.843]:
    r=abs((x*20)%1-.5)*2+abs(y-yy)*9
    paint('912137',.55*band(r,.48,.32))
    paint(ramp(bright,'efa35e','fff4bd'),band(r,.48,.227,.036))
   for yy in [.044,.956]:
    paint('ffd37b',.82*ga(y-yy,.009))
 elif n=='lamp':
  a=x*4%1
  f=.23+.86*ga(y-.51,.38)+.12*sin(19*x)-.26*ga(a,.085)-.26*ga(a-1,.085)
  paint(ramp(f,'d95014','ff9622','ffd03f','ffef7e','fffbd1','fffff5'),1)
  add(33,band((x-y*.21)% .25,.11,.014))
  for d,w in [(abs(a-.5),.022),(abs(y-.59),.022),(minimum(a,1-a),.057)]:
   paint('df7121',.5*ga(d,w*1.9))
   paint(ramp(d/w,'603626','a8551c','f9c24a'),band(d,0,w))
 elif n in ('wall','emblem'):
  t=.65+.28*ga(y-.47,.35)-.35*ga(y-1,.19)-.27*ga(y,.10)-.33*ga(abs(x-.50)-.50,.112)
  paint(ramp(t,'714347','ba805e','e8bb8a','ffe3af','fff5d5'),1)
  add(plaster(x,y))
  if n=='emblem':
   # seaward guild sign, a framed sunrise over two curling waves
   X=x-.5;Y=(y-.535)*.88
   R=sqrt(X**2+Y**2)
   angle=arctan2(Y,X)
   for k in [-1,1]:
    a=abs(X*k+.5-y*.72)
    t=smooth((.377-y)*80)*smooth((.299-R)*-48)
    paint('783c27',.55*ga(a,.068)*t)
    paint(ramp(a/.055,'f5ac55','a9542a','66332b'),band(a,.026,.029)*t)
    add(wood(a*3,y),band(a,0,.049)*t)
    goldbutton(X*k+.384,y-.16,.021,.022)
   paint('6c3023',.6*ga(R-.29,.035))
   paint(ramp(R*3.3,'854524','a15126','a15126','9a4425','592431','cb6225','ffdb61','a14426'),smooth((.305-R)*120))
   paint(ramp(y,'123042','0b414c','096369','1fa59e','54cfbd'),smooth((.251-R)*120))
   paint('ffdf86',ga(R-.262,.005))
   paint('ffcb51',ga(R-.224,.004))
   paint('ffe589',band((angle*12/tau+.5)%1,.5,.058)*band(R,.155,.041)*smooth((Y+.006)*150))
   paint(ramp(y*3-1.24,'ee6231','f87d23','ffcd36','fff291'),smooth((.102-R)*110))
   paint('fff3b7',ga(R-.098,.006))
   for i in range(3):
    t=Y+.045+i*.055-.018*sin(35*X+i*1.1)
    mask=smooth((.219-R)*120)
    paint(ramp(.5+9*t,'124053','0f807e','21b8ac'),mask*smooth(-t*130))
    paint('fff5c6',ga(t,.009)*mask)
   add(wood(x,y)*.42,band(R,0,.293))
   for i in range(8):
    goldbutton(X-.278*cos(i*pi/4),Y-.278*sin(i*pi/4),.011,.011)
 elif n=='beam':
  paint(ramp(x,'43222a','a85b2e','e19745','ab572c','723126','361d24'),1)
  add(wood(x,y,8))
  add(-60,ga(y-1,.15)+ga(y,.10))
  for yy in [.092,.88]:
   goldbutton(x-.45,y-yy,.226,.029)
 elif n in ('pile','bark'):
  if n=='pile':
   t=.28+.51*shade(x,y)+.12*cos(x*8*pi)-.37*ga(y-1,.23)-.32*ga(y,.36)
   t+=.14*ga(y-.52,.18)
   paint(ramp(t,'282739','523037','85442a','b06433','e19446','ffcb75'),1)
   add(wood(x,y,19))
   add(-39,ga(y-.828,.023))
   add(20,ga(y-.793,.009))
   # sea stain and ridge of salt, and three courses of rope binding
   s=y+.028*noise(x,y,14,3)+.017*noise(x,y,80,4)
   paint(ramp(y+.21*shade(x,y),'192f3f','33505a','42817b','98a272','fff0bd'),.68*smooth((.473-s)*27))
   for i in range(3):
    v=y-.545-.038*i; a=(x*34+v*15)%1
    paint('43242a',.86*ga(v+.007,.029))
    paint(ramp(.4*shade(x,y)+.48*ga(v-.003,.015)+.1*sin(a*tau),'77402c','b97234','ffbf61','fff2bc'),band(v,0,.018,.005))
    add(-37,ga(a-.83,.082)*band(v,0,.018))
  else:
   u=x+.045*sin(y*7+x*13)+.032*noise(x,y,9,3)
   v=.355+.54*shade(x,y)+.12*sin(u*42+y*5)-.35*ga(y-1,.22)-.21*ga(y,.08)
   paint(ramp(v,'362331','522b2a','91462a','cf7532','ffbd62'),1)
   add(wood(u,y,13)*1.25)
   for cx,cy in [(.137,.263),(.393,.452),(.82,.185),(.56,.643)]:
    k=x-cx+.17*(y-cy)
    r=dist(k,y-cy,.026,.066)
    paint('66301e',.82*ga(r,.81))
    add(34,ga(r-.934,.169))
    add(-42,ga(r-1.25,.108))
   add(-36,ga(y-.761,.041))
 elif n in ('leaf','grass','moss','cap'):
  # Round layers of leaf fans; small highlights follow the growth direction.
  if n in ('grass','moss'):
   t=.641+.138*sin(10*x-3*y)+noise(x,y,6,7)*.237
   X=(x-.5)*6.4; Y=(y-.5)*5.6
   if n=='grass':
    t+=.14*ga(sqrt(X**2+Y**2)-2.54,.26)
    # Shadows stretch away from the sun across the turf
    for X0,Y0,r in [(-.599,-.291,.67),(1.278,.812,.49),(-1.81,.465,.53),(1.648,-.698,.48),(-.809,-1.464,.42)]:
     t-=.62*ga(dist(X-X0,Y-Y0,r,r*.82),1.435)
     t-=.135*ga(dist(X-X0+.47,Y-Y0+.12,r*1.54,r),1.41)
   else:t=.15+.61*y+.07*cos(x*18)+.101*sin(x*71+y*4)+.10*ga(y-.57,.25)
   paint(ramp(t,'173e42','376b40','73a732','b6d83e','fff388'),1)
   u=x+.013*sin(13*y+23*x)
   add(strokes(u*1.4,y*(2.92 if n=='grass' else .5))*.87+noise(u,y,52,16 if n=='grass' else 3)*17)
   for i in range(140):
    a=rng.random(); b=rng.random();l=rng.uniform(.02,.06) if n=="grass" else rng.uniform(.13,.38)
    r=dist(x-a+(y-b)*rng.uniform(-.19,.19),y-b,.002+rng.random()*.006,l)
    add(rng.uniform(-54,56),smooth((1-r)*3))
   add(-23,ga(y,.055))
  else:
   t=.04+.86*y+.23*noise(x,y,7,5)+.075*cos(x*tau*2)
   if n=='cap':t+=.12
   pal=['103242','0c574e','118061','32af5b','8cd54c','d8f669']
   paint(ramp(t,*pal),1)
   for j in range(5):
    a=x*11+j*.5+.32*sin(19*x+j)+.081*sin(y*14)
    u=a%1-.5; node=rnd(np.floor(a),j)
    v=y*5-j-.34*(2*u)**2-.32*node+.38
    z=abs(u)+v*.08
    # layered sprays, light down the feathered tips
    k=(.11*node+.05*sin(a*6)-.16*ga(v+.13,.35)-.12*ga(abs(u)-.49,.062)+.12*ga(v-.22,.22))
    paint('003b49',.35*ga(v,.15)*band(v,.40,.623))
    paint(ramp(t+k,*pal),smooth(v*16)*smooth((1.32-v)*2.5))
    add(22,ga(v-.124-.12*sin(a*21),.03)*ga(u,.35))
    add(13,ga(z% .19-.094,.026)*ga(v-.41,.32))
   add(strokes(x+.08*y,y)*.6)
   for i in range(4):
    u=x+.022*i*sin(y*7+4*i)
    f=(u*19)%1-.5
    add(14,ga(f,.12)*ga((y*7+i*.25)%1-.47,.2))
 elif n=='sand':
  u=y+.041*noise(x,y,8,4)+.016*sin(25*x+y*6)
  paint(ramp(u,'88624d','ca854f','f8b660','ffdb83','fff0a9','c58a45'),1)
  add(plaster(x,y)*.6+noise(x,y,7,23)*14)
  for i in range(90):
   a=x-rng.random();b=y-rng.random()
   r=dist(a,b,.002+.009*rng.random(),.003+.009*rng.random())
   add(-52,ga(r,1))
   add(45,ga(dist(a,b-.011,.006,.009),1))
 elif n=='rock':
  # Chiselled basalt. Broad facets, secondary bevel, crooked sparse fault lines.
  a=x+.047*sin(y*5)+.015*noise(x,y,7,7)
  d=abs(a-.5)
  k=.055+.84*y+.11*cos(3*x-1.32)-.33*ga(d-.52,.156)
  f1=y+x*.37-.81
  f2=x-.28-.17*y
  f3=x+y*.329-.918
  k+=.055*smooth(f1*34)-.068*smooth(f2*63)-.086*smooth(f3*43)+.039*noise(a,y,5,6)
  paint(ramp(k,'172d42','303655','4c4966','696583','9c8fa3','dac7b4'),1)
  add(27,ga(f1,.013)*smooth(f2*20))
  add(17,ga(f2,.012)*smooth(-f1*10))
  add(strokes(.55*x+.21*y,y)*.56+noise(x,y,15,12)*9)
  for i in range(17):
   u=rng.random();v=rng.random()
   a=x-u; b=y-v-.24*a
   add(-23,ga(a,.06)*ga(b,.01))
   add(19,ga(a,.056)*ga(b+.013,.009))
  for u,v,s in [(.28,.43,-1),(.65,.77,1)]:
   f=x-u-.25*(y-v)*s-.095*abs(y-v)-.026*sin(16*y)
   add(-31,ga(f,.009)*ga(y-v,.206))
   add(18,ga(f+.015,.008)*ga(y-v,.184))
 elif n in ('fascia','knee','boards','lintel'):
  t=y
  if n=='fascia':
   paint(ramp(t,'643027','af4b1c','f58e1d','ffc640','f6a327','ffd849','ffea80'),1)
   add(wood(y*.56,x)*.58-45*ga(y-.27,.026)+42*ga(y-.33,.03))
  elif n=='knee':
   paint(ramp(x,'4b2121','8c4023','da7631','f7ac47','9e482a','5a2623'),1)
   add(wood(x,y)*.8-74*ga(y-1,.115)-53*ga(y,.109))
   add(36,ga(y-.069,.018))
   r=abs(x-.5)*3+abs(y-.59)*2.7
   paint('fff2b4',band(r,.32,.27))
  else:
   a=y if n=='lintel' else (x*7)%1
   paint(ramp(a,'51272a','975029','ca7338','f8a951','ffd47a'),1)
   if n=='lintel':add(wood(y,x)*.77-48*ga(y-.13,.035)+28*ga(y-.9,.03))
   else:
    paint(ramp(y,'62292b','a84b23','cf7430','e79442','ffcd73'),1)
    add(wood(y,x)*.84-61*ga(a,.051)-40*ga(a-1,.042)+25*ga(a-.117,.054))
    goldbutton(a-.5,y-.48,.083,.068)
 elif n=='gable':
  paint(ramp(y,'94512e','da7331','ffbb57','ae5e2f','6a2f28','382131'),1)
  add(wood(x,y,14)-48*ga((x*9)%1-.48,.047))
  u=abs(x-.5)
  v=y+.14*(u*2)**2
  # inset scalloped painted gable
  a=(x*9)%1-.5
  b=v-.21-.071*(a*2)**2
  paint('361d24',ga(b+.02,.052))
  paint(ramp(b*1.65,'922328','f25524','ee4427','a32424','64202e'),smooth(b*130))
  add(wood(x,y)*.7-50*ga(abs(a)-.5,.043)+46*ga(b-.028,.01),smooth(b*135))
  r=minimum(u*7.8+abs(y-.492)*4,abs(u-.126)*10+abs(y-.44)*5)
  paint('fff5cf',band(r,.29,.235))
 elif n=='deck':
  a=(x*7)%1
  paint(ramp(.29+.36*ga(a-.52,.58)+.17*y+.24*rnd(np.floor(x*7)),'602a25','aa5727','e69544','ffd277'),1)
  add(wood(x,y,26)-62*ga(a,.052)+26*ga(a-.09,.04)-27*ga(a-1,.04))
  add(-58,clip((.439-maximum(abs(x-.5),abs(y-.5)))*9))
  for k in [.045,.955]:goldbutton(a-.49,y-k,.064,.01)
 elif n=='dome':
  u=(x*4)%1
  t=.14+.53*y+.25*ga(y-.52,.24)-.19*ga(y-1,.14)+.09*cos(x*tau)
  paint(ramp(t,'641a30','a11b2c','dc3421','fb5824','ff9450'),1)
  add(wood(x,y,16)*.59-67*ga(u,.068)-41*ga(1-u,.056)+38*ga(u-.097,.034))
  add(41,ga(y-.104,.018)+ga(u-.27,.091)*ga(y-.65,.23))
 elif n in ('iron','brass','teal','stone'):
  palette={
  'iron':['191729','303145','5a5370','9e8b91','c2b4b1'],
  'brass':['6c2820','bd5816','ffab19','ffe053','fffac3'],
  'teal':['0b2635','103f48','08636b','15a6a2','74f0ce'],
  'stone':['6b3640','ad6749','eba469','ffe2ac','fff9d7']}
  f=.05+.77*y+.18*cos((x-.36)*tau)+.06*sin(x*4*tau)+.23*ga(x-.28,.04)*ga(y-.68,.29)
  paint(ramp(f,*palette[n]),1)
  add(plaster(x,y)*.42)
 elif n=='ring':
  f=ball(y+.068*cos(x*tau))*.91+.09*sin(x*tau)
  paint(ramp(f,'631d2b','b92724','fb5023','ff9f59'),1)
  paint(ramp(f,'743f36','e5a972','fff5cf','ffffff'),band((x*4)%1,.5,.24))
  add(31,ga(y-.49,.056))
 elif n=='chimney':
  a=x*4%1;b=(y*4)%1
  t=.3+.45*shade(x,y)+.1*sin(a*pi)-.20*ga(y-1,.15)
  paint(ramp(t,'242234','40384b','61586c','99818a'),1)
  add(plaster(x,y)-41*ga(b-.05,.058)+33*ga(b-.146,.05)-27*ga(a,.045))
 elif n in ('wave','spray'):
  water(n)
 else:raise RuntimeError(n)
def water(n):
 if n=='spray':
  paint(ramp(y+.074*cos(x*tau),'277c9d','72c8ca','d1f5e5','fffadb','ffffff'),1)
  add(38,ga(x-.34,.075)*ga(y-.7,.125))
  return
 # v up over crest, down the back. Whiskers pulled around the shoulder.
 u=x-.104*sin(y*6.0+.3)+.016*sin(19*x+y*15)
 t=y+.013*sin(26*x+sin(y*22))+.018*noise(u,y,12,8)
 paint(ramp(t,'083957','116b82','13a8b2','4ce9e1','168fac','2dc7c9','82f3de','28cbd0','1c9eb6','137c9e','0d546f'),1)
 add(strokes(1.6*u,y)*.64+noise(u,y,16,5)*21)
 # turn the horizontal stroke of the undertow into the contrasting curl
 for v in [.18,.817]:
  f=y-v-.022*sin(19*x+sin(32*x))-.013*cos(38*x-1.5)
  add(26,ga(f,.018))
  add(21,ga(f+.013,.007))
  add(-18,ga(f-.029,.045))
 for i in range(39):
  a=i/39+rng.uniform(-.01,.01)
  v=rng.uniform(.18,.84)
  b=x-a-.077*sin(6*y+31*a)-.013*sin(18*y+33*a)
  add(rng.uniform(18,47),ga(b,rng.uniform(.002,.013))*ga(y-v,rng.uniform(.07,.23)))
  add(-18,ga(b+.008,.008)*ga(y-v,.20))
 for j in range(2):
  a=(x+.005*sin(y*46))*13+.48*j+.35*sin(22*x)
  u=a%1-.5
  v=(y-.51)*(2*j-1)
  e=v-.078-.012*sin(x*28)-.035*sqrt(clip(1-(u*2)**2))-.015*sin(131*x)
  add(-53,ga(e-.018,.032))
  add(18,ga(e-.08,.025))
  paint('92fff0',.7*ga(e-.022,.006))
  paint(ramp(e*6+1,'fffde9','fffde9','fff9df','ebfffc','93d6df'),smooth(.5-e*100)*smooth((v+.03)*50))
  # Soft shadow and reflected teal on the rolled foam lip
  swash=ga(e+.011,.033)*smooth(-e*195)
  paint('419fbb',swash*.39)
  add(17,ga(e+.048,.013))
  add(-18,ga(abs(u)-.49,.044)*ga(e+.048,.056))
  # scalloped swash and eddies just below the foam
  for i in range(21):
   k=rng.uniform(0,1); yy=rng.uniform(.12,.238)
   r=dist(x-k+(v-yy)*.13,v-yy,.002+rng.random()*.009,.008+rng.random()*.02)
   paint('dafff4',.8*band(r,.62,.38,.25))
 for i in range(7):
  a=x-(i+.44)/7;b=y-(.329+.024*sin(17*i))
  xx=a*22; yy=b*12
  r=sqrt(xx**2+yy**2); t=arctan2(yy,xx)/tau+.5
  f=r-.19-.91*t
  paint('dcffed',ga(f,.111)*smooth((1-t)*3)*smooth(t*6))
  paint('8df7eb',ga(f-.20,.038)*smooth((1-t)*3)*smooth(t*6))
atlas=Image.new('RGB',(1024,1024))
for n,(l,b,w,h) in boxes.items():
 u=(np.arange((w-10)*S,dtype='f')+.5)/((w-10)*S)
 v=(np.arange((h-10)*S,dtype='f')+.5)/((h-10)*S)
 x,y=np.meshgrid(u,v)
 rgb=np.zeros((*x.shape,3),'f')
 tile(n)
 if n in ('wave','sand','bark','moss','leaf','lime','red','pile','brass','iron','stone','teal','dome','chimney','ring'):
  # Cross-fade the two sides of wraps before extending their gutters.
  z=.041 if n in ('sand','moss','wave') else .019
  paint(rgb[:,::-1],.5*smooth(1-minimum(x,1-x)/z))
 rgb+=rng.normal(0,2.1,x.shape)[:,:,None]
 im=Image.fromarray(np.uint8(rgb.clip(0,255))).resize((w-10,h-10),Image.Resampling.LANCZOS)
 atlas.paste(Image.fromarray(np.pad(np.array(im),((5,5),(5,5),(0,0)),mode='edge')),(l,b))
atlas.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('tmp/harbour.jpg',quality=98,subsampling=0)

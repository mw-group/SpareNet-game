"""Full-size sculpt layers. Heights are in millimetres, pigments in sRGB.
Each scan contains two or three separate material paintings."""
import numpy as np
from math import pi
import os,model
sin,cos=np.sin,np.cos
def sat(a):return np.clip(a,0.,1.)
def smooth(a):
 a=sat(a);return a*a*(3.-2.*a)
def g(d,w=1):return np.exp(-np.square(d/w))
def rgb(a):return np.asarray(a)[...,None]
def blend(a,b,p):return a+(b-a)*rgb(p)
def box(x,y,a,b,r=0):
 u=abs(x)-a+r;v=abs(y)-b+r
 return np.minimum(np.maximum(u,v),0)+np.hypot(np.maximum(u,0),np.maximum(v,0))-r
def init():
 import bpy
 global scans,noise
 scans={}
 for name in ['veneer','bluing','canvas']:
  pic=bpy.data.images.load(os.path.abspath('source/'+name+'.png'))
  w,h=pic.size;tmp=np.empty((h,w,4),'f');pic.pixels.foreach_get(tmp.ravel())
  scans[name]=np.ascontiguousarray(tmp[::-1,:,:3])*255
  bpy.data.images.remove(pic)
 noise=np.random.default_rng(315).standard_normal((512,512),dtype='f')

def sample(A,x,y):
 i=np.floor(x).astype('i');j=np.floor(y).astype('i');a=x-i.astype('f');b=y-j.astype('f')
 if A.ndim==3:a=rgb(a);b=rgb(b)
 def row(j):
  l=A[j%A.shape[0],i%A.shape[1]]
  return l+(A[j%A.shape[0],(i+1)%A.shape[1]]-l)*a
 return row(j)*(1-b)+row(j+1)*b

def scuffs(w,h,rng):
 paint=np.zeros((h,w),'f')
 for i in range(int(w*h/2200)+3):
  x=rng.random()*w;y=rng.random()*h
  l=rng.exponential(24)+3;angle=rng.normal(.14,.36) if i%2 else rng.random()*pi
  d,e=cos(angle)*l,sin(angle)*l
  b=max(0,int(min(x,x+d))-4);c=min(w,int(max(x,x+d))+5);j=max(0,int(min(y,y+e))-4);k=min(h,int(max(y,y+e))+5)
  Y,X=np.mgrid[j:k,b:c];U=X-x;V=Y-y
  p=(U*d+V*e)/l**2;q=(V*d-U*e)/l
  paint[j:k,b:c]+=g(q,rng.uniform(.47,1.32))*sat(5*p)*sat(5-5*p)*rng.uniform(.16,1.25)
 return paint

def sculpt(key,info):
 w,h=np.array(model.layout[key][2:])+1
 rng=np.random.default_rng(817+sum(ord(c)*(i+1) for i,c in enumerate(key)))
 x=np.arange(w,dtype='f')[None,:];y=np.arange(h,dtype='f')[:,None]
 U=x/(w-1);V=y/(h-1)
 if 'P' in info:
  s=np.interp(U,info['us'],info['S']).astype('f')
  t=np.interp(V,info['vs'],info['T']).astype('f')
  px=(h-1)/(2*info['T'][-1])
 else:
  a,b=info.get('dims',[w/5,h/5]);s=U*np.float32(a);t=V*np.float32(b)
  px=(h-1)/b
 d=abs(t)
 def n(r,b=1):
  return sample(noise,x/r+rng.random()*300,y/(r*b)+rng.random()*300)
 def scan(name,i,num,offset,offy):
  # adjacent offset passes avoid any directional periodic seam
  A=scans[name];H,W=A.shape[:2];q=H//num
  xx=(x+offset)%(W-40);yy=(y+offy)%(q-40)
  return A[i*q+20+yy.astype('i'),20+xx.astype('i')]
 def pair(name,a,b,total):
  # Two scans are crossfaded at crops, always sampled at native resolution.
  A=scans[name];q=A.shape[0]//total
  dx=int(rng.uniform(0,500));dy=int(rng.uniform(0,180))
  A1=scan(name,a,total,dx,dy);A2=scan(name,b,total,dx+A.shape[1]//2,dy+q//2)
  def weight(x,y):
   return np.minimum(abs(sin((x/(A.shape[1]-40))*pi)),abs(sin((y/(q-40))*pi)))
  m=weight(x+dx,y+dy);l=weight(x+dx+A.shape[1]//2,y+dy+q//2)
  return blend(A1,A2,smooth((l-m+.5)*.96))
 broad=n(142);mid=n(38);small=n(9);grain=n(2.36);fine=rng.standard_normal((h,w),dtype='f')
 err=.36*mid+.44*small+.4*grain+.23*fine
 chip=smooth((err+.53*n(4,.48)-1.43)*2.4)
 mark=scuffs(w,h,rng)*sat(.65+.35*err)
 polished=sat(.47+.18*mid+.26*small+.19*grain)
 # oil-rich bluing over rolled steel, tiny ochre oxide pits in the coating
 A=pair('bluing',0,1,2)
 lum=A.mean(-1); oxide=sat((A[:,:,0]-A[:,:,2]+3)*.048)
 pitting=sat(-.8-small*.27-err*.55)
 color=(A-lum[...,None]*.22)*.64+np.array([20,23,27],dtype='f')+rgb(3*broad+2*mid+2*grain+fine*2.15)
 color+=rgb(oxide)*np.array([15,5,-4],'f')
 rough=sat(.488+.047*mid+.048*grain+.039*fine+.092*oxide+.064*broad-.0012*(lum-55))
 metal=sat(.82-.18*oxide+.04*grain-.05*broad)
 height=.004*grain+.0028*fine-.028*pitting
 wear=mark*.56+chip*.24
 dirt=np.zeros((h,w),'f')
 def add(q):
  nonlocal height
  height+=q
 def stain(q):
  nonlocal dirt
  dirt=np.maximum(dirt,q)
 def rub(q):
  nonlocal wear
  wear=np.maximum(wear,q*sat(.55+err*.46+polished*.32))
 def seam(q,r=.34,depth=.23):
  add(-depth*g(q,r));stain(.82*g(q,r*.94)+.18*g(q,3*r));rub(g(q-r*1.55,r*.65)*.48)
 def stamp(q,h=.6,w=.72):
  add(h*smooth(.5-q/(2*w)));stain((.23*g(q-w,1.3*w)) if h>0 else .19*smooth(.5-q/w))
  rub(.46*g(q+np.sign(h)*w,w*.63))
 def coat(q,c,m=.03,r=.6):
  nonlocal color,rough,metal
  q=sat(q)
  color=blend(color,np.asarray(c,dtype='f'),q);metal+=q*(m-metal);rough+=q*(r-rough)
 def screw(X,Y,r,slot=0):
  q=np.hypot(X,Y)-r
  seam(q+.31,.31,.31);stamp(q,.58,.34)
  add(.48*sat(1.-((q+r)/r)**2));rub(.61*g(q+.43,.24))
  coat(smooth(-q*2),rgb(51+4*small+3*grain)*np.array([.97,1,1.04],'f'),.89,.39)
  if slot:
   a=cos(slot)*X+sin(slot)*Y;b=cos(slot)*Y-sin(slot)*X
   cut=box(a,b,.79*r,.52,.15)
   add(-.72*smooth(.45-1.5*cut));stain(.94*smooth(.54-1.55*cut))
   rub(g(cut-.36,.18)*.73)
 def wood(mask,a,b):
  A=pair('veneer',a,b,3)
  q=A.mean(-1)
  l=sample(noise,x/63,y/2.25+sin(x/120+mid*.035)*2.33)
  pores=n(10,.084)
  old=rgb(.96+.036*broad+.05*l+.016*pores)
  # lightly ruby shellac, abrade through the varnish to pale sapwood
  base=(A*np.array([.91,.95,.84],'f')+np.array([14,7,5],'f'))*old
  pale=rgb(175+10*l+8*small+9*grain)*np.array([1.14,.76,.39],'f')
  worn=sat(chip*.7+mark*.89+.14*sat(mid+.3)+.22*g(l-1.5,.37))
  coat(mask,blend(base,pale,worn),0.,sat(.42+.05*broad+.039*l+.024*grain-.0016*(q-60)+.12*worn))
  add(mask*(.008*pores+.001*(q-61)-.041*worn+.012*l))
  wear[:]*=1-.87*mask

 if key=='case':
  color+=rgb(g(d-11,17)*5.5+3*n(84,.18))
  # pressed top and the grooved release on the sloping back
  top=box(s-18,t,60,5.3,4.9)
  stamp(top,.62,1.5)
  seam(box(s+40,t,9.1,9,3.5),.49,.51)
  face=box(s+40,t,7.5,7.9,3.2)
  stamp(face,.54,.82);coat(sat(-face),rgb(37+5*err)*np.array([.96,1.,1.02],'f'),.84,.47)
  for x0 in [-45,-42.6,-40.2,-37.8,-35.4]:
   q=box(s-x0,t,.49,6.24,.48);stamp(q,.53,.32);rub(g(q,.34)*.58)
  for centre in (-15.5,47):
   b=abs(s-centre)
   seam(np.where(d<30.2,b-5.6,12.),.32,.13);rub(.67*g(b-3.2,.52)*sat(30-d))
   stain(g(b-6,1.9)*.14*sat(31-d))
  for a in [-53,82.15,158.4]:
   seam(s-a,.39,.28);rub(g(s-a+1.25,.53)*.61)
  stain(smooth((s-80)/5)*smooth((19-d)/7)*.46)
  # left charging way and separate right ejection port
  seam(d-31.8,.31);rub(g(d-30.1,.72)*.58)
  q=box(s-np.where(t<0,45,75),d-41.1,np.where(t<0,66,76),5.62,3.7)
  stamp(q,-.81,.8);seam(q,.36,.22)
  coat(smooth(-q),rgb(19+4*small+9*g(d-42,2)+2*n(52,.034))*np.array([.93,1,1.1],'f'),.56,.62)
  # oily streaks on the contact track
  rub(g(d-45.1,.23)*sat(-q)*.39);rub(g(d-37.45,.4)*sat(-q)*.33)
  seam(d-49.35,.34,.21);rub(g(d-48,.37)*.36)
  stamp(box(s-8,d-63.4,55,11.6,4.5),-.52,.79)
  for a in [22,34,46]:
   stamp(box(s-a+.15*(d-62),d-62,2.3,6.3,2.2),-.62,1.08)
  q=box(s-111,d-63,24.5,7.4,6.5)
  stamp(q,-1.13,1.34);stamp(q+3,-.34,.74)
  stamp(box(s-112,d-63,12.7,2.6,2.4),.45,.59)
  # contact arc of the selector and two tiny enamel witness dots
  arc=np.hypot(s+23,t+64)-17
  rub(g(arc,.75)*g(s+6,6)*sat(10-abs(d-63))*.57)
  for a,z,r,slot in [(-42,70,2.85,0),(-40,55,3.2,0),(-23,64,5.3,.59),(7.3,66,3.6,0),(67,61,3.9,.35),(78,71,2.9,0),(146,56,3.24,0),(146,71,3,0)]:
   screw(s-a,d-z,r,slot)
  for z,c in [(59,[198,66,32]),(68,[207,181,102])]:
   r=np.hypot(s+6,t+z)
   seam(r-1.94,.19,.15);coat(smooth((1.8-r)*3.5),c)
  # Burnish the non-moving side near the port. Broad service scars,
  # with short parallel trails starting at the same pressure point.
  for a,b,angle,length in [(-7,-18,.46,10),(-31,-24,-.75,7),(61,-8,.23,13),(101,55,.38,5),(126,-72,-.6,9)]:
   X=(s-a)*cos(angle)+(t-b)*sin(angle)
   Y=(t-b)*cos(angle)-(s-a)*sin(angle)
   for v,r,l in [(0,.24,1.),(-.73,.13,.76),(1.12,.17,.42)]:
    line=g(X,length*l)*g(Y-v-.14*small,r)*sat(.85+.49*err)
    rub(line*1.23);add(-.093*line)
  rub(g(d-77.4,.68)*.6);stain(.25*g(d-94,13))
  q=box(s-112,d-info['T'][-1],37.3,14.3,4)
  seam(q,.52,.46);stain(.9*sat(-q))
  # rubbed, oily finger pads on the nearest cover
  for a,b,rot in [(9,-12,.57),(26,-16,.32),(-24,14,-.9),(133,-71,-.5)]:
   X=s-a;Y=t-b
   r=np.hypot(X+.27*Y,.73*Y)
   fp=sat(1-r/12)*(.5+.5*sin(14*(r+.18*sin(.84*Y)+.22*mid+.3*cos(.72*X))))
   rough+=.18*fp;color-=rgb(11*fp)
 elif key=='stock':
  wood(smooth((s+281)*2),0,1)
  seam(s+281,.49,.5);seam(s+290,.39)
  rub(.68*g(s+284,.87));stain(.46*g(s+55,6));seam(s+57,.47)
  for a,b in [(-137,-34),(-111,22),(-184,10)]:
   q=g(s-a,28)*g(t-b,12);rough-=q*.078;color+=rgb(q*polished)*np.array([22,15,6],'f')
  for a,b,ang in [(-174,-53,-.71),(-141,24,.4),(-121,-12,-.34),(-190,66,.76)]:
   X=(s-a)*cos(ang)+(t-b)*sin(ang)
   Y=(t-b)*cos(ang)-(s-a)*sin(ang)
   line=g(X,11)*g(Y-.18*small,.42)*sat(1.+err*.55)
   add(-.2*line);rub(line*1.27)
  mask=smooth((s+252)*2)*smooth((-204-s)*2)
  A=pair('canvas',0,1,2);q=A.mean(-1)
  fold=sin(s*.62+1.8*sin(.058*t)+.45*mid)+.4*sin(s*1.74+.7*sin(.115*t))
  coat(mask,A*rgb(.86+.08*fold+.037*small)*np.array([1,.96,.96],'f'),0.,.87+.037*grain)
  wear*=1-mask
  add(mask*(.0026*(q-120)+.084*fold+.021*grain))
  for a in (-252,-235,-222,-204):
   v=s-a+sin(t*.062+a)*.78+.2*small
   seam(v,.55,.57);stain(.36*g(v,2))
   color+=rgb(g(v-1.29,.52)*mask*polished)*np.array([40,31,15],'f')
  for a in (-249,-237,-219,-206):
   q=g(s-a+.52*sin(.17*t),.22)*(.55+.45*cos(t*4))
   color+=rgb(q)*np.array([69,53,32],'f');add(q*.13)
 elif key=='wood':
  wood(smooth(s-171)*smooth(315-s),1,0)
  for a in [164,171.35,314.6,328]:seam(s-a,.48,.42);rub(.74*g(s-a-.9,.48))
  for a in [167.6,321.6]:screw(s-a,d-57,3.2,.81)
  midvent=info['T'][len(info['T'])//2+10]
  seam(d-midvent-4.22,.42,.45);stain(g(d-midvent-2,3.25)*.42)
  for a in (198,231,264,297):
   q=box(s-a,d-midvent,11.07,4.25,2.5)
   seam(q,.52,.67);stain(g(q,2.4)*.42);rub(g(q-1.03,.52)*.62)
  q=box(s-245,d-56,54,5.74,5.5);stamp(q,-.63,1.64)
  stain(g(s-174,5)*.3+g(s-313,6)*.36);rough-=.07*g(s-245,56)*g(d-62,27)
 elif key=='grip':
  wood(smooth(s-6.4),0,2)
  seam(s-6,.5);seam(s-104,.37)
  q=box(s-61,d-37.94,37.4,18,10)
  seam(q,.43,.36);stamp(q+1,-.53,.8)
  studs=np.minimum(abs(sin(1.54*(s+t))),abs(sin(1.54*(s-t))))
  l=sat(-q-1.6);add(l*(studs-.38)*.61);stain(l*(.68-.52*studs))
  screw(s-63,d-37.94,3.55,.48)
 elif key=='mag':
  color*=.89;rough-=.043
  for a in (8,14,190,198):
   seam(s-a,.45,.3);rub(.71*g(s-a-1.15,.61))
  stain(g(s,14)*.46+g(s-190,2.45)*.23)
  for a in (16,84):rub(.46*g(d-a,.85))
  T=info['T'][len(info['T'])//2:]
  for a in range(6,46,8):
   c=(T[a]+T[a+7])/2;w0=.385*(T[a+7]-T[a])
   q=box(s-102,d-c,83.8,w0,4)
   stain(sat(.75-q)*.34);rub(.48*g(q-1,.51));add(-.14*smooth(-q))
  for a in [43,80,117,154]:
   q=np.hypot(s-a,d-T[25])-1.37;stamp(q,-.63,.34);stain(sat(.6-q)*.93)
  stamp(box(s-103,t,82,3,2.9),.54,.88)
  rub(g(s-132+d*.81,8)*sat(1.1-abs(d-49)/44)*.26)
 elif key=='barrel':
  for a in [339,375,397,426,456,466,470,494]:
   seam(s-a,.43,.38);rub(.6*g(s-a+1.21,.54))
  for a in [475,482,489]:
   seam(box(s-a,d-7.8,2,2.17,.39),.31)
  for a in [386,442]:screw(s-a,d-18,2.81,0)
  rub(.84*g(s-498,1.67));stain(.88*sat((s-502)/4)+.46*g(s-332,6))
 elif key=='gas':
  for a in [8.9,34,44]:seam(s-a)
  for a in [16,22,28]:
   q=np.hypot(s-a,d-11)-1.6;stamp(q,-.47,.3);stain(sat(.62-q)*.86)
 elif key=='leaf':
  for a in [99,105.5,109,136.8,141,149]:seam(s-a,.29,.24)
  seam(d-10.4,.4);screw(s-144,d-18,3.4,.44)
  stamp(box(s-122,t,12.6,7.8,1.7),-.51,.53)
  for a in range(113,135,4):
   q=box(s-a,d-5,.32,2.54 if a%8==1 else 1.3,.19)
   coat(smooth(.54-q*5),[196,181,133]);add(-.16*g(q,.32))
  stain(.41*g(s-91,5))
 elif key in ('block','block2'):
  X=(U-.5)*np.float32(info['dims'][0])
  q=box(X,t-4.3,13,3.53,2.2)
  stamp(q,-.49,.47);rub(g(q-.52,.34)*.43)
  for side in [-1,1]:
   screw(X-side*10.3,t-4.36,2.02,side*.84)
   q=np.hypot(X-side*7.66,t-11.48) if key=='block' else np.hypot(X+30,t-11.48)
   seam(q-1.87,.24);coat(smooth((1.49-q)*4),[252,203,106],.18,.42)
   add(.15*g(q,1.14))
  rub(g(abs(X)-3.9,.38)*sat(t-8)*.91);rub(g(t-13.99,.48)*.88)
 elif key=='heel':
  X=s-16;Y=t-53;stamp(box(X,Y,13,50,12),.51,1.02)
  add(.14*sin(3.5*Y));stain(.28*sat(1.-cos(3.5*Y)))
  for a in (14,92):screw(X,t-a,4.22,.72)
 elif key=='grain':
  X=s-12
  q=box(X,t-34,5.66,30,5);stamp(q,1.37,1.57)
  coat(sat(-q),rgb(.93+.14*err)*np.array([204,149,66],'f'),.79,.32)
  coat(sat(-q)*sat(23-t),[173,91,52],.85,.4)
  for a in (23,57,61):seam(t-a,.42)
  seam(abs(X)-7.2);stain(.42*g(abs(X)-6.7,1.4))
 elif key=='breech':
  X=s-20;seam(np.hypot(X,t-29)-13);screw(X,t-11,3.98,.66)
 elif key=='tower':screw(s-114,d-14,3.1,.78)
 elif key in ('blade','blade1'):coat(1. if key=='blade1' else smooth(s-132),[232,163,66],.03,.5)
 elif key=='shoe':
  r=np.hypot(s-7,t-5);seam(r-3.73,.25);rub(g(r-4.52,.32)*.72);add(.043*sin(r*9))
 elif key=='knob':
  for a in [21,37,39,41,43]:seam(s-a,.26,.17)
 elif key=='ridge':
  color+=rgb(22+8*sin(t*3.28)+4*n(58,.05));rough-=.11
  for a in range(6,28,4):seam(s-a,.25,.13)
 elif key=='catch':screw(s-7,d-9.84,2.81)
 elif key=='pad':
  seam(box(s-13,t-25,10,21,6),.42);screw(s-13,t-25,3.5,0)
 elif key=='ring' or 'vent' in key:
  stain(.86 if key=='ring' else .46+.36*sat(sin(pi*U)))
 if key in ['notch','earL','earR','guard','hook','tower','blade','leaf','knob']:
  rub(.53*(g(s-info['S'][0],.7)+g(s-info['S'][-1],.71)))
 # geometry-frequency chips, abrasion grooves and tiny dents
 height-=.044*mark+.071*chip
 return [np.asarray(v,'f') for v in (height,color,rough,metal,wear,dirt,err)]
def layers(charts):
 init()
 for name,c in charts.items():
  print('relief',name,flush=True)
  values=sculpt(name,c)
  np.savez('tmp/'+name+'.npz',*[a.astype(np.float16) for a in values])
  del values

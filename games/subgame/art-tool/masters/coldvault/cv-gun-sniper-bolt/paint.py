"""4K native surface painter. Input is a UV-space normal, curvature and occlusion bake
and two sets of material studies. Relief channels use millimetres, with +Y tangents.
"""
import numpy as np,pickle,time
from PIL import Image
from math import pi
from pathlib import Path
def sat(a):return np.clip(a,0,1)
def soft(x,r):return np.exp(-(x/r)**2)
def band(x,w=.24):return sat(.5+(w-abs(x))*D)
def inside(x):return sat(.5-x*D)
def repeat(x,d):return abs((x+d/2)%d-d/2)
def rect(x,y,w,h,r):
 a=abs(x)-w+r;b=abs(y)-h+r
 return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(0,np.maximum(a,b))-r
def field(x,y,seed):
 def h(a,b):
  q=a*234559+b*849671+seed*93647
  q=(q^(q>>13))*15731
  return ((q*q*789221+q*1376312589)&0xffffff).astype('f')/8388608-1
 i=np.floor(x).astype('i');j=np.floor(y).astype('i')
 a=x-i.astype('f');b=y-j.astype('f')
 a*=a*(3-2*a);b*=b*(3-2*b)
 return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
def noise(a,b=None,t=0,seed=7):
 return field(X/a+salt,(Y+t*X)/(b or a)-salt,seed)
def load_paint():
 swatches=[]
 for nm in ['mat1.png','mat2.png']:
  samples=[]
  im=np.array(Image.open(nm).convert('RGB'),'f')
  k=im.shape[0]//2
  for j,i in [(0,0),(0,1),(1,0),(1,1)]:
   a=im[j*k+10:(j+1)*k-10,i*k+10:(i+1)*k-10].copy()
   a-=a.mean(axis=(0,1),dtype='d')
   samples.append(a)
  swatches.append(samples)
 return swatches
def swatch(j,mat):
 a=studies[j][mat];h,w=a.shape[:2]
 # Each patch of sampled paint stays at its original resolution. Alternate the
 # direction of the joins and use second independent scans for the broken grain.
 x=I+salt*13;y=J+salt*29
 if j:x,y=y+231,x+137
 return a[abs((y+h-1)%(2*h-2)-h+1),abs((x+w-1)%(2*w-2)-w+1)]
def layer(c,a,r=None,m=None):
 a=sat(a)
 for k in range(3):C[:,:,k]+=(c[k]-C[:,:,k])*a
 if r is not None:R[:]+=(r-R)*a
 if m is not None:M[:]+=(m-M)*a
def add(f,color=(1,1,1)):
 for k in range(3):C[:,:,k]+=f*color[k]
def shade(f):C[:]*=(1-sat(f))[...,None]
def cut(x,amt=1,w=.23,deep=.28):
 a=band(x,w)*amt
 H[:]-=a*deep;A[:]*=1-a*.27
 shade((.52*a+.22*soft(x,w*3)*amt))
 add((16+27*chips)*band(abs(x)-w-.2,.12)*amt)
def stamp(q,mul=1,w=.26):
 cut(q,mul,w,.25);shade(soft(q,1.5)*.26*mul)
 add(band(q+.8,.2)*mul*(12+21*chips))
def paint(c,a,r=.51,m=.08):
 mask=a*sat(1.38-grain*.9-smudge*.34)
 layer(c,mask,r,m);H[:]+=.054*mask
gold=(203,143,62);ivory=(214,205,176)
def socket(x,y,r,phase=0,brass=False):
 d=np.hypot(x,y);a=np.arctan2(y,x)+phase
 inner=d*np.cos((a+pi/6)%(pi/3)-pi/6)
 b=inside(d-r)
 shade(soft(d-r,r*.45)*.37)
 layer((19,20,21),b,.61,.6)
 layer((146,101,55) if brass else (91,94,95),band(d-r*.82,.085*r),.39,.83)
 layer((56,59,61),inside(d-r*.65),.35,.73)
 layer((10,12,14),inside(inner-r*.31),.69,.3)
 add((25+36*chips)*band(inner-r*.345,.135))
 add((24+41*chips)*band(d-r-.31,.14))
 H[:]+=b*(-.42)+.32*band(d-r*.82,.075*r)+.59*inside(d-r*.63)-.78*inside(inner-r*.32)
 A[:]*=1-.48*inside(inner-r*.32)-.32*band(d-.72*r,.045*r)
def crosshatch(u,v,m,size=2):
 f=repeat(u+v,size);g=repeat(u-v,size)
 a=np.minimum(f,g)*2/size
 H[:]+=(a-.33)*.33*m
 add((36*a-9)*m);shade(band(a-.05,.1)*m*.28)
def stock():
 y,z=X,Y
 if kind=='chassis':
  if wall:
   # Strike of the ochre band across the fore end and dark bedding strip at the tang.
   yp=np.interp(X,info['a'],info['yz'][:,0]).astype('f')
   zp=np.interp(X,info['a'],info['yz'][:,1]).astype('f')
   paint(gold,band(yp-369.5,3.7))
   if key.startswith('chassis.return0'):
    mask=rect(yp+40,Y,35,6.3,5)
    stamp(mask);layer((47,53,55),inside(mask),.48,.68)
    socket(yp+64,Y,4.5,1)
    shade(soft(Y,4)*soft(yp-98,115)*.32)
    cut(Y,.32,.18,.11)
   return
  add(3*np.cos(.093*z+.4)+4*soft(z-61,16))
  a=rect(y-278,z-55.3-.024*(y-278),86,5.35,4)
  b=rect(y+15.8-.236*(z+16),z+16,10.6,29,8)
  q=np.minimum(a,b)
  stamp(q);cut(q-1.2,.5,.14)
  m=inside(q+.97)
  layer((42,46,39),m,.73,.015);crosshatch(y,z,m*inside(q+2.65),2.6)
  add(m*band(q+1.86,.23)*25)
  for i in range(6):
   u=y-199-i*30.5
   q=rect(u,z-67.75,11.3,3.7,3)
   stamp(q,.8);layer((18,21,20),inside(q+1.1),.62,.2)
   H[:]-=.32*inside(q+1)
  a=rect(y-110,z-39,41,4.5,2)
  stamp(a);layer((41,45,43),inside(a+.6),.5,.55)
  for j in [82,138]:socket(y-j,z-40.5,2.5)
  q=rect(y-44,z-60,21.5,7.7,7)
  stamp(q);layer((40,44,41),inside(q+.42),.43,.58)
  a=rect(y-39,z-60,11.6,5,4.8)
  stamp(a,.7);layer((74,74,67),inside(a+.7),.4,.57)
  socket(y-33,z-60,4.35,.28)
  paint((207,76,40),inside(np.hypot(y-56,z-60)-2.14))
  paint(ivory,band(y-45,.44)*band(z-60,2.5))
  q=rect(y+265,z+25,10.2,3.8,3.5);stamp(q);layer((14,16,16),inside(q+.48),.7,.09)
  for h in range(4):
   q=rect(y+254+6.2*h+.32*z,z-6,1.6,12.6,1.5);stamp(q,.64);H[:]-=.35*inside(q)
  for i,(f,g,r) in enumerate([(381,63,6),(168,59,7),(12,64,7),(-253,50,6),(-218,-16,7),(-120,58,5),(81,62,4),(135,62,4)]):
   socket(y-f,z-g,r,i*.57+.67*info['side'],i in [1,2,4])
  paint(gold,band(y-369.5,3.7))
  shade(.3*soft(z-77,7)*soft(y-64,131)+.22*soft(z-78,7)*soft(y+213,67))
  cut(y+288,.48,.3)
  return
 if kind=='saddle':
  if not wall:
   q=z-81+.037*(y+110)
   cut(q,.89,.39)
   stitches=band(q-2+.18*np.sin(y*1.6),.42)*band(repeat(y,4.4),1.41)
   layer((193,149,93),stitches,.67,.02);H[:]+=stitches*.52
   for i in [-258,-174]:socket(y-i,z-91,4.7,.6)
   add(13*soft(z-99,4),(1,.68,.45))
  else:
   add(14*soft(Y,13),(1,.71,.51))
   cut(abs(Y)-14,.68)
   stitches=band(abs(Y)-12.5,.43)*band(repeat(X,4.4),1.5)
   layer((187,136,79),stitches);H[:]+=.52*stitches
  return
 if kind=='butt':
  d=repeat(y if wall else z,5.4)
  f=1 if wall else sat((-y-301)*2)
  cut(d,f*.75,.69,.49);add(11*band(d-1,.29)*f)
  if not wall:
   cut(y+301);cut(y+298,.69);layer((25,27,26),band(y+296,2))
   for zz in [-32,59]:socket(y+310,z-zz,3.2)
  else:crosshatch(y,z,.3,2.5)
def lathe():
 pro=np.array(info['pro']);r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pro,axis=0),axis=1))]
 y=np.interp(X,r,pro[:,0]).astype('f')
 t=Y/info['w']
 for i in range(1,len(r)-1):
  a,b=pro[i]-pro[i-1];c,d=pro[i+1]-pro[i]
  turn=(a*d-b*c)/np.hypot(a,b)/np.hypot(c,d)
  if turn<-.15:add((12+29*chips)*soft(X-r[i],.53))
  if turn>.18:shade(.39*soft(X-r[i],.8))
 if kind in ('ocular','bell'):
  if kind=='ocular':
   # Black elastomer rim, satin aluminium, separate finely milled focus sleeve
   layer((35,35,36),inside(X-18.3),.7,.07)
   shade(.58*inside(X-4.7))
   for j in [6.5,8.3,16.3,20.3]:cut(X-j,.72,.18)
   for b,c,count in [(-92.5,12.1,70),(-56.4,8.1,112)]:
    m=inside(abs(y-b)-c);f=repeat(Y,158/count)
    cut(f,m*.79,158/count*.195,.29)
    add(m*band(f-158/count*.36,.13)*(13+27*chips))
    cut(abs(y-b)-c-.12,.86)
    layer((30,33,35),.26*m,.59,.12)
   for q in [-73.8,-40.8,-34,-20,-9,-2.5]:cut(y-q,.7,.175)
   paint(gold,band(y+111,1.16))
   for step,h,w in [(80,1.6,.146),(16,2.5,.24)]:
    f=band(repeat(t,1/step)*158,w)*band(y+71.5,h)
    paint(ivory,f);H[:]-=f*.14
   for e in [.345,.655,.5]:
    u=abs(t-e)*158;f=inside(u+(y+44)*.54-3.1)*band(y+41.25,2.8)
    paint(gold,f)
    paint(ivory,band(t*158-e*158,.25)*band(y+65.8,1.82))
   pos=17.5
  else:
   for q in [169,179,237,244,247,250,253,269,279,285,297]:
    cut(y-q,.51 if 243<q<254 else .85,.22)
   paint(gold,band(y-274.5,1.65))
   shade(sat((X-r[-3])*.59)*.7)
   for e in [.25,.75]:
    h=np.sin((t-e)*pi*2)
    socket(y-87,np.sign(h)*20*abs(h)**.74,10,.55,True)
   pos=150.5
  for e in [.25,.75]:
   z=(t-e)*129
   q=rect(y-pos,z,10,5.7,2.4)
   stamp(q,.83);layer((57,61,67),inside(q+.37),.44,.69)
   cut(z,inside(q),.29)
   for u in [-5.1,5.1]:socket(y-pos+u,z,3.68,e*6+u)
  for f in [pos-11.75,pos+11.75]:cut(y-f,.66,.2)
  for j in [-1,1]:
   socket(y-pos+j*5.12,(t-.5)*123,3.13,.25)
 elif kind in ['windage','elevation']:
  mask=band(y-35.35,5.17)
  cut(repeat(Y,103/60),mask*.91,.33,.3)
  cut(repeat(Y,103/20),mask*.91,.69,.34)
  for b in [23,24.5,27.5,29.7,40.1,44]:cut(y-b,.82,.15)
  for step,h,w in [(60,1.07,.145),(12,1.84,.26)]:
   paint(ivory,band(repeat(t,1/step)*103,w)*band(y-26,h))
  for step,h,w in [(40,.68,.12),(10,1,.17)]:
   paint(ivory,band(repeat(t,1/step)*103,w)*band(X-r[-2]+1.35,h))
  paint(gold,band(repeat(t,.5)*103,.44)*band(y-22,1))
 elif kind=='bolt':
  mask=inside(y+4)
  layer((112,119,124),.81*(1-mask),.378,.83)
  layer((74,82,91),.25*mask,.38,.78)
  for j in [-46,-42,-31,-28,-9]:
   add((22+chips*19)*band(y-j,.27))
  add(10*noise(.44,8,.016)*mask)
  # Circular burnishing marks on the bright steel.
  a=repeat(y-1,8.7)
  b=repeat(Y-3,10.875)
  add(soft(np.hypot(a,b)-3.8,.32)*9*(1-mask))
  add((noise(16,.28,.016)*12+9*soft(y-45,18))*(1-mask))
  for c in [-45,-39,-36,-33,-28,-25,-9,13,42,85,96,106,113]:
   cut(y-c,.51 if c>0 else .91,.22)
  cut(repeat(Y,87/24),band(y+39,2.37)*.82,.64)
  paint((185,60,33),band(y+46,.72)*band(repeat(t,.5)*87,2.3))
 elif kind=='barrel':
  for j in [211,217,421,425,431,438,443,782,788,794,799,803,810]:
   cut(y-j,.73,.33)
  q=rect(y-612,repeat(Y-5.5,11),161,2.84,2.47)
  stamp(q,.72);shade(.29*inside(q));add((12+chips*19)*band(q-.64,.26))
  add(noise(17,.66,.003)*3)
 elif kind=='case':
  layer((183,126,57),1,.33,.86);cut(y-123);cut(y-163,.51)
  shade(.66*inside(r[-2]+.4-X))
def fittings():
 x,y=X,Y
 if kind=='action':
  t=Y/117
  for f in [1,5,9,28,32,126,135,168,178,183,189,197,201]:cut(x-f,.84,.23)
  for e in [.25,.75]:
   z=(t-e)*117
   for i in [17.5,150.5]:socket(x-i,z,6.25,i*.28)
   if e==.75:
    for i in [-7,0,7]:
     q=rect(x-79,z-i,37,2.18,2)
     stamp(q,.76);shade(inside(q)*.53);H[:]-=inside(q)*.38
    for i in [41,116]:socket(x-i,z-13,2.95,.31)
  for f in [0,.5,1]:cut((t-f)*117,.53,.3)
 if kind=='foot':
  for z in [110,119.4,123,125]:cut(y-z,.78)
  for u in [48.2,108.2]:socket(x-u,y-114.5,4.26,.82,True)
 if kind=='crank':
  a=info['arc'];mask=inside(x-a[12])
  layer((97,102,105),mask*.69,.36,.82)
  add(noise(17,.29,.008)*11*mask)
  for i in [2,6,8,10,12,13,17,18]:cut(x-a[i],.8,.25)
  m=inside(a[13]-x)*inside(x-a[17])
  layer((37,38,39),m,.52,.38)
  crosshatch(x*1.17,y,m,94/33)
  for i in [13,17]:add(22*band(x-a[i]-.55,.18))
 if kind=='magazine':
  a=info['pts'];a=np.vstack((a,a[0]));d=info['dist']
  v=np.interp(x,d,a[:,1]).astype('f')
  u=np.interp(x,d,a[:,0]).astype('f')
  for b in [-53,-50,-48,-46,17,20,24,31]:cut(y-b,.86,.31)
  paint(gold,band(y+41,1.48))
  shade(.46*sat((y-14)*.053))
  for i in range(-26,29,9):
   q=rect(v-i,y+10.5,3.39,25,3.35)
   stamp(q,.88,.29);shade(inside(q)*.28)
   add((12+14*chips)*band(q-.76,.32))
  for i in [-33.8,34.25]:
   cut(v-i,.51)
   for z in [-24,-10,4]:socket(v-i,y-z,1.94,.61)
  cut(abs(u)-12,inside(10-abs(u))*.75)
  add(noise(.32,19,.48)*7)
 if kind=='floor':
  stamp(rect(x,y,10,34,6));q=rect(x,y,4,14,3)
  stamp(q);shade(inside(q)*.65);socket(x,y+26,3.8)
 if kind=='feed':
  layer((21,22,22),1,.52,.27)
  mask=rect(x,y,5.6,31,5)
  stamp(mask);layer((155,106,50),inside(mask+.5),.36,.85)
  shade(.38*band(y-11,1.6))
 if kind=='brake':
  for j in [817,821,825,901,905]:cut(x-j,.8,.33)
  shade(.4*soft(x-898,13))
  for j in [840.5,864.5,888.5]:
   q=rect(x-j,repeat(y-32.25,64.5),8.5,16.125,1.4)
   stamp(q,.93);add(band(q-1,.32)*(11+44*chips))
 if kind=='inside':shade(.58)
 if kind in ['striker','tip','primer','cap','crown','elevation-top','windage-top']:
  d=np.hypot(x,y);t=np.arctan2(x,y)
  if kind=='crown':
   cut(d-13.5);cut(d-9)
   layer((9,11,13),inside(d-7.5));shade(.44*soft(d-8,2))
  if kind=='cap':cut(d-15.8,.71)
  if kind=='striker':
   socket(x,y,4.55,.3,True);paint((201,65,39),inside(d-1.14))
  if kind=='primer':layer((149,105,58),1,.36,.85);cut(d-3);shade(inside(d-1)*.61)
  if kind=='tip':socket(x,y,4.48)
  if 'top' in kind:
   cut(d-8,.91);cut(d-6.6,.52)
   paint(ivory,band(repeat(t,pi/12)*d,.145)*band(d-7.26,.46))
   paint(gold,inside(abs(x)+abs(y-5.1)*.77-1.3))
   socket(x,y,3.41,.32,True)
   for i in [-5.3,5.3]:socket(x-i,y,1.32)
def glass():
 # Reflection in anti-reflective coating and fine floating stadia.
 r=19 if kind=='lens' else 26.5
 x=X/r;y=Y/r;d=np.hypot(x,y)
 layer((17,27,38),1,.16,.18);H[:]=0;A[:]=1
 add(30*soft(d-.61,.46),(.35,.65,1))
 add(64*soft(y+.42+.3*x,.41),(.25,.81,.7))
 add(24*soft(d-.79,.13),(1,.55,.42))
 layer((7,10,14),sat((d-.81)*12))
 add(69*soft(d-.948,.008)*sat(.27-y));add(109*soft(d-.989,.01)*sat(y))
 mask=sat((.89-d)*54)*sat((x+.9)*1.75)
 q=y-.37*x-.74+.35*d*d
 add(mask*(soft(q,.26)*62+soft(q,.017)*79),(1,.85,.62))
 add(mask*sat((.058-abs(q))*98)*sat((.26-abs(x+.36))*87)*138,(1,.92,.74))
 add(soft(np.hypot(x+.31,y-.51),.044)*94)
 add(mask*soft(y+.58-.18*x,.025)*28,(.27,.66,1))
 if kind=='lens':
  u=X;v=Y
  post=band(u,.21)*inside(v+8)+band(v,.21)*inside(9-abs(u))
  thin=(band(u,.087)+band(v,.087))*sat((d-.032)*98)
  layer((6,10,13),sat(post+thin))
  for i in range(1,6):
   layer((9,13,17),band(abs(u)-1.58*i,.094)*band(v,.47 if i%2 else .29))
   layer((9,13,17),band(v+1.58*i,.095)*band(u,.97 if i%2 else .51))
  layer((238,148,66),inside(np.hypot(u,v)-.171))
def area(c,k,x0,x1,sub):
 global info,key,kind,wall,salt,X,Y,I,J,D,C,H,A,R,M,grain,smudge,chips
 info=c;key=k;kind=c['kind'];wall=c.get('wall',False);salt=13+list(charts).index(k)*3;D=float(c['scale'])
 J,I=np.mgrid[0:c['size'][1],x0:x1].astype('i')
 X=((I.astype('f')-9.5)/D+float(c['lo'][0]))
 Y=((J.astype('f')-9.5)/D+float(c['lo'][1]))
 if 'flip' in c:X[:]=np.where(X<-293+.7*188,(X+293)/.7-293,X+.3*188)
 B=sub.copy()
 # Carry the high mesh values outside UV coverage. Relief and paint also extend into gutters.
 valid=B[:,:,2]>0
 for dx,dy in [(0,1),(1,1),(1,0),(1,-1)]:
  for step in [1,-1]:
   mask=(~valid)&np.roll(valid,(dy*step,dx*step),(0,1))
   B[mask]=np.roll(B,(dy*step,dx*step),(0,1))[mask]
 B[B[:,:,2]==0,2]=1
 if kind in ('bolt','case','magazine','crank','trigger','feed'):B[:,:,2]=.48+.52*B[:,:,2]
 mat={'chassis':1,'saddle':2,'butt':3}.get(kind,0)
 rgb,rough,metal=[((55,62,70),.445,.69),((99,105,68),.618,.023),((111,64,40),.57,.012),((39,39,36),.76,.006)][mat]
 a=swatch(0,mat);b=swatch(1,mat)
 smudge=noise(14,seed=14)*.67+noise(4,seed=5)*.43+noise(32,seed=2)*.47
 grain=noise(.28,seed=3)*.68+noise(.56,seed=107)*.53
 grit=sat((.34+grain*.68+smudge*.5))
 C=a*[.61,.44,.57,.37][mat]+b*([.16,.23,.43,.36][mat]+grit[:,:,None]*.29)+np.array(rgb,'f')
 chips=sat((smudge*.46+grain*.72+noise(1.45,seed=6)*.5-.28)*3)
 A=B[:,:,2].copy()
 R=np.full_like(X,rough);M=np.full_like(X,metal)
 H=(a[:,:,1]*.45+b[:,:,1]*.21)*[.001,.0024,.0021,.0025][mat]+grain*[.007,.023,.016,.018][mat]
 R+=.057*grain+.096*smudge+sat(b[:,:,0]*.008)*.082
 add(smudge*7+grain*6)
 if mat:stock()
 elif 'pro' in c:lathe()
 else:fittings()
 if kind not in ('lens','objective'):
  # Broken polishing along each convex edge and contact dust in the recesses.
  cv=B[:,:,3];ridge=sat(cv*2.6);dent=sat(-cv*1.7)
  add(ridge*(12+19*chips))
  shade(dent*.27)
  wear=sat((.62*chips+ridge*.79+smudge*.27-.71)*3.8)
  layer([(157,158,152),(173,154,104),(165,111,71),(86,79,65)][mat],wear*[.55,.44,.53,.43][mat]*(1-.81*inside(X-20) if kind=='ocular' else 1),.38,.82 if not mat else .02)
  for i,slope in enumerate([.27,-.16,1.37,-.72]):
   sliver=sat((noise(13,.177,slope,32+i)-.67)*6)*sat((noise(11,4,slope,95+i)-.53)*3)
   H[:]-=sliver*.049;add(sliver*(36 if i%2 else -23))
  sand=sat((noise(.25,seed=101)+grain*.72+smudge*.47-1.12+dent*.18)*3.7)
  layer((204,173,123),sand*.43,.74,.08)
  layer((146,107,72),sat((1-A)*.5+dent*.34+grain*.63+smudge*.32-.52)*.56,.69,.11)
  shade(.71*(1-A))
  # Fine milling and stamping incorporated in the same tangent frame as the bake.
  gy,gx=np.gradient(H.astype('f'))
  if c.get('flip'):gy=-gy
  if c['rot']:gx,gy=gy,gx
  nx=B[:,:,0]-gx*D*.69;ny=B[:,:,1]+gy*D*.69
 else:
  glass();nx=grain*.0018;ny=nx
 length=np.sqrt(nx*nx+ny*ny+1)
 N=np.stack((nx/length,ny/length,1/length),2)*127.5+127.5
 orm=np.stack([sat(A),np.clip(R,.11,.93),sat(M)],axis=2)*255
 return np.clip(np.concatenate([C,N,orm],2)+.5,0,255).astype('B')
def atlas():
 global studies,charts
 charts=pickle.load(open('tmp/atlas.pkl','rb'))
 studies=load_paint()
 cv=np.empty((4096,4096,9),dtype='B');cv[:]=[44,48,51,128,128,255,255,145,40]
 src=np.memmap('tmp/bake.dat',mode='r',shape=(4096,4096,4),dtype='f')
 for k,c in sorted(charts.items(),key=lambda item:0 if 'flip' in item[1] else 1):
  x,y,rot=c['x'],c['y'],c['rot'];w,h=c['size']
  if rot:v=cv[y:y+w,x:x+h].transpose(1,0,2);b=src[y:y+w,x:x+h].transpose(1,0,2)
  else:v=cv[y:y+h,x:x+w];b=src[y:y+h,x:x+w]
  if c.get("flip"):v=v[::-1];b=b[::-1]
  for t in range(0,w,480):
   x0=max(0,t-3);x1=min(w,t+483)
   values=area(c,k,x0,x1,b[:,x0:x1])
   v[:,t:t+480]=values[:,t-x0:t-x0+min(w-t,480)]
 for i,n in enumerate(['oxide','normal','orm']):
  Image.fromarray(cv[:,:,i*3:i*3+3]).save('tmp/'+n+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':atlas()

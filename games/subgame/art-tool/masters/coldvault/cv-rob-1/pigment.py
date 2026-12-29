"""Evaluate the material layers and relief over every texel of each UV panel."""
import numpy as np, pickle, os, time
from PIL import Image
from math import pi,tau
rng=np.random.default_rng(676)
charts=pickle.load(open('tmp/plates.p','rb'))
def load(name):
 return np.asarray(Image.open('paint/'+name+'.png').convert('RGB'),dtype=np.float32)
swatches={n:load(n) for n in ['suiting','scarf','portrait','hide']}
for n,(x,y) in zip(('web','hide','skin','hair'),((0,0),(1,0),(0,1),(1,1))):
 im=swatches['hide'] if n=='web' else original
 if n=='web':original=im
 h=im.shape[0]//2
 swatches[n]=im[y*h+12:(y+1)*h-12,x*h+12:(x+1)*h-12]
def sat(x):return np.clip(x,0,1)
def gauss(x,w):return np.exp(-(x/w)**2)
def sm(a,b,t):
 q=sat((t-a)/(b-a));return q*q*(3-2*q)
def sample(arr,x,y):
 h,w=arr.shape[:2]
 x=np.clip(x,0,w-1.001);y=np.clip(y,0,h-1.001)
 i=x.astype(np.int32);j=y.astype(np.int32)
 u=(x-i).astype('f')[...,None];v=(y-j).astype('f')[...,None]
 return (arr[j,i]*(1-u)+arr[j,i+1]*u)*(1-v)+(arr[j+1,i]*(1-u)+arr[j+1,i+1]*u)*v
def mirror(a):return 1-abs(a%2-1)
def sw(tag,x,y):
 im=swatches[tag]
 return im[(mirror(y)*(im.shape[0]-1)).astype('i'),(mirror(x)*(im.shape[1]-1)).astype('i')]
def mix(a,b,t):return a+(b-a)*t
def shade(c,i):
 k=c['name'];x,y,w,h=c['xywh'];size=c['size'];meta=c['meta'];d=c['data']
 u,v=np.meshgrid((np.arange(w,dtype='f')+.5)/w,(np.arange(h,dtype='f')+.5)/h)
 X,Y,Z,nx,ny,C,A=sample(d,u*(d.shape[1]-1),v*(d.shape[0]-1)).transpose(2,0,1)
 M=np.zeros_like(u);R=np.full_like(u,184)
 rnd=rng.standard_normal(u.shape,dtype='f')
 dx,dy=size[0]/w,size[1]/h
 a=u*size[0];b=v*size[1]
 grunge=sw('web',a/191+.17*i,b/190+.71*i).mean(2)
 dust=sat((grunge-90)/73)
 height=np.zeros_like(u)
 gain=1+sat(C-.14)*.19-.21*sat(-C)*1.65
 gain*=.30+.7*A**1.6
 gain*=1+rnd*.026
 def seam(dist,along,q=1,stitch=1):
  nonlocal gain,height
  t=dist/q
  lip=gauss(abs(t)-1.9,1.14)
  stitch_line=gauss(t-2,.48)*sm(-.5,.33,np.sin(along*1.7/q))*stitch
  gain*=1-.43*gauss(t,1.05)-.13*gauss(t,3.5)+.25*lip+.54*stitch_line
  height+=q*(-.40*gauss(t,1.23)+lip*.18+.21*stitch_line)
 def piping(q=.82):
  seam(np.minimum(a,size[0]-a)-2.5,b,q)
  seam(np.minimum(b,size[1]-b)-2.5,a,q)
 if k in ('face','ear','skin','digit','thumb'):
  if k=='face':
   col=sample(swatches['portrait'],643+5.81*X,719-(Z-1650)*5.9-sm(1643,1605,Z)*(90-.53*abs(X)))
   # high frequency pore breakup, cheek sunspots
   eye=gauss(abs(X)-33,14)*gauss(Z-1650,5)
   gain=(.71+.29*A)*(.977+rnd*.024)*(1-.18*sm(68,76,abs(X)))
   gain*=1-.26*sm(1638-abs(X)*.33,1624-abs(X)*.33,Z)
   R=142+15*rnd-66*eye
   height+=.022*rnd*(1-eye)+.00046*(col.mean(2)-130)
   col*=np.array([.95,.99,1.03],dtype='f')
  else:
   col=sw('skin',a/139+i*.31,1-b/149+i*.6)*.955
   col*=np.array([1,.95,.92],dtype='f')
   gain=(.46+.54*A)*(1+rnd*.028-.2*sat(-C))
   R=153+12*rnd
   height+=.025*rnd+.001*(col.mean(2)-146)
   if k in ('digit','thumb'):
    nail=(((u-(.125 if k=='digit' else .57))/.099)**4+((v-.812)/.094)**4)
    col=mix(col,np.array([212,161,137],dtype='f'),sm(1.35,.8,nail)[...,None]*.81)
    gain*=1-.28*gauss(nail-1,.5)
    for v0 in [.22,.461,.68]:
     gain*=1-.14*gauss(v-v0-.009*np.sin(u*18),.013)
   if k=='ear':gain*=.92
 elif k in ('hair','lock'):
  phase=i*.713
  su=mirror(a/92+.021*np.sin(b*.052+phase)+phase)
  col=sw('hair',su,mirror(b/200+phase))
  variation=.94+.25*meta if k=='lock' else .82
  strand=np.sin(358*su+phase+np.sin(su*136))*.08+np.cos(780*su)*.08
  gain=variation*(.48+.52*A)*(1+strand+rnd*.032-.17*gauss(v,.16)+.08*sm(.3,.8,v))
  col=(col+10)*np.array([1,1.01,1.05],dtype='f')
  height+=.00051*(col.mean(2)-115)+strand*.095
  R=153+rnd*9-29*strand
 elif k in ('scarf','tie'):
  # portrait silk screen with cream rolled and double stitched border
  if k=='scarf':
   su=2*u+.016*np.sin(v*8)+.04
   sv=1-v*.84+.28*(abs(u-.5)*2)**.67
   col=sw('scarf',su,sv)
   border=np.minimum(b*.85,(1-v)*size[1])
   hem=sm(14,12,border)
   col=mix(col,np.array([108,36,39],dtype='f')+rnd[...,None]*8,hem[...,None]*.73)
   trim=gauss(border-8,1.05)+gauss(border-12,.56)+gauss(border-5,.49)
   col+=trim[...,None]*np.array([105,97,78],dtype='f')*(.49+.38*dust[...,None])
   seam(border-4,a,.65)
   seam(border-15,a,.52)
   gain*=1-.11*gauss(border,5)
   gain*=1+.42*np.clip(C,-.75,.65)
  else:col=sw('scarf',a/260+i*.31,b/289)
  col*=np.array([.94,1.17,1.17],dtype='f')
  R=185+11*rnd
  height+=rnd*.026+.00059*(col.mean(2)-60)
 elif k in ('web','plate','canvas','cuff'):
  col=sw('web',a/233+.32*i,b/234+.62*i)
  col=(col*.72+np.array([33,29,23],dtype='f'))*np.array([.96,1,1.13],dtype='f')
  height+=.0017*(col.mean(2)-100)+.047*np.sin(a*6)*np.sin(b*5)+rnd*.043
  if k=='cuff':
   col=col*.48+np.array([164,153,136],dtype='f')
   seam(size[1]*.65-b,a,.72)
  if k=='plate':
   gain*=1.025
   side=np.minimum(u,1-u)*size[0]-size[0]/20
   base=np.minimum(v,1-v)*size[1]-size[1]/20
   seam(side-9,b);seam(base-8,a)
   gain*=1-.21*sm(14,6,np.minimum(side,base))
   seam(X,Z,.77,.4)
   seam(X+57,Z,.6,.4);seam(X-57,Z,.6,.4)
  elif k=='web' and w>300:
   gain*=1.13+.045*np.sin(a*2.8)
   for t in [-92,-48,0,48,92]:
    seam(X-t,b,.94,1.84)
    gain+=gauss(X-t-2,1.33)*.31
   seam(size[1]*np.minimum(v,1-v)-16,a,.62,1.3)
  else:
   seam(a-.25*size[0],b,.9);seam(a-.75*size[0],b,.86)
   gain*=.95+.033*np.sin(b*3)
  R=190+14*rnd
 elif k in ('gold','horn','metal','leather','belt','sole','tread','lace'):
  col=sw('hide',a/210+.48*i,b/210+i*.45)
  wear=sat((col.mean(2)-78)/76)
  height+=.0015*(col.mean(2)-50)+rnd*.025
  if k in ('metal','gold','horn'):
   tone={'metal':[145,106,65],'gold':[224,161,75],'horn':[64,44,30]}[k]
   patina=(wear*1.23+dust*.65+sat(C-.22)*.52+rnd*.04)
   col=np.array(tone,dtype='f')*(.66+.77*patina[...,None])+(22*patina[...,None])
   R=123-56*patina+14*rnd;M[:]=214 if k=='metal' else 238
   if k=='horn':
    M*=.18
    gain*=1+gauss(v-.6,.085)*.93
    gain*=1-.85*gauss(v-.84,.06)*sm(.26,.76,np.cos(u*tau*4))
   gain=.47+.56*A
  else:
   M[:]=0;R=119+39*dust+14*rnd
   col=col*np.array([.76,.86,.94],dtype='f')
   if k=='sole' or k=='tread':
    col=col*.54+14
    R+=56;gain*=.8
    seam(b-36,a,1.5)
    gain+=gauss(b-42,3)*.4+gauss(b-19,1)*.4
    if k=='tread':gain*=.65+.35*(np.sin(Y*.48+np.abs(X)*.53)>.1)
   if k=='lace':col+=43
   if k=='leather':
    seam(Y+141,Z+X,.91,1.6);seam(Y+137,Z+X,.75)
    seam(Y+.74*Z-13,X+Z,1,2);seam(Y-55,Z,.83)
    crease=gauss(Y+118,15)*np.sin(Y*1.3+np.cos(X*.3))
    height+=crease*.18;gain+=crease*.085
    col+=np.array([51,42,33],dtype='f')*((sm(-151,-197,Y)+.5*sm(68,37,Z))*dust)[...,None]
 else:
  col=sw('suiting',a/563+.67*i,b/555+.21*i)
  col=col*np.array([.77,.87,.78],dtype='f')+np.array([9,6,6],dtype='f')
  R=183+12*rnd+14*dust
  height+=.0017*(col.mean(2)-65)+rnd*.043+.034*np.sin(a*4.1+b*3.8)
  # garment construction seams, fly, shoulder topstitching and lining
  if k=='trousers':
   seam((u-.50)*size[0],b,1.4,.78)
   seam(np.minimum(u,1-u)*size[0],b,1.25)
   seam(b-32,a,.8)
   p=gauss(np.sin(tau*(u-.255)),.057)
   gain*=.92+.26*p-.14*gauss(np.sin(tau*(u-.24)),.049)
   stress=gauss(Z-538,83)+gauss(Z-143,70)
   col+=((dust**2)*stress)[...,None]*np.array([58,48,27],dtype='f')
  if k=='coat':
   front=np.minimum(u,1-u)*40
   fl=sm(2.37,2.96,front)
   cut=sm(1128,1063,Z)*sm(844,861,Z)
   seam((front-2.59)*23+sm(900,844,Z)*9,b,1.3*cut+.025,1)
   gain*=(1-.47*gauss(front-2.32,.34)*cut)
   gain*=1-.15*(1-fl)*sm(1005,950,Z)
   gain*=1-.43*gauss(Z-841,12)*fl
   # darts and back vents
   seam((u-.5)*size[0],b,1.14)
   seam((front-14.55)*22-sm(1290,860,Z)*7,b,.89,.52)
   seam((front-5.21)*23,b,.77,.41)
   seam(Z-866,a,.1+.68*fl)
   gain*=1-.39*gauss(X,1.8)*(Y<0)
   mask=(Y<0)*sm(990,944,Z)*sm(858,885,Z)
   seam((X-18+18*sm(900,865,Z)),Z,.04+.92*mask)
   gain*=1-.37*gauss(abs(X)-81,25)*gauss(Z-1048,2)*(X>0)*(Y<0)
  if k=='sleeve':
   seam((u-.385)*size[0],b,1.12)
   seam((u-.94)*size[0],b,.95)
   seam(b-28,a,1.31)
   seam(b-size[1]*.897,a,.83)
   gain*=1-.26*sm(.893,.97,v)
   col+=((dust**2)*gauss(Z-1180,69))[...,None]*np.array([47,39,30],dtype='f')
  if k=='waist':
   seam(26-np.minimum(a,size[0]-a),b,.74)
   gain*=1.12
  if k=='welt' and h>125:piping(.86)
  # diagonal tension ripples across suit
  folds=(.031*np.sin(Z*.31+np.cos(.116*X)+.127*Y)+.046*np.sin(.22*Z+.13*X+.19*Y+2*np.sin(.063*Y+.031*Z)))
  gain*=1+folds*.68
  gain*=1+.38*np.clip(C,-.73,.64)
  gather=gauss(Z-1177,95) if k=='sleeve' else (gauss(Z-546,112)+gauss(Z-164,76) if k=='trousers' else 0.)
  gain*=1+gather*(.127*np.sin(.112*Z+.048*X+1.5*np.sin(Y*.035))+.068*np.sin(.072*Z+.039*Y+.031*X))
  gain*=1-.18*gauss(Z-852,13)*(Y>0)
  col=col*.75+.25*np.array([76,39,36],dtype='f')
  height+=folds*1.98
  col+=((dust**3)*.76)[...,None]*np.array([39,31,24],dtype='f')
 col*=np.maximum(gain,.14)[...,None]
 # derivative normal in local UV frame, OpenGL green up
 gy,gx=np.gradient(height,dy,dx)
 tx=nx*.91-gx;ty=ny*.91-gy
 norm=np.dstack((tx,ty,np.ones_like(tx)))
 norm*=1/np.sqrt(1+tx*tx+ty*ty)[...,None]
 orm=np.dstack((sat(A-.14*sat(-C))*255,np.clip(R,53,238),M))
 return col,127.5+norm*127.5,orm
for m in [0,1]:
 bufs=[np.full((4096,4096,3),c,dtype='uint8') for c in [(47,31,24),(128,128,255),(255,182,0)]]
 for i,c in enumerate(charts):
  if c['mat']!=m:continue
  x,y,w,h=c['xywh']
  for buf,img in zip(bufs,shade(c,i)):
   buf[y-10:y+h+10,x-10:x+w+10]=np.pad(np.clip(img+.5,0,255).astype('uint8'),((10,10),(10,10),(0,0)),mode='edge')
 for buf,name in zip(bufs,['base','normal','orm']):
  Image.fromarray(buf[::-1]).save('tmp/%d-%s.jpg'%(m,name),quality=95,subsampling=0)
 print('paint',m,flush=True)

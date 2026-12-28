"""Flat-light albedo painting in sculpt space. sRGB palette values."""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,abs
def sat(x):return np.maximum(0,np.minimum(1,x))
def S(a,b,x):
 y=sat((x-a)/(b-a))
 return y*y*(3-2*y)
def E(x):return exp(-x*x)
def H(d,w=2):return S(w,-w,d)
def lerp(a,b,t):return np.asarray(a)+(np.asarray(b)-a)*np.asarray(t)[...,None]
def tint(a,t):return np.asarray(a)*np.asarray(t)[...,None]
def gradient(x,*cols):
 a=np.array(cols)
 u=sat(x)*(len(a)-1);i=np.minimum(len(a)-2,u.astype(int))
 return lerp(a[i],a[i+1],u-i)
noise_map=np.random.default_rng(2406).uniform(-1.,1.,(512,512)).astype('f')
def noise(x,y):
 i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 a=x-i;b=y-j
 i=i%512;j=j%512;ip=(i+1)%512;jp=(j+1)%512
 return (noise_map[i,j]*(1-a)+noise_map[ip,j]*a)*(1-b)+(noise_map[i,jp]*(1-a)+noise_map[ip,jp]*a)*b
def stroke(x,y):
 # curved locks and fine tapered broken lines within each lock
 w=10*noise(x/27,y/43)+2.8*noise(x/12,y/21)+2*sin(x*.06+y*.11)
 a=x+w
 coarse=noise(a/14,y/44)
 mid=noise(a/5.5,y/27)
 g=noise((a+x)*.245,y/15)
 k=noise((a+x)*.40,y/8)
 sheen=sat((noise((a+x)*.159,y/27)-.25)*2)**2
 return .43*coarse+.58*mid+.56*g+.34*k+.44*sheen,coarse*9+mid*6+g*4+k*2
def yarn(s,t,count,nrows):
 # interlocked V stitches
 v=t*nrows; u=s*count
 drift=.22*sin(v*3.1+.8*sin(u*.8))+.073*sin(v*4.4+u*.9)
 z=u+drift
 m=(z%1)-.5
 a=v+abs(m)*1.43+.055*cos(z*2*pi)+noise(z*4,v*5)*.055
 seam=(a%1)-.5
 q=np.abs(m)
 rib=1-(2*seam)**2
 thread=cos(a*31.416+sin(v*5)+z*6)
 fuzz=noise(u*8,v*9)
 return .43+rib*.45+.046*thread+.15*fuzz+.13*sin(q*6.28)-.32*E((q-.49)/.06)-.21*E(q/.045)-.13*E((abs(seam)-.5)/.1)
def ellipse(x,y,a,b):return np.hypot(x/a,y/b)
def paint(key,p,n,st,ao):
 x,y,z=p; X=abs(x);nx,ny,nz=n;u,v=st
 if key=='keeper':
  # tab stitched through both ends of the mantle
  w=abs(u-.5);t=v-.52
  line=E((w-.399)/.023)*S(-.16,.14,sin(68*v))
  a=np.arctan2(t,(u-.5)*.51)
  r=np.hypot((u-.5)*.51,t)
  q=(a+pi/6)%(pi/3)-pi/6
  x1=r*cos(q);y1=r*abs(sin(q))
  flake=H(np.minimum(np.maximum(x1-.144,y1-.009),np.maximum(abs(x1-y1-.075)-.009,y1-.045)),.006)
  cl=gradient(.43+.24*cos(u*3*pi+2)*.3-.49*ao+.08*noise(29*u,32*v)+.26*nz,[13,38,35],[29,77,52],[84,124,59],[167,170,70])
  return lerp(cl,[255,196,67],np.maximum(flake,line))
 if key=='scarf':
  h=v+.035*sin(2*pi*u+.6)+.015*sin(4*pi*u+.4)
  wool=yarn(u*1+(h>.508)*.018,h,24,4.5)
  l=199+62*wool-22*E((h-.51)/.046)-18*E((h-.15)/.1)-26*E((h-.92)/.14)+7*nz-32*ao
  return tint([1,1,1],l)
 if key=='puff':
  f,j=stroke(500*u,259*v)
  r=9*noise(31*u+f*.5,11*v)+7*noise(103*u,29*v)
  return tint([1,1,1],235+16*nz+f*21+r-22*ao)
 if key=='mouth':
  q=abs(u-.5)*2
  a=gradient(v,[65,19,33],[128,29,45],[52,13,34],[32,9,23],[63,17,23])
  tongue=H(ellipse(q,v-.27,.53,.285)-1,.062)
  a=lerp(a,gradient(v*2,[172,37,59],[255,119,122],[226,57,85]),tongue)
  a=lerp(a,[255,199,166],E((u-.445)/.041)*E((v-.39)/.049)*.75)
  a=lerp(a,[155,31,62],E(q/.04)*E((v-.13)/.25)*.6)
  # tiny cream canines
  a=lerp(a,[255,235,200],H(ellipse(q-.59,v-1.08,.081,.336)-1,.14))
  return a
 side=key.split('.')[0];front=-ny
 if key in ('mask','nape','neckline','crown'):
  # comb the cheeks out and turn the strokes up the forehead
  cheek=S(78,278,X)*S(1040,870,z)
  s=X+.32*y*sat(X/200)+.105*z+19*sin(x*.019+y*.009+z*.016)
  t=z+.15*y
  streak,fray=stroke(s,t)
  a,b=stroke(z-.28*X+sin(X/86)*29+.26*y,X-.32*y)
  streak=streak*(1-cheek)+a*cheek;fray=fray*(1-cheek)+b*cheek
 elif key=='brush':streak,fray=stroke(1110*u+30*sin(6*v+u*6.28),1300*v)
 elif side=='ear':streak,fray=stroke(X+.6*y-.25*z,z)
 else:streak,fray=stroke(X+.7*y+.36*z+18*sin(y/78),z-.5*X)
 l=.514+.33*nz+.126*front-.148*nx+.052*sin(z/56+x/97)+.042*noise(x/66+y/82,z/69)-.37*ao
 l+=.116*streak
 # warm bounced light, honey at edges and lilac in shade
 if side=='leg':l+=.044
 if side=='arm':l+=.022
 if key in ('mask','nape','neckline','crown'):l+=.045-.06*E((z-732)/45)
 red=gradient(l,[102,34,50],[163,49,31],[218,75,25],[248,117,27],[255,179,64])
 cream=gradient(l,[157,92,88],[217,146,120],[250,196,157],[255,229,189],[255,249,215])
 dark=gradient(l,[47,24,41],[72,33,35],[100,47,34],[138,70,42],[187,103,56])
 green=gradient(l,[15,42,48],[26,65,56],[49,98,65],[96,133,66],[166,170,70])
 col=red
 if key in ('mask','nape','neckline','crown'):
  # cheek frosting with broken edges, blush and freckles
  limit=897-24*E((X-130)/83)+.077*(X-190)-24*E((X-297)/125)-.11*max0(X-298)
  edge=limit-z-94*S(-75,199,y)-107*S(60,235,y)-73*S(313,405,X)+fray*1.5
  white=S(-9,8,edge)
  col=lerp(red,cream,white)
  haze=E((X-218)/69)*E((z-851)/32)*S(-123,-246,y)
  col=lerp(col,[246,93,68],.42*haze)
  for dx,dz,r in [(207,853,4.2),(227,860,5.1),(246,851,3.5),(219,841,3.1)]:
   col=lerp(col,[177,66,39],.6*H(np.hypot(X-dx,z-dz)-r)*S(-110,-196,y))
  # tilted forest-green knit band runs up one side beneath the snow puff
  line=1186+.56*(x+53)-.00045*y*y
  dist=(z-line)*.9
  band=H(abs(dist)-25,2.4)*S(42,-13,x)
  col=tint(col,1-.25*E((dist+29)/14)*S(42,-13,x))
  wool=yarn((y+460)/780,(dist+34)/68,21,2.05)
  col=lerp(col,tint(green,.49+.54*wool+.13*cos(dist/6)),band)
  if key=='mask':col=features(col,p,st,streak)
 elif side=='ear':
  # inner ear shaped as a warm flame
  a=(u-.366)*2*pi
  q=np.sin(a)
  r=abs(q)*.84+.22*(1-v)+.48*S(.66,1,v)
  inside=H(r+fray*.0025-.83,.05)*S(.08,.29,v)*S(.915,.788,v)*S(0,.6,cos(a))
  tip=S(.45,.83,v+.15*abs(q)+fray*.0035)
  col=lerp(col,tint(dark,.79),tip)
  val=.69-.55*r+.146*streak+.29*v
  inner=gradient(val,[111,40,30],[178,57,43],[246,115,77],[255,175,118],[255,221,163])
  flame=S(.46,.37,r+.6*(v-.35)+fray*.013)
  col=lerp(col,lerp(inner,cream,.92*flame),inside)
  col=tint(col,1+.14*E((r-.86)/.095)*sin(v*pi))
  if key=='ear.R':
   dist=(z-1186-.56*(x+53)+.00045*y*y)*.9
   wool=yarn((y+460)/780,(dist+34)/68,21,2.05)
   col=lerp(col,tint(green,.49+.54*wool+.13*cos(dist/6)),H(abs(dist)-25,2.4)*S(.24,.02,v))
 elif key=='brush':
  edge=v-.61-.027*sin(12.56*u+1)-.041*sin(31.415*u+.84)-.012*sin(94.248*u)+fray*.0034
  col=lerp(red,cream,S(-.022,.028,edge))
  col=tint(col,1-.18*E(v/.2)+.05*sin(15*v)*sin(19*u))
 elif side=='leg':
  dip=S(146,98,z+.17*y+fray*1.6)
  col=lerp(red,dark,dip)
  dx=X-118+.08*(y+52)
  for a in (-1,1):
   d=dx-a*(28-(y+166)*.137)
   w=S(-73,-154,y)*S(2,21,z)
   col=tint(col,1-(.53*E(d/6.1)+.21*E(d/13.2)-.135*E((d-11)/7))*w)
  col=pads(col,dx,y+65,-nz*S(25,8,z))
 elif side in ('arm','thumb'):
  f=(X-387)*.67-(z-371)*.74
  across=(X-397)*.74+(z-370)*.67
  col=lerp(red,dark,S(-65,-8,f+fray*1.6))
  if side=='arm':
   for a in [-1,1]:
    d=y+51-21*a+.08*(f-84)
    col=tint(col,1-(.55*E(d/4.4)+.24*E(d/8.2)-.14*E((d-9)/5))*S(60,114,f))
   col=pads(col,(y+50)*1.78,(65-f)*1.62,-(.74*nx*np.sign(x)+.67*nz))
  if side=='thumb':col=tint(col,1+.14*S(0,.55,v))
  if side=='arm':col=mantle(col,green,p,l,ao,streak,True,st)
 elif side=='coat':
  bib=S(-7,9,z-298-.0048*X*X+fray*1.27)*S(8,-85,y)
  col=lerp(red,cream,bib)
  col=mantle(col,green,p,l,ao,streak,False,st)
 return col
def max0(x):return np.maximum(0,x)
def pads(col,dx,dy,facing):
 mask=S(.48,.89,facing)
 for k,h,a,b in [(0,15,49,47),(-61,-58,19,25),(0,-80,22,27),(61,-58,19,25)]:
  v=dy-h+(11*cos(dx/18) if h>0 else 0)
  r=ellipse(dx-k,v,a,b)
  col=tint(col,1-.33*E((r-1)/.18)*mask)
  col=lerp(col,gradient(.86-.52*r+.22*v/b,[96,35,46],[174,68,65],[244,144,111]),mask*H(r-1,.09))
 return col
def mantle(col,green,p,l,ao,streak,arm,st):
 x,y,z=p;X=abs(x)
 a=np.arctan2(X,-y)
 length=a*192
 radial=np.hypot(x,y)
 # curved opening, flared shoulders and gold piping
 h=z-393+15*cos(a*2)-.125*max0(X-186)
 d=length-39-.39*(594-z)
 e=.5*(d+h-np.hypot(d-h,34))
 if not arm:
  # scalloped white bib & piping, two amber four-hole buttons
  lace=z-343-.0037*X**2+9*cos(x*.14)
  col=tint(col,1+(.18*E((lace-5)/7)-.23*E((lace+1)/6))*S(-42,-145,y))
  for zc in [449,532]:
   r=np.hypot(x,z-zc)
   m=S(-70,-140,y)
   col=tint(col,1-.39*E(np.hypot(x,z-zc+9)/31)*m)
   c=gradient(.54+.41*cos((r-19)*.41)+.16*sin((z-zc)/8),[113,46,19],[197,99,23],[254,173,42],[255,241,128])
   c=lerp(c,[88,36,25],H(np.hypot(X-5,abs(z-zc)-5)-3.1,1.6))
   col=lerp(col,c,H(r-23)*m)
 col=tint(col,1-.47*E((e+4)/17))
 green=tint(green,(1+.07*sin(14*a+z*.018)+.035*sin(29*a-z*.015)+.04*streak-.23*E((z-582)/29)))
 green=tint(green,1+.19*E((e-9)/6)-.24*E((e-17)/4)-.31*E(e/4))
 # embroidered laurel, satin stitch thread highlights
 dist=length-.80*(z-413)
 dist+=max0(radial-196)*1.21
 dist+=12*sin(a*4)
 f=e-42-4*sin(dist*.052)
 px=(dist+8)%49-24.5
 py=abs(f)-10
 q=ellipse(px*.86+py*.51,py*.86-px*.51,14,5)
 sprig=np.minimum(abs(f)-2.25,(q-1)*5)
 sprig=np.minimum(sprig,np.hypot(px-21,f-3.3)-4)
 thread=np.minimum(sprig,abs(e-9)-2.3)
 gold=gradient(l+.2+.13*sin(.71*(px-py))+.12*E((f-2)/2),[122,50,25],[215,112,19],[255,191,44],[255,233,123])
 green=tint(green,1-.3*E((thread-2.7)/4))
 green=lerp(green,gold,H(thread,1.6))
 return lerp(col,green,H(-e,1.8))
def features(col,p,st,streak):
 x,y,z=p; X=abs(x)
 # Muzzle. Round cheek pads, crease and dimple at each side
 upper=822+4*E(X/21)+27*(X/111)**2.7
 upper+=np.sign(x)*3*(X/111)**2.7
 d=z-upper
 extent=S(132,104,X)*S(-238,-304,y)
 col=tint(col,1+extent*(.1*E((d-16)/10)-.27*E(d/9)-.21*E((d+6)/12)))
 col=lerp(col,[67,25,27],extent*H(abs(d)-3.6,1.4))
 col=lerp(col,[95,34,23],E((X-119)/14)*E((z-851)/5)*.7)
 col=lerp(col,[80,30,26],H(X-3.1,1.35)*S(817,828,z)*S(887,858,z))
 # Button nose carved into the raised bridge
 dx=X/47; v=(z-872)/28
 shape=(abs(x/(43+10*sat(v+.3)))**2.7+abs(v-.28*dx**1.4)**2.5)**.4
 nose=gradient(.48+.37*v-.16*dx+.071*streak,[38,16,23],[48,19,20],[74,32,26],[118,61,41],[185,112,76])
 nose=tint(nose,1-.46*E(x/2.6)*S(880,859,z))
 nostril=ellipse(X-25,z-871-(X-25)*.31,9.5,6)
 nose=lerp(nose,[29,10,17],H(nostril-1,.25))
 nose=lerp(nose,[255,218,158],.78*E((x+8)/21)*E((z-889-.11*x)/3.1))
 nose=lerp(nose,[255,241,199],.95*H(ellipse(x+23,z-885,6,4)-1,.28))
 col=tint(col,1-.4*E((shape-1)/.22))
 col=lerp(col,nose,H(shape-1,.048))
 # Foreshortened almond eyes with a rising outer canthus
 a=(X-144)/85
 b=z-916-15*a-np.sign(x)*2
 q=sat(1-a*a)
 top=23*q**.64+2*a-2
 bottom=-31*q**.8-2
 ext=S(1.045,.975,abs(a))
 ridge=H(abs(a)-1,.09)
 shade=E((b-top-3)/24)*ridge
 col=tint(col,1-.31*shade+.115*E((b-top-32)/14)*ridge-.21*E((b-bottom)/9)*ridge)
 col=tint(col,1-.28*E((b-top-19)/3)*E((a-.28)/.63))
 col=lerp(col,[58,20,21],H(np.maximum(bottom-4-b,b-top-5),2)*ridge)
 eye=gradient(.79-.42*E((top-b)/11)-.29*abs(a)**2-.08*(b/23),[149,70,45],[222,149,99],[255,228,183],[255,247,219])
 ix=X-132;iy=z-914-.03*ix
 theta=np.arctan2(iy,ix)
 ir=ellipse(ix,iy,39,42)
 gold=.54-.39*iy/37+.066*sin(31*theta+ir*2)+.063*cos(55*theta-ir*4)
 iris=gradient(gold,[35,14,18],[94,38,13],[173,73,12],[231,126,13],[255,202,47])
 iris=lerp(iris,[44,15,16],S(.81,.989,ir))
 pupil=ellipse(ix+2,iy-6,25,30)
 iris=lerp(iris,[37,14,19],H(pupil-1,.06))
 iris=lerp(iris,[133,78,59],.43*E((ix+6)/23)*E((iy-15)/12))
 eye=lerp(eye,iris,H(ir-1,.05))
 eye=tint(eye,1-.39*E((b-top)/12))
 for xx,yy,r in [(-15,7,9.25),(13,-10,3.8)]:
  eye=lerp(eye,[255,253,228],H(np.hypot(ix*np.sign(x)-xx,iy-yy)-r,1.35))
 col=lerp(col,eye,H(np.maximum(bottom-b,b-top),1.28)*ext)
 lash=b-top-1-max0(a-.86)**2*131
 width=6.6+3.8*a+2*E((a-.81)/.25)
 width*=S(1.34,1.03,a)*S(-1.14,-.75,a)
 col=lerp(col,[39,13,20],H(abs(lash)-width,1.55)*S(-1.09,-.96,a)*S(1.32,1.23,a))
 # brush tapered eyebrows, one cocked
 t=(X-61)/145
 base=998+23*sin(t*2.99)-18*t+np.sign(x)*(11+7*(1-t))
 dz=z-base
 width=18.5*(1-.86*sat(t)**1.9)
 r=np.hypot(max0(-t*144)+max0((t-1)*144),dz)-width
 col=tint(col,1-.47*E((r+6)/14)*S(18,-4,dz))
 brow=gradient(.31+.28*dz/20+.14*streak+.24*E((dz-7)/4),[51,16,20],[85,29,20],[129,53,24],[179,77,28])
 col=lerp(col,brow,H(r,1.7))
 return col
if __name__=='__main__':
 from atlas import *
 from PIL import Image
 import os
 uv=coords();np.save('tmp/uv.npy',uv)
 ao=np.load('tmp/ao.npy') if os.path.exists('tmp/ao.npy') else np.zeros(len(V))
 im=bake(uv,normals(V,F),ao,paint)
 Image.fromarray(im).save('tmp/atlas.jpg',quality=98,subsampling=0)

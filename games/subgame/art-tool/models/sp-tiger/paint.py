import numpy as np
import sculpt as S
def plate(uv,f):
 # scan the triangular charts at texel centers
 u=uv.copy();u[:,:,1]=1-u[:,:,1];u=u*1024-.5
 idx=np.full((1024,1024),-1,int);w=np.zeros((1024,1024,3))
 for i,(a,b,c) in enumerate(u):
  x,y=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int);X,Y=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)+1
  if X<=x or Y<=y:continue
  yy,xx=np.mgrid[y:Y,x:X];q,r=b-a,c-a
  det=q[0]*r[1]-q[1]*r[0]
  if abs(det)<1e-6:print('UV degenerate',i);continue
  h=((xx-a[0])*r[1]-(yy-a[1])*r[0])/det
  k=((yy-a[1])*q[0]-(xx-a[0])*q[1])/det
  valid=(h>=-1e-6)&(k>=-1e-6)&(h+k<=1+1e-6)
  idx[y:Y,x:X][valid]=i
  w[y:Y,x:X][valid]=np.stack([1-h-k,h,k],2)[valid]
 return idx,w
def paint(v,nr,ao,f,uv,regions,keys):
 index,bc=plate(uv,f);mask=index>=0
 img=np.zeros((1024,1024,3))
 y,x=np.where(mask);i=index[mask]
 interp=lambda d:np.einsum('ni,nij->nj',bc[mask],d[f[i]])
 p=interp(v);n=interp(nr);oc=interp(ao[:,None])[:,0]
 for j,key in enumerate(keys):
  ids=regions[i]==j
  a,b,c,d=S.rects[key]
  u=(x[ids]+.5-a)/(c-a); t=(d-y[ids]-.5)/(d-b)
  if key=="tail":u,t=t,u
  img[y[ids],x[ids]]=shade(key,u,t,p[ids],n[ids],oc[ids])
 for i in range(7):
  for a,b in [(0,1),(1,0),(0,-1),(-1,0)]:
   m=~mask & np.roll(mask,(a,b),(0,1));img[m]=np.roll(img,(a,b),(0,1))[m];mask|=m
 return np.clip(img,0,255)
def C(x):return np.clip(x,0,1)
def E(x):
 t=C(x);return t*t*(3-2*t)
def smooth(x,s=.002):return E(.5+x/(2*s))
def col(x):return np.asarray(x)[...,None]
def blend(a,b,x):return a+(np.asarray(b)-a)*col(C(x))
def g(x):return np.exp(-(x*x))
def noise(x,y,z=0):
 X=np.floor(x);Y=np.floor(y);Z=np.floor(z)
 a=E(x-X);b=E(y-Y);c=E(z-Z)
 m=X.astype(int)+103*Y.astype(int)+7207*np.asarray(Z,int)
 def level(m):
  q=(1-a)*base[m&65535]+a*base[(m+1)&65535]
  return (1-b)*q+b*((1-a)*base[(m+103)&65535]+a*base[(m+104)&65535])
 return level(m)*(1-c)+level(m+7207)*c
base=np.random.default_rng(333).normal(size=65536)
pi=np.pi
def yarn(x,y):
 # several plied threads forming loops of stockinette
 i=x%1-.5
 j=y+np.abs(i)*.63
 k=j%1-.5
 d=abs(i)-.21-.32*k+.035*np.cos(k*5)
 fiber=np.cos(ten*(d*2.1+.68*k))*1.7
 return .36*g(d/.185)+.65*g(d/.12)*(.85+.15*np.cos(4*k))+.08*g((d+.06)/.056)+fiber*.022
ten=pi*10
def shade(nm,u,t,p,n,ao):
 X,y,z=p.T;x=abs(X)
 n=n/np.maximum(.0001,np.linalg.norm(n,axis=1,keepdims=True))
 nx,ny,nz=n.T
 key=n@[-.45,-.48,.75];rim=n@[.65,.44,.62]
 # fine random fibres modulated by the flow of the pile
 rnd=noise(X*471+z*120,y*400,z*490)
 if nm=='keeper':
  # Honey ribbed back tab with a six-point embroidered snowflake.
  k=yarn(t*5,u*10)
  c=blend(np.array([194.,93.,19.]),[255.,196.,54.],.14+.76*k)
  c=blend(c,[125.,56.,26.],smooth(.058-np.minimum(t,1-t),.021))
  stitch=g((abs(t-.5)-.405)/.018)*smooth(np.sin(2*pi*u*13)+.52,.16)
  c=blend(c,[255.,247.,210.],stitch)
  h=(u-.556)*2.08;v=t-.5
  angles=[np.pi*i/3 for i in range(3)]
  snow=np.zeros_like(u)
  for a in angles:
   dx=abs(h*np.cos(a)-v*np.sin(a));dy=abs(h*np.sin(a)+v*np.cos(a))
   snow=np.maximum(snow,smooth(.032-dy,.017)*smooth(.304-dx,.027))
   snow=np.maximum(snow,smooth(.026-abs(dx-dy-.132),.017)*smooth(.123-dy,.017))
  c=blend(c,[255.,246.,209.],snow)
  return c*col(.92+.135*key+.055*rnd-.47*ao)
 if nm in S.team or nm=='hat':
  if nm=='hat':
   theta=u*24
   brim=E((.60-t)/.03)
   xx=theta*3;yy=t*13
   rib=.5-.5*np.cos(2*pi*theta)
   knit=yarn(xx,yy)
   v=.13*np.cos(theta*2*pi+pi*.62)+.20*rib-.39*g((rib-.03)/.13)
   brite=1+.21*(knit-.58)+v*.54+.06*rnd
   brite-=.22*g((t-.562)/.036)+.27*E((.22-t)/.16)+.15*g((t-.99)/.1)
   # chain-stitch contrast band around the turned brim
   yy0=(t-.336)*18
   diam=abs((u*16+.5)%1-.5)*2+abs(yy0)*.52
   band=(smooth(1.05-diam,.11)-smooth(.45-diam,.11))*brim
   clr=blend(np.array([254.,170,28]),[255,236,149],band)
   clr=blend(clr,[189,82,19],g((t-.176)/.014)+g((t-.497)/.014))
   a=brite*(.92+.13*key-.38*ao)
   return clr*col(a)+np.array([14,4,21])*col(1-C(a))
  if nm=='scarf':
   u=(u*(22./24)+13./24)%1
   ribbon=u*9
   a=t*2.0+.036*np.sin(2*pi*ribbon)
   k=yarn(t*4.7+.06*np.cos(2*pi*ribbon),u*37+.025*rnd)
   dark=.18*g((t-.562)/.042)+.18*g((t-.08)/.12)
   light=.768+.301*k+.035*np.cos(2*pi*a+1)+.024*rnd-dark
  if nm=='flap':
   a=u*11
   k=yarn(a,-t*6+.031*rnd)
   light=.778+.284*k+.027*rnd+.046*np.sin(pi*2*a+.8)-.14*g((t-.08)/.17)
   light-=.10*g((t-.856)/.018)
  if nm=='pom':
   q=noise(X*60,y*60,z*60)
   light=.886+.066*q+.049*rnd+.042*noise(X*128,y*128,z*128)+.087*np.sin(t*58+q*1.6+np.cos(u*30*pi))-.10*g((t-.11)/.17)
  l=C(light*(.986+.07*key-.28*ao))
  return np.zeros_like(p)+col(255*(.38+.62*l))
 corner=nm.startswith('corner')
 if corner:nm='face' 
 if nm.startswith('mouth'):
  v=E((.33-y*-1)/.042)
  return blend(np.array([84.,26,42]),[43,13,34],v)+col(4*rnd)
 if nm=='tongue':
  c=blend(np.array([167.,44,62]),[255,126,124],E((-y-.268)/.055))
  return c*col(.91+.09*nz+.023*rnd-.16*g(X/.003)*E((z-.807)/.008)) + col(43*g((x-.018)/.009)*g((y+.33)/.007))
 big=noise(X*26,y*24,z*22)
 b=noise(X*55,y*61,z*57)
 if nm in ['face','back']:
  # fan out on cheeks and flow up forehead
  flow=E((.94-z)/.12)*E((x-.07)/.22)
  A=(x+flow*.49*(z-.82))*(1-flow*.51)+flow*(z-.77)*.62
  B=(y-.12*z)
  D=z-.65*x*flow
 elif nm.startswith('arm') or nm.startswith('thumb'):
  A=.73*x+.69*z;B=y-.13*z;D=z-x*.56
 elif nm=='tail':
  A=np.sin(2*pi*u)*.074;B=np.cos(2*pi*u)*.074;D=t
 else:A=X;B=y+.08*z;D=z
 a=A+.003*big+.0012*b
 bb=B+.003*noise(X*21+21,y*23,z*22)+.0012*b
 wisps=noise(a*101,bb*99,D*31)
 hairs=noise((a+.0009*wisps)*205,bb*211,D*58)
 tufts=noise(a*82,bb*78,D*15)
 fur=wisps*.31+hairs*.36+big*.14+rnd*.23+.13*b+.45*tufts
 if nm in ['face','back','trunk','arm.L','arm.R','leg.L','leg.R']:
  # sculpt the nap with tapered, overlapping slivers of highlights
  if nm=='face':
   I=x+.32*(z-.86)*E((.99-z)/.14)
   I=I*(1-flow*.78)+(z-.8)*flow
   J=z-x*.95*flow
  elif nm.startswith('arm'):I=(x+z)*.71+.34*y;J=x-z
  else:I=X-.26*z*np.sign(X);J=z
  J=J+.004*b
  for m in range(3):
   h=J*(23+m*7)+.34*m
   q=I*(45+m*13)+.3*np.sin(25*y+91*z+m)+.3*m+.13*big+.07*b+.18*(h%1-.5)**2
   h=h+.45*np.sin(np.floor(q)*54+m*31)
   line=(q%1-.5)/(.026+.16*np.sin(pi*(h%1)))
   fur+=(g(line)-.63*g(line-1.77))*.93*np.sin(pi*(h%1))
 jig=.003*wisps+.002*hairs+.0021*b+.0012*rnd
 # base ginger and stripe dye
 c=blend(np.array([228.,82,17]),[255.,161,37],.60+.092*big+.05*b+.25*nz)
 chocolate=blend(np.array([76.,35,35]),[119.,59,30],.41+.09*big+.29*nz)
 cream=blend(np.array([250.,210,176]),[255.,246,215],.49+.10*big+.35*nz)
 if nm in ['face','back']:
  # continuity across long side of head, collar of pale fur
  a=np.arctan2(x,-y)
  edge=.854+.045*g((x-.326)/.122)+.017*g(x/.10)-.18*E((a-1.52)/.92)
  white=smooth(edge-z+jig,.009)
  c=blend(c,cream,white)
  # swept side markings
  for i,(start,end,zc,sl,width) in enumerate([(.82,1.91,.977,-.020,.019),(.77,1.89,.931,-.059,.024),(.68,1.30,.899,-.071,.022)]):
   h=C((a-start)/(end-start))
   amp=np.sin(pi*h)**.74
   d=z-zc-sl*h-.015*np.sin(h*pi*1.35)
   stripe=smooth(width*amp-abs(d+jig*.71),.004)*E(amp*8)
   c=blend(c,chocolate,stripe)
  # back chevrons
  for i,(zc,span,width) in enumerate([(1.133,1.34,.027),(1.046,1.50,.034),(.942,1.35,.036),(.842,1.11,.031),(.759,.74,.022)]):
   h=(pi-a)/span;shape=E((1-h)*1.65)
   d=z-zc+.104*h**1.22-.010*np.sin(h*6+i*.7)
   c=blend(c,chocolate,smooth(width*shape**.65-abs(d+jig),.005)*E(shape*15))
  if nm=='face':
   # crown marks
   for i in range(3):
    h=C((z-(1.014+.038*i))/.153)
    d=abs(x-[.0,.065,.125][i]-.03*h*(i>0))
    c=blend(c,chocolate,smooth(.022*h**.60-d+jig*.59,.003)*E(h*7))
   c*=col(1-.26*E((z-1.108-X*.174)/.068)*E((.209-x)/.09))
   # warm blaze, pale lids and dark brow arches
   c=blend(c,[255,184,68],.43*g(x/.045)*g((z-.98)/.076))
   e=(x-.148)/.090
   c=blend(c,[140,61,22],.64*g(e/.99)*g((z-.973)/.061))
   lid=E((1-e**2)*3)
   c=blend(c,cream,lid*E((1.004+.003*e-.038*e**2-z+jig)/.021)*E((z-.91)/.034))
   # blush rouged into fur, white whisker lines and brown whisker roots
   c=blend(c,[253,110,89],.53*g((x-.224)/.072)*g((z-.858)/.03))
   for i in range(3):
    d=z-(.857-.015*i)-(.053-.11*i)*(x-.196)
    c=blend(c,[173.,81,47],.79*g((x-.237)/.071)*smooth(.00195-abs(d),.0012))
   # cream snout
   m=((x-.047)/.066)**2+((z-.844)/.041)**2
   c=blend(c,[133,59,33],.69*g((m-1)/.49))
   c=blend(c,[255,233,194],smooth(1-m+jig*25,.22))
   for xx,zz,r in [(.046,.846,.0047),(.077,.842,.004),(.060,.831,.0036),(.212,.869,.0041),(.236,.862,.0038),(.248,.875,.0032)]:
    d=np.hypot(x-xx,z-zz)
    c=blend(c,[118,52,39] if xx<.1 else [218,94,52],smooth(r-d,.0015))
   # dark lip piping
   arch=np.exp(-((x-.099)/.039)**2)
   low=.799+.003*np.cos(x*52)+.023*arch
   high=.817+.005*np.cos(x*52)+.018*arch
   lip=np.maximum(np.maximum((z-high),low-z),x-.0915)
   lip=np.minimum(lip,np.hypot(x-.092,z-.833)-.0065)
   lip=np.minimum(lip,np.maximum(x-.0005,np.abs(z-.839)-.016))
   c=blend(c,[77,28,27],smooth(.004-lip,.0022))
   c=blend(c,[85,28,31],smooth(.0060-np.abs(z-.835-.80*(x-.093)),.002)*g((x-.095)/.014))
   # graphic eye contour, honey glass irises
   e=(x-.146)/.083
   bottom=.899+.012*e**2+.001*e
   top=.967+.004*e-.032*e**2-.023*e**4
   edge=np.minimum((z-bottom),(top-z))
   shadow=E((.015+edge)/.03)
   c=blend(c,[98,41,30],.7*shadow)
   c=blend(c,[65,25,26],smooth(edge+.005,.002))
   sclera=blend(np.array([255.,242,210]),[209,131,92],.60*g((z-top)/.017))
   q=(X-np.sign(X)*.132)/.048
   v=(z-.931)/.046
   d=np.hypot(q,v)
   iris=blend(np.array([51.,23.,28.]),[242,142,28],E((-v+.36)/1.18)+.058*np.sin(np.arctan2(q,v)*30))
   iris=blend(iris,[56,24,30],smooth(d-.88,.042))
   iris=blend(iris,[41,18,31],smooth(.645-np.hypot(q,v-.065),.04))
   iris=blend(iris,[113.,66,86],.37*g((v-.43)/.24))
   for hx,hz,r in [(-.32,.29,.221),(.32,-.20,.092),(-.47,-.48,.066)]:
    iris=blend(iris,[255,254,238],smooth(r-np.hypot(q-hx,v-hz),.035))
   sclera=blend(sclera,iris,smooth(1-d,.035))
   c=blend(c,sclera,smooth(edge,.002))
   liner=top+.001+.005*np.sin((e+1)*1.6)
   wing=np.maximum(liner,.913+.14*(x-.23))
   c=blend(c,[56.,20,23],smooth(.0065-abs(z-wing),.002)*E((e+1.11)/.18)*E((1.36-e)/.34))
   # slanted thick brows
   u=(x-.068)/.16;side=np.sign(X)
   path=1.015+.018*np.sin((u+.075)*pi)-.016*u+.016*side*(1-u)
   width=.0195*(1-.44*u)
   d=np.sqrt((z-path)**2+np.maximum(np.maximum(0,-u),u-1)**2*.16**2)-width+.009*E((u-.6)/.42)
   c=blend(c,[115.,47,27],.5*g((d-.002)/.012))
   c=blend(c,[68.,29,27],smooth(-d+jig*.32,.003))
   c=blend(c,[149.,68,37],.57*g((z-path-.007)/.006)*smooth(-d,.004))
   # broad shiny coral nose
   h=(z-.889)/.030
   w=.059*(1+.42*h)
   dist=np.maximum((x/(w.clip(.015)))**2+h*h-1,abs(h)-1)
   sn=blend(np.array([182.,49,42]),[255.,123,95],E((h+1)/1.86))
   sn=blend(sn,[106,25,42],smooth(.0090-abs(x-.035+.016*(h+.25)**2),.003)*g((h+.25)/.38))
   sn=blend(sn,[255,222,179],.92*g((h-.61-.06*np.cos(X*60))/.079)*g((X+.015)/.033))
   sn=blend(sn,[255,208,171],g((X+.029)/.009)*g((h-.38)/.129))
   c=blend(c,[125.,42,26],smooth(.26-dist,.15))
   c=blend(c,sn,smooth(-dist,.082))
   fur*=1-.91*C(shadow+smooth(.1-dist,.1))
   c=blend(c,[93,37,30],g((x-.094)/.008)*g((z-.837)/.009)*.92)
   if corner:
    c=blend(c,[77.,28,27],smooth(.094-x,.005))
    c=blend(c,[232.,192,156],.7*E((x-.102)/.015))
    ao=ao*.38
 elif nm=='trunk':
  a=np.arctan2(x,-y)
  for i in range(4):
   h=(pi-a)/(1.81+.07*i)
   amp=E((1-h)*1.8)
   d=z-.535+.081*i+.065*h-.01*np.sin(h*6+i)
   c=blend(c,chocolate,smooth(.031*amp**.62-abs(d+jig),.004)*E(amp*14))
  c=blend(c,cream,smooth((1-((z-.412)/.196)**2-(a/.82)**2)+jig*13,.079))
  c*=col(1-.16*g((X+.046)/.083)*E((z-.35)/.095)*E((-y-.1)/.04))
 elif nm.startswith('ear'):
  # dark rim and a warm cupped concha
  xx=(x-.310)*.84-(z-1.132)*.54
  yy=(x-.310)*.54+(z-1.132)*.84
  r=np.hypot((xx+.001)/.074,(yy+.001)/.078)
  c=blend(c,chocolate,smooth(1.28-r+jig*14,.094))
  c=blend(c,[255,222,172],smooth(.68-r+jig*13,.108)*smooth(y,.01))
  rose=blend(np.array([242.,132,105]),[255,222,179],E((-yy+.013)/.066))
  rose=blend(rose,[165,65,55],.59*g((r-.73)/.15))
  c=blend(c,rose,smooth(.829-r+jig*11,.076)*smooth(-y-.024,.01))
 elif nm=='tail':
  d=np.cos((t+.012*np.sin(u*4*pi)+jig)*10*pi-.53)
  c=blend(c,chocolate,smooth(d-.10,.107)*E((.99-t)/.036))
 elif nm.startswith('leg'):
  for zz in [.183,.139]:
   d=z-zz+.018*np.sin(y*18)+.006*np.sin(x*42)
   c=blend(c,chocolate,smooth(.014-abs(d+jig),.004)*E((x-.059)/.065)*E((.218-z)/.035))
  c=blend(c,cream,smooth(.102-z-y*.104+jig,.008))
  # toe seams
  d=(x-.137)
  sep=abs(abs(d)-.038)
  c=blend(c,[150,78,55],(.68*g(sep/.006)+.26*g(sep/.014))*E((-y-.117)/.063))
  pad=g(((x-.125)/.062)**2+((y+.034)/.052)**2)
  for j in [-1,0,1]:
   pad+=g(((x-.137-.058*j)/.025)**2+((y+.127-.014*abs(j))/.028)**2)
  c=blend(c,[241.,113,111],smooth(pad-.20,.15)*E((-nz-.38)/.44))
 elif nm.startswith('arm'):
  for i in range(3):
   d=t-.117-.169*i+.063*np.cos(2*pi*u+i*.76)+jig*1.61
   amp=.99-.90*np.maximum(0,np.cos(2*pi*u-.18-.66*i))
   c=blend(c,chocolate,smooth(.051*amp-abs(d),.008))
  c=blend(c,cream,smooth(t-.561+jig*2,.02))
  seam=abs(abs(y+.039)-.028)
  c=blend(c,[154,78,55],.86*g(seam/.006)*E((t-.73)/.156))
  pads=g((t-.711)/.064)*g(np.sin(pi*u)/.51)
  for off in [-.115,0,.115]:
   pads+=g((t-.854+.025*abs(off)/.115)/.029)*g(np.sin(pi*(u-off))/.12)
  c=blend(c,[251,137,113],smooth(pads-.38,.24))
 elif nm.startswith('thumb'):
  c=blend(cream,[231.,166.,132.],.28*g((t-.385)/.21)+.16*E((t-.81)/.18))
  c*=col(1-.105*g((t-.30)/.139))
 # warm light and lilac bounce, brushed pile
 dark=C(-.39*key+.16-.12*nz+.58*ao)
 lit=.937+.115*key+.112*nz+.079*fur-.46*ao
 if nm.startswith(('arm','thumb')):lit-=.025+.017*E((-z+.39)/.12)
 lit-=.095*E((.102-z)/.1)
 lit+=.027*E((z-.6)/.13)
 if nm=='face':
  lit=lit*(1-.85*shadow)+shadow*.86
 c=c*col(lit)+col(dark)*[14.,-9.,11.]+col(dark**2)*[12.,7.,25.]
 c+=col(E((rim-.50)/.52)**2)*[34.,21.,19.]
 return c

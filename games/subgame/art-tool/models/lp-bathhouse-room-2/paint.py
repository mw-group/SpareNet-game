"""Room2. Bake local lighting and ornament in chart space (all chart coordinates top down)."""
import numpy as np, math, json, os, sys
from PIL import Image,ImageDraw,ImageFont
from numpy import sin, cos, sqrt, arctan2, exp, pi, maximum as mx, minimum as mn, abs
np.seterr(all='ignore')
tau=2*pi
rng=np.random.default_rng(73)
def sat(a):return np.clip(a,0,1)
def vec(a):return np.array(a,dtype=np.float32)
def v(a):return np.asarray(a,dtype=np.float32)[...,None]
def mix(a,b,f):return a+(b-a)*v(sat(f))
def ga(a):return exp(-a*a)
def sm(a,b,f):
 z=sat((f-a)/(b-a))
 return z*z*(3-2*z)
def line(x,r,fe=.001):return sm(r+fe,r-fe,abs(x))
def ridge(t,*knots):
 k,c=zip(*knots)
 return np.stack([np.interp(t,k,col).astype('f') for col in zip(*c)],axis=-1)
def ease(t,*keys):return np.interp(t,*zip(*keys)).astype('f')
def grid(w,h):
 return np.meshgrid((np.arange(w,dtype='f')+.5)/w,(np.arange(h,dtype='f')+.5)/h)
def noise(u,w,h=None):
 if h is None:h=w
 return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize(u.shape[::-1],Image.Resampling.BICUBIC))
def rgb(arr):return Image.fromarray(np.clip(arr+.5,0,255).astype('uint8'))
def stamp(x,y,r,aa=.004):
 mask=sm(1+aa,1-aa,sqrt(x*x+y*y)/r)
 for i in (-1,1):
  for j in (-1,1):
   mask=mx(mask,sm(.49+aa,.49-aa,sqrt((x/r-1.15*i)**2+(y/r-1.15*j)**2)))
 return mask
source=np.array(Image.open('swatches.png').convert('RGB'),dtype='f')
q=len(source)//2
patch=[source[j*q+6:j*q+q-6,i*q+6:i*q+q-6] for j in range(2) for i in range(2)]
avg=[p.mean((0,1),dtype=np.float64).astype('f') for p in patch]
def sw(m,u,t,relative=True):
 def mirror(z):return (abs(1-abs(z)%2)*(q-13)).astype(int)
 a=patch[m][mirror(t),mirror(u)]
 return a-avg[m] if relative else a
coords={}
def begin(name,w=2048,h=2048):
 global sheet,atlas,X,Y,rh
 sheet=name;atlas=Image.new('RGB',(w,h),(71,39,40));X=Y=rh=0
def put(name,a):
 global X,Y,rh
 if not isinstance(a,Image.Image):a=rgb(a)
 w,h=a.size
 if X+w+16>atlas.width:X=0;Y+=rh;rh=0
 assert Y+h+16<=atlas.height,(name,X,Y,w,h)
 coords[name]=(sheet,atlas.width,atlas.height,X+8,Y+8,w,h)
 atlas.paste(Image.fromarray(np.pad(np.asarray(a),((8,8),(8,8),(0,0)),mode='edge')),(X,Y))
 X+=w+16;rh=max(rh,h+16)
def save():
 print(sheet,atlas.size,'used',X,Y+rh,flush=True)
 atlas.save('tmp/'+sheet+'.jpg',quality=97,subsampling=0,optimize=True)
def boxdist(x,y,w,h,rad=.03):
 a=abs(x)-w+rad;b=abs(y)-h+rad
 return sqrt(mx(a,0)**2+mx(b,0)**2)+mn(mx(a,b),0)-rad
def fade(d,k):return ga(mx(d,0)/k)
def stone(x,y,sx,sy,row,b):
 # A worn kiln-rounded edge, individually pitted, with the lip catching the light
 u=(x/sx-row*.5); t=y/sy
 i=(np.floor(u).astype(int)+50)%90;j=(np.floor(t).astype(int)+50)%90
 a=(u%1-.5)*sx;c=(t%1-.5)*sy
 h=rng.uniform(-1,1,(90,90,4)).astype('f')[i,j]
 w,h0=x.shape[::-1]
 n=noise(x,w//6,h0//6);f=noise(x,w//2,h0//2)
 grain=sw(0,x*.88+h[...,1],y*.91+h[...,0])
 grain+=sw(0,x*.35+2.2,y*.35-1.3)*.4
 heavy=mx(n-1.12,0)
 da=a+.0017*n+.0010*f
 dc=c+.0014*f+.0017*n
 d=-boxdist(da,dc,sx*.5,sy*.5,.02+h[...,1]*.008)-.005*heavy
 nd=sat(.5+(abs(dc)-abs(da)+(sx-sy)*.5)*40)
 unit=(1-nd)*np.sign(da)+nd*np.sign(dc)
 v0=b+v(h[...,2])*vec([12,10,9])+v(h[...,3])*vec([6,0,-3])+grain*.64+v(n*1.55+f*1.25)
 v0+=v(ga((d-.02)/.023))*vec([8,5,4])
 v0+=v(ga((d-.013)/.006)*(15+26*unit+8*n))*vec([1,.91,.76])
 v0+=v(ga((d-.023)/.006)*heavy*24)
 v0-=v(ga((d-.005)/.004)*32)
 v0=mix(v0,b*.53+vec([6,5,10])+v(n*4+f*2+ga((d-.002)/.002)*14),sm(.009,.003,d))
 return v0,d
def floor():
 begin('Kiln')
 u,t=grid(2016,1680)
 x=(u-.5)*8.988;y=t*7.494
 a=abs(x)
 im,d=stone(x,y,.5,.5,0,vec([164,106,87]))
 # waves inlaid in the outermost free course
 r=a-3.25
 b=abs(r)
 g=noise(u,280,225)
 slate=vec([50,86,107])+sw(0,x*.58,y*.58)*.55+v(g*2)
 wave=np.zeros_like(x)
 for k in range(2):
  dx=((r+.094*k+.094)%.188-.094)
  dy=((y+.0625*k)%.125)
  R=sqrt(dx**2+dy**2)
  W=line(R-.099,.007,.003)+line(R-.073,.004,.003)*.84+line(R-.046,.004,.003)*.78
  wave=np.where((R<.108)&(dy>.0625),W,wave)
  if k==1:
   dx0=((r+.094)%.188-.094)
   dy0=y%.125;R0=sqrt(dx0*dx0+dy0*dy0)
   wave=np.where((dy0<.0625)&(R0<.108),line(R0-.099,.007,.003)+line(R0-.073,.004,.003)*.84+line(R0-.046,.004,.003)*.78,wave)
   wave=np.where((dy<.0625)&(R<.108),W,wave)
 slate=mix(slate,vec([241,185,102])+v(g*4),wave*.94)
 slate=mix(slate,vec([57,70,89]),sm(.182,.191,b))
 slate=mix(slate,vec([245,189,104]),line(b-.211,.013,.003)+line(b-.188,.004,.003))
 # circular bath mon seals
 rr=((y+1.25)%3.5)-1.75
 rad=sqrt(r*r+rr*rr)
 slate=mix(slate,vec([39,68,94]),sm(.188,.179,rad))
 slate=mix(slate,vec([255,215,136]),line(rad-.156,.007,.004)+stamp(r,rr,.063,.06))
 slate+=v(ga((d-.013)/.008)*18)
 im=mix(im,slate,(b<.251)*sm(.004,.013,d))
 # overglaze bounce and lamp reflections
 n=noise(u,34,32)*.55+noise(u,174,136)*.32+g*.13
 im+=v(ga((x+.3)/2.8)*ga(y/5))*vec([16,17,21])
 im-=v(sat((a-2.74)*.62))*vec([40,33,29])
 im-=v(sm(6.18,7.65,y))*vec([24,19,16])
 for xx in (-2.3,2.3):
  dx=x-xx;dy=y-3.4
  e=ga(dx/1.67)*ga(dy/2.13)
  im+=v(e)*vec([42,38,25])
  lineglow=ga((dx+.06*n)/.32)*ga(dy/1.5)*(.62+.20*n)
  im+=v((lineglow*.90+ga(dx/.77)*ga(dy/.8)*.55)*sm(.003,.017,d))*vec([56,54,36])
  im+=v(ga(dx/.4)*ga(dy/1.9)*sm(.79,1.56,n))*vec([44,45,26])
 im+=v(ga((a-3.58)/.13)*(.68+n*.15))*vec([46,23,12])
 im=mix(im,vec([56,32,44])+v(n*2),.53*ga((a-3.91)/.28)+.75*ga((a-4.16)/.092))
 # painted umbrae fit both ends under a half turn
 L=boxdist(a-2.4,y-6.045,.72,.452,.05)
 shade=.19*fade(L,.49)+.23*fade(L,.145)+.14*fade(L,.064)
 for xx in np.arange(1.8,3.01,.24):
  shade+=.60*ga((a-xx)/.077)*fade(abs(y-6.04)-.4,.071)
 B=sqrt((x-1.1)**2+(y-5.9)**2)-.145
 S=boxdist(x+1.13,y-5.82,.13,.04)
 shade+=.68*fade(B,.039)+.30*fade(B,.19)+.66*fade(S,.05)+.25*fade(S,.19)
 shade+=.155*ga((x+1.23)/.084)*ga((y-6.14)/.26)
 im=mix(im,vec([49,29,38])+v(n*2),shade)
 # Fold UV seam on a grout line.
 im=mix(im,vec([91,58,57]),sm(.007,0,y))
 put('floor',im)
 u,t=grid(2016,88)
 put('sill',vec([103,62,58])+sw(0,u*11,t*.47)*.63+v(ga((t-.09)/.07)*29-t*28-sm(.025,.005,abs((u*18)%1-.5))*27))
 # two extra strips are allocated to shade the edge return at the ends
 u,t=grid(2016,196)
 im,d=stone(u*8.988-.494,.45-t*.9,.5,.5,0,vec([125,76,63]))
 put('edge',im-v(32*t))
 save()
def walls():
 begin('Firebrick')
 for outer in [False,True]:
  for half in [0,1]:
   u,t=grid(2016,320)
   y=-7.985+7.485*u if not half else -.50+7.985*u
   z=1.2475*(1-t)
   a,d=stone(y+.5,z,1,.25,np.floor(z/.25)%2,vec([181,85,59]))
   # deeper red course under the bright coping
   a+=v((z>1)*1.)*vec([23,18,12])
   a+=v(ga((z-1.225)/.031))*vec([37,32,23])
   a+=v(ga((abs(y)-3.4)/1.8))*vec([22,17,12])
   if not outer:
    a-=v(.64*ga((z-.33)/.21)+.5*ga((z-.76)/.148)+.14*ga((z-.53)/.44))*vec([90,58,40])
    a-=v(ga((abs(y)-3.9)/.135)*sm(.76,.91,z)+ga((abs(y)-1.3)/.24)*sm(.79,1.2,z))*vec([38,25,20])
    a-=v(ga(((y+1.3)%2.6-1.3)/.113)*ga((z-.45)/.52))*vec([21,15,9])
    a+=v(ga((z-.62)/.09))*vec([18,10,4])
   a=mix(a,vec([55,28,36]),.53*ga(z/.24)+.34*ga(z/.043))
   put(('outside' if outer else 'wall')+str(half),a)
 for i in range(2):
  u,t=grid(2016,100)
  y=u*7.5-.5
  a,d=stone(y+.5,.3*t,1,.3,0,vec([221,121,78]))
  put('coping'+str(i),a+v(ga((t-.09)/.076)*22))
 u,t=grid(432,394)
 a,d=stone(u*.3,(1-t)*.25,.3,.25,0,vec([174,78,56]))
 put('wallcap',a)
 for i in range(3):
  u,t=grid(396,394)
  x=(u-.5)*2;y=(t-.5)*2
  z=sqrt(x*x+y*y)
  parent='tube2' if i<2 else 'tube0'
  tex,_,_,ox,oy,w,h=coords[parent]
  iu=(.5 if i!=1 else .192)+x*[.032,.035,.059][i]
  iv=([.25,.50,0][i]+y/(6 if i<2 else 8))%1
  T=np.asarray(Image.open('tmp/'+tex+'.jpg'))
  copper=vec(T[(oy+iv*h).astype(int),(ox+iu*w).astype(int)])
  shadow=vec([52,25,34])
  copper=mix(copper,shadow,.73*ga((z-.61)/.19))
  b=brass(.52+.19*cos(5*arctan2(x,y))-.28*y+.24*ga((z-.656)/.035))
  copper=mix(copper,b,line(z-.645,.04,.008))
  put('saddle'+str(i),copper)
 u,t=grid(344,394)
 put('mount',iron(.13+.35*cos(2*pi*t)+.45*sin(pi*u)+.05*noise(u,42))*.74)
 save()
def brass(s):
 return ridge(s,(0,(62,28,34)),(.25,(139,65,34)),(.57,(231,143,54)),(.78,(255,195,74)),(1,(255,240,164)),(1.16,(255,253,222)))
def iron(s):
 return ridge(s,(0,(33,22,36)),(.26,(43,44,57)),(.55,(56,83,88)),(.83,(85,125,122)),(1,(151,168,141)),(1.26,(235,213,152)))
def enamel(s):
 return ridge(s,(0,(51,18,33)),(.24,(117,22,34)),(.55,(208,41,31)),(.8,(251,79,45)),(.99,(255,151,92)),(1.24,(255,240,191)))
def spec(t):
 return .46+.26*cos(t)+.13*sin(t)+.21*cos(3*t-1.5)+.08*sin(5*t)+.28*ga((t-.77)/.12)
def bolt(im,x,y,r,light=1):
 R=sqrt(x*x+y*y)/r
 im=mix(im,vec([35,18,28]),.6*sm(1.55,.92,R))
 im=mix(im,brass(.48+light*.25-.4*y/r-.13*x/r+.26*ga((R-.79)/.11)-sm(.8,1.1,R)*.22),sm(1.09,.91,R))
 return im
def pipes():
 begin('Steam')
 for i,h in enumerate((585,493,408,363)):
  w=2016 if i!=3 else 1456
  u,vv=grid(w,h)
  t=(vv-.25)*tau
  a=abs(u-.5)
  n=noise(u,24,18)+noise(u,162,59)*.41
  f=noise(u,512,256)
  t=t+.014*n+.005*f
  sel=sw(1,u*(2.14 if i!=3 else 1.4)+i*.73,vv*.90+.52*i)
  S=spec(t)-.052
  T=ridge(S,(0,(76,31,39)),(.21,(119,49,32)),(.43,(175,76,40)),(.75,(232,135,63)),(.96,(249,178,89)),(1.22,(255,231,169)))
  T+=sel*.55+v(3*n+f*1.6)
  # red underlight, soft enamel reflection and long narrow specular breaks
  T+=v(ga((t-2.23)/.29))*vec([49,28,7])+v(ga((t-1.67)/.042)*sat(.52+.3*n))*vec([49,38,26])
  T+=v(ga((t-.69)/.033)*(.74+.36*n)+ga((t-.79)/.014)*sat(n))*vec([64,65,58])
  T+=v(ga((t-.83)/.5)*(ga((a-.272)/.066)*.8+ga((a-.13)/.034)))*vec([23,24,20])
  T-=v(ga((t-.005)/.47))*(vec([28,24,15]) if i!=2 else vec([1,2,3]))
  T+=v(ga((t-.86)/.65)*(.68+cos(7*u)))*vec([17,16,11])
  # patina around the swaged joint 
  p=sm(.325,.5,a)
  wear=sm(1.22,2.18,n*.88+f*.26)*p
  T=mix(T,iron(.54+.15*n+.15*f),wear*.74)
  k=abs(a-.468)
  T+=v(ga((k-.002)/.0017)*26-ga(k/.0017)*42)
  T=mix(T,vec([52,25,35]),.53*ga((a-.5)/.018)+.20*ga((a-.5)/.086))
  # close the back seam
  T=mix(T,vec([126,59,42]),sm(.47,.5,abs(vv-.5)))
  if i==2:
   T=mix(T,vec([62,30,32]),.58*ga((u-.5)/.053)*ga((t-.31)/1.26))
  if i==1:T=T*vec([.906,.816,.85])+vec([1,1,6])
  if i==0:T=T*vec([.976,.954,.9])
  put('tube'+str(i),T)
 u,t=grid(528,363)
 s=spec(t*tau-1.57)
 a=abs(u-.5)
 f=noise(u,75,170)
 K=s+.05*f
 A=iron(K)+sw(1,u*.66,t*2)*.54
 A=mix(A,brass(K+.115)+v(5*f),sm(.235,.248,a))
 A+=v(ga((a-.333)/.025)*32+ga((a-.224)/.01)*32-ga((a-.262)/.012)*53)
 A-=v(ga((a-.02)/.01)*16)
 A=bolt(A,u-.5,((t*8+.5)%1-.5)*3.17,.126,s)
 A=mix(A,vec([52,21,25]),.88*sm(.357,.51,a))
 put('collar',A)
 save()
def dial(w):
 u,t=grid(w,w)
 x=2*u-1;y=2*t-1
 r=sqrt(x*x+y*y)
 a=arctan2(x,-y)
 R=.61+.25*cos(a+.48)+.19*cos(3*a-1.49)+.14*cos(5*a-.77)
 bg=vec([255,240,199])+sw(0,u,t)*.15-v(sat(r)*11+ga((r-.84)/.15)*35+ga((r-.84)/.06)*35)
 bg-=v(sm(.52,.83,r)*sm(.1,-.6,y))*vec([13,18,19])
 navy=vec([50,44,56]);rust=vec([196,45,37])
 bg=mix(bg,navy,line(r-.752,.006,.002))
 bg=mix(bg,rust,sm(1.37,1.38,a)*sm(2.215,2.21,a)*line(r-.662,.038,.002))
 bg=mix(bg,vec([32,118,132]),sm(-2.215,-2.21,a)*sm(-1.37,-1.38,a)*line(r-.662,.036,.003))
 for i in range(-15,16):
  big=i%5==0
  mask=line(a-i*(2.21/15),.024 if big else .01,.003)*line(r-(.627 if big else .677),.094 if big else .045,.003)
  bg=mix(bg,navy,mask)
 bg=mix(bg,navy,stamp(x,y-.42,.055,.055))
 # numerals on dial
 img=rgb(bg)
 draw=ImageDraw.Draw(img)
 font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',int(w*.067),index=3)
 for i in range(7):
  t=(i-3)*2.21/3
  draw.text((w*(.5+.22*sin(t)),w*(.5-.22*cos(t))),str(i),anchor='mm',fill=(67,53,58),font=font)
 bg=np.asarray(img,dtype='f')
 for s in [1,0]:
  dx=x-.019*s;dy=y-.05*s
  X=dx*cos(.43)+dy*sin(.43);Y=dx*sin(.43)-dy*cos(.43)
  m=mx(line(X,.045-.054*Y,.004)*line(Y-.188,.46,.004),sm(.093,.08,sqrt(X*X+(Y+.201)**2)))
  bg=mix(bg,vec([98,51,31]) if s else enamel(.57-.29*sin(X*46)),m*(.47 if s else 1))
 bg=mix(bg,navy,sm(.12,.11,r))
 bg=bolt(bg,x,y,.092)
 bg=mix(bg,vec([255,251,228]),.29*sm(.48,.44,x*.5-y)+.43*line(.56-x*.5+y,.029,.004)*sm(.785,.76,r))
 bg=mix(bg,vec([255,255,249]),line(r-.71,.022,.006)*line(a+1.08,.31,.01))
 # turned rolled brass bezel
 rim=brass(R+ease(r,(.80,-.53),(.829,-.39),(.859,.13),(.889,.32),(.924,.01),(.95,-.04),(.954,-.27),(.966,.08),(.98,.22),(1,-.37)))
 rim+=sw(1,u,t)*.22
 return mix(bg,rim,sm(.802,.809,r))
def fittings():
 begin('Foundry')
 u,t=grid(1600,424)
 a=u*tau
 n=noise(u,124,40)
 s=.56+.19*cos(a*3+1.5)+.18*cos(5*a)+.29*ga((cos(a*3+.26))/.21)+n*.018
 blue=ridge(s+.12*ga((t-.445)/.13)-.22*ga((t-.71)/.09),(0,(22,18,44)),(.28,(29,40,74)),(.63,(46,74,132)),(.88,(66,109,172)),(1.1,(141,194,219)),(1.28,(245,240,201)))
 blue+=sw(1,u*4,t)*.19
 dx=((u*4+.5)%1-.5)*(.83+.85*(t-.49))
 blue=mix(blue,vec([18,30,63]),.8*stamp(dx,t-.492,.088,.05))
 blue=mix(blue,vec([255,242,205]),stamp(dx,t-.48,.081,.025))
 blue+=v(ga((cos(a*3-.85))/.076)*ga((t-.415)/.123))*vec([78,80,71])
 gold=brass(s+ease(t,(0,-.4),(.1,.27),(.14,-.34),(.19,.15),(.26,-.15),(.67,-.12),(.704,-.35),(.746,.31),(.793,-.23),(.847,.41),(.887,-.21),(.9,-.33),(.93,.02),(1,.41)))
 A=mix(blue,gold,sm(.243,.235,t)+sm(.715,.72,t)+line(t-.685,.007,.002))
 put('shade',mix(A,vec([255,229,132]),sm(.895,1,t)))
 u,t=grid(408,424)
 put('bulb',ridge(t,(0,(255,157,43)),(.31,(255,208,83)),(.58,(255,238,148)),(.84,(255,252,207)),(1,(255,255,242)))+v(ga((t-.63)/.16)*(9*cos(u*4*pi)+10)))
 put('dial',dial(704))
 u,t=grid(576,704)
 a=t*tau
 s=.58+.27*cos(a+.48)+.19*cos(3*a-1.49)+.14*cos(5*a-.77)
 n=noise(u,80,75)
 k=s+ease(u,(0,-.29),(.07,.1),(.19,-.02),(.25,-.3),(.45,-.13),(.56,.12),(.59,-.28),(.66,.14),(.89,.03),(1,-.22))+.024*n
 A=brass(k)+sw(1,t*.91,u*.75)*.32
 A=mix(A,iron(k+.12),line(u-.4,.15,.006))
 A+=v(ga((u-.632)/.009)*52-ga((u-.76)/.012)*52)
 put('bronze',A)
 u,t=grid(704,704)
 x=2*u-1;y=2*t-1;r=sqrt(x*x+y*y)
 a=arctan2(x,-y)
 s=.5+.25*cos(a+.48)+.12*cos(3*a-1.49)+.08*cos(5*a-.77)
 G=iron(s+.14*ga((r-.82)/.08))+sw(1,u,t)*.44
 G=mix(G,brass(s+.17),stamp(x,y,.239,.016)+line(r-.66,.013)+line(r-.91,.045)+line(r-.74,.013))
 for i in range(6):
  G=bolt(G,x-.815*cos(i*pi/3),y-.815*sin(i*pi/3),.044,s)
 put('hub',G)
 u,t=grid(1392,248)
 a=u*tau
 A=t*tau
 s=.50+.19*cos(a)+.08*cos(3*a+.54)+.23*sin(A)+.105*cos(2*A-1.1)
 T=enamel(s)+sw(1,u*2.4,t*.44)*.27
 T+=v(ga((t-.182-.033*cos(2*a))/.039)*(.65+.51*sin(3*a-.3)))*vec([57,82,97])
 T+=v(ga((t-.66)/.058)*.78)*vec([53,26,8])
 put('wheel',T)
 u,t=grid(608,248)
 put('spoke',enamel(.43-.18*sin(t*tau)+.22*ga((t-.827)/.085)+.09*cos(2*t*tau)-.13*ga((abs(u-.5)-.5)/.19)))
 u,t=grid(992,552)
 s=.64+.23*sin(t*tau)+.17*cos(t*6*pi)+.26*ga((t-.26)/.04)
 A=brass(s-.12)+sw(1,u*1.7,t)*.39
 A=mix(A,enamel(s+sin(9*u)*.13),line(u-.61,.24,.003))
 A=mix(A,iron(s-.09),sm(.325,.312,u))
 A+=v(-44*ga((u-.44)/.023)+53*ga((u-.48)/.014)-47*ga((u-.81)/.018))
 put('stem',A)
 u,t=grid(456,552)
 x=u*2-1;y=t*2-1;r=sqrt(x*x+y*y)
 A=enamel(.64-.17*x-.25*y+.22*ga((r-.91)/.045)-.24*ga((r-.69)/.04))
 A=mix(A,brass(.68+.25*sin(y*6)-.23*x+.24*ga((r-.54)/.02)),sm(.59,.57,r))
 A=mix(A,vec([72,35,32]),line(x*.68+y*.73,.058,.012)*sm(.4,.37,r))
 put('screw',A)
 u,t=grid(528,552)
 a=ga((u-.33)/.20)
 put('rope',vec([50,27,32])+v(ga((u-.27)/.098)*14+a*(12+10*sin(t*112-u*6))+ga((u-.8)/.12)*(31+18*sin(t*110-u*8)))+v(ga((u-.65)/.2))*vec([28,20,10]))
 save()
def generate():
 for fun in [floor,pipes,walls,fittings,timber]:
  rng.bit_generator.state=np.random.default_rng(200+len(fun.__name__)).bit_generator.state
  fun()
 json.dump(coords,open('tmp/charts.json','w'))
def cut(u,t,j):
 x=u*2-1;y=t*2-1
 R=sqrt(x*x+y*y)
 a=arctan2(y,x)
 offset=rng.uniform(-.18,.18,2)
 p,q=x+offset[0],y+offset[1]
 ang=arctan2(q,p)
 rad=sqrt(p*p+q*q)
 f=noise(u,39);g=noise(u,120)
 n=noise(u,7)+.27*f+.1*g
 wav=rad*(1+.046*sin(5*ang+j)+.027*sin(8*ang))+n*.017
 grain=sw(3,u+j*.31,t+j*.68)
 luv=vec([231,160,82])+vec(rng.uniform(-1,1))*vec([9,15,8])
 c=luv+grain*.29+v(sin(wav*29)*4+n*3)
 c-=v(ga(rad/.52))*vec([36,42,23])
 c+=v(sm(.4,.9,R))*vec([18,31,23])
 for k in np.arange(.075,1.28,.136):
  d=wav-k-rng.uniform(-.033,.033)
  c+=v((-ga(d/.012)*35+ga((d-.023)/.018)*26)*(.88+.34*sin(ang*2+k*16)))*vec([1,1,.69])
 c-=v(ga(rad/.076))*vec([58,43,21])
 for i in range(4):
  b=rng.uniform(-pi,pi)
  h=x*cos(b)+y*sin(b)
  d=x*sin(b)-y*cos(b)+.022*n+.02*sin(23*h+i)
  begin=rng.uniform(.11,.59) if i==0 else rng.uniform(.50,.80)
  W=(h-begin)*.096
  c+=v(line(d+W+.019,.012,.006)*sm(begin,.8,h))*vec([43,39,28])
  c=mix(c,vec([86,39,25]),line(d,W,.009)*sm(begin,begin+.047,h))
 d=R+.016*n+.019*sin(a*13)
 edge=sw(2,u,t,False)*.83
 edge+=v(ga((d-.853)/.046)*32-ga((d-.794)/.02)*31)
 c=mix(c,edge,sm(.802,.826,d))
 c+=v(ga((d-.777)/.021))*vec([37,30,10])
 c-=v((y*.086+.075)+ga((R-.926)/.039)*.22)*vec([137,109,66])
 c=mix(c,vec([51,24,31]),.36*sm(.759,.98,R)+(.32 if j<6 else .21)*sm(.38,.97,y))
 if j<6:
  c=mix(c,vec([48,20,31]),.13+.45*ga((y-1)/.38)+.18*sm(.48,1,R))
 return c
def timber():
 begin('Cedar')
 for j in range(3):
  u,t=grid(664,524)
  b=sw(2,.01+.98*u,t*.92+j*.42,False)
  grain=sw(3,u*1.4,t*2.9)
  k=cos(t*tau+.05)
  # side light and broken strips of inner bark
  c=b*vec([.8,.75,.81])+grain*.28+v(noise(u,25,79)*3)
  c+=v(k)*vec([33,22,14])+vec([7,7,12])
  c=mix(c,vec([39,18,27]),sm(0,2,j)*.43+.3*ga((k+1)/.43))
  c+=v(ga((u-.034)/.034)+ga((u-.948)/.026))*vec([39,27,13])
  c=mix(c,vec([43,21,25]),.34*sat(-k*1.4)+.18*ga(sin(3*t*tau)*3))
  put('bark'+str(j),c)
 for j in range(12):
  u,t=grid(324,324)
  put('cut'+str(j),cut(u,t,j))
 u,t=grid(1024,428)
 A=sw(3,t*.71,u*2.1,False)*1.07+vec([12,12,6])
 z=u*tau
 R=(16*u) % 1
 A+=v(14*cos(np.floor(u*16)*8)+28*cos(2*z)-21*t)
 A+=v(ga((R-.09)/.045)*35-ga((R-.018)/.028)*64-ga((R-.97)/.033)*27)
 A+=v(ga((t-.035)/.038)*51-ga((1-t)/.061)*49)
 A=mix(A,vec([255,235,174]),stamp((u+.25)%.5-.25,(t-.503)*.17,.021,.04))
 s=.56+.24*cos(z*2)+.21*cos(5*z+.36)+.16*ga((cos(z*3))/.13)
 r=abs(t-.5)-.311
 A-=v(ga((r-.095)/.043)*32+ga((r+.096)/.043)*32)
 B=iron(s+.18*ga((r+.048)/.012)-.23*ga((r-.044)/.01))
 B=mix(B,brass(s+.07),line(abs(r)-.056,.009,.002))
 B=bolt(B,((u+.0625)%.125-.0625)*5,r,.041,s)
 put('pail',mix(mix(A,B,line(r,.066,.005)),vec([63,29,34]),.55*ga((t-1)/.155)))
 for j in range(2):
  u,t=grid(488,428)
  A=iron(.35+.21*u-.24*t+.24*cos(u*2*pi+.56)+.32*ga((abs(u-.5)-.354)/.045)+.21*ga((u-.28)/.085))
  A+=sw(1,t*.9,u*.87)*.55
  A+=v(ga((t-.95)/.025)*(57+14*noise(u,111,19))+ga((t-.035)/.028)*53)
  A+=v(ga((t-.979)/.009)*89+ga((abs(u-.5)-.49)/.011)*59)
  A=mix(A,vec([242,174,90]),stamp(u-.5,t-.5,.074,.05)*.51)
  for i in [-1,1]:A=bolt(A,u-.5-.132*i,t-.134,.027)
  put('scoop'+str(j),mix(A,vec([32,20,33]),.41*ga((t-1)/.077)))
 u,t=grid(1184,324)
 A=sw(3,u*1.43,t*.65,False)*.9+v(27*cos(t*tau-.51))
 A+=v(ga((t-.24)/.054)*23)
 s=.49+.29*cos(t*tau-1.5)+.14*cos(3*t*tau)+.24*ga((t-.12)/.032)
 A=mix(A,iron(s),sm(.152,.15,u)+line(u-.89,.028))
 A=mix(A,brass(s+.14),line(u-.159,.015)+line(u-.868,.008)+line(u-.917,.008))
 put('grip',A)
 u,t=grid(824,324)
 A=sw(3,t*.72,u*2,False)*.86
 A-=v(ga(((u*16+.5)%1-.5)/.05)*47)
 A+=v(48*ga((t-.09)/.064)-t*52+cos(u*2*pi)*18)
 A=mix(A,vec([45,25,32]),.48*sm(.1,1,t))
 put('staves',A)
 save()

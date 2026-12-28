"""Texture baking in UV space, including art-directed light, insignia and facial details."""
import os, math, numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from atlas import pixels
from numpy import sin, cos, sqrt, exp, maximum as mx, minimum as mn, abs, pi
def sat(x):return np.clip(x,0,1)
def smooth(x):
 t=sat(x);return t*t*(3-2*t)
def g(x):return exp(-x*x)
def dot(x,y):return np.sum(x*y,axis=-1)
def unit(v):return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1.e-10)
def ramp(t,*colors):
 colors=np.array(colors);u=sat(t)*(len(colors)-1)
 a=np.minimum(u.astype(int),len(colors)-2)
 return mix(colors[a],colors[a+1],u-a)
def mix(a,b,t):
 t=np.asarray(t)[...,None];return np.asarray(a)*(1-t)+np.asarray(b)*t
def add(c,w,col):return c+np.asarray(w)[...,None]*col
def dark(c,w):return c*(1-np.asarray(w)[...,None])
def ink(d,r=.0018):return smooth(.5-d/r*.5)
def disc(x,y,rx,ry):return (np.hypot(x/rx,y/ry)-1)*mn(rx,ry)
def line(x,y,a,b,r=0):
 u,v=b[0]-a[0],b[1]-a[1]
 t=sat(((x-a[0])*u+(y-a[1])*v)/(u*u+v*v))
 return np.hypot(x-a[0]-u*t,y-a[1]-v*t)-r
def box(x,y,w,h,r):
 u=abs(x)-w+r;v=abs(y)-h+r
 return np.hypot(mx(0,u),mx(0,v))+mn(mx(u,v),0)-r
def poly(x,y,points):
 d=999;inside=False
 for a,b in zip(points,points[1:]+points[:1]):
  d=mn(d,line(x,y,a,b))
  if a[1]!=b[1]:
   inside=inside^(((y>a[1])!=(y>b[1])) & (x<(y-a[1])*(b[0]-a[0])/(b[1]-a[1])+a[0]))
 return np.where(inside,-d,d)
def noise(x,y):
 def rnd(a,b):return (sin(a*42.456+b*105.945+11.47)*8674.819)%1
 a=np.floor(x);b=np.floor(y);u=smooth(x-a);v=smooth(y-b)
 return (rnd(a,b)*(1-u)+rnd(a+1,b)*u)*(1-v)+(rnd(a,b+1)*(1-u)+rnd(a+1,b+1)*u)*v
def interp(data,F,tri,w):return np.sum(data[F[tri]]*w[...,None],axis=-2)
def occlusion(P,F,uv,tags,args):
 if os.path.isfile('tmp/ao.npz'):
  a=np.load('tmp/ao.npz')
  if np.array_equal(a['P'],P) and np.array_equal(a['uv'],uv):return a['oc']
 res=320
 ids,bc,_=pixels(uv*(res/1024),res,res)
 hit=ids>=0
 pts=interp(P,F,ids[hit],bc[hit])
 a,b,c=P[F].transpose(1,0,2)
 normals=unit(np.cross(b-a,c-a))[ids[hit]]
 bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
 rays=96
 vs=[Vector((math.cos(i*2.39996)*sqrt(1-h*h),math.sin(i*2.39996)*sqrt(1-h*h),h)) for i in range(rays) for h in [2*(i+.5)/rays-1]]
 def process(p,n):
  p=Vector(p+n*.0015);n=Vector(n);w=0
  for v in vs:
   co=n.dot(v)
   if co>0:
    d=bvh.ray_cast(p,v,.32)[3]
    if d is not None:w+=co*(1-d/.32)**2
  return min(1,w*4/rays)
 v=np.zeros_like(ids,float);v[hit]=[process(p,n) for p,n in zip(pts,normals)]
 # reconstruct, with nearby empty texels extrapolated at cuts
 for _ in range(4):
  r=np.zeros(v.shape);w=np.zeros_like(r)
  for k in [-1,0,1]:
   for j in [-1,0,1]:
    r+=np.roll(v*hit,(k,j),(0,1));w+=np.roll(hit,(k,j),(0,1))
  v=np.where(hit,v,r/mx(w,1));hit=w>0
 for _ in range(2):
  v=(4*v+sum(np.roll(v,k,j) for k in [-1,1] for j in [0,1]))/8
 t=(np.arange(1024)+.5)*res/1024-.5
 h=np.stack([np.interp(t,np.arange(res),row) for row in v])
 oc=np.stack([np.interp(t,np.arange(res),row) for row in h.T]).T
 np.savez('tmp/ao.npz',P=P,uv=uv,oc=oc)
 return oc
def paint(P,F,N,tags,uv,param,args):
 oc=occlusion(P,F,uv,tags,args)
 if 'ao' in args:return
 ids,bc,_=pixels(uv);ok=ids>=0
 canvas=np.zeros((1024,1024,3),float)
 for tag in sorted(set(tags)):
  mask=ok & (tags[ids]==tag)
  l=ids[mask];w=bc[mask]
  pos=interp(P,F,l,w);normal=unit(interp(N,F,l,w));par=interp(param,F,l,w)
  c=tint(tag,pos,normal,par,oc[mask])
  canvas[mask]=c
 for k in range(14):
  u=canvas.copy()
  m=ok.copy()
  for dx,dy in [(1,0),(0,-1),(-1,0),(0,1),(1,1),(-1,-1),(-1,1),(1,-1)]:
   valid=(~m)&np.roll(ok,(dx,dy),(0,1))
   u[valid]=np.roll(canvas,(dx,dy),(0,1))[valid]
   m|=valid
  canvas=u;ok=m
 # store sRGB artist values directly in a byte image
 img=bpy.data.images.new('Cobalt',1024,1024,alpha=False,float_buffer=False)
 rgba=np.concatenate((np.clip(canvas/255.,0,1),np.ones((1024,1024,1))),2)
 img.pixels.foreach_set(rgba.astype(np.float32).ravel())
 img.filepath_raw=os.path.abspath('tmp/Cobalt.jpg')
 img.file_format='JPEG'
 bpy.context.scene.render.image_settings.quality=98
 img.save(quality=98)
 return bpy.data.images.load(img.filepath_raw)
def tint(tag,pos,n,par,ao):
 x,y,z=pos.T;X=abs(x);nx,ny,nz=n.T;u,v=par.T
 grain=noise((x+.43*y)*325,(z+.56*y)*322)-.5
 brush=noise(x*123+y*83,z*112+x*26)-.5
 light=.53+.39*nz-.18*nx-.096*ny
 key=mx(0,-.61*nx-.29*ny+.737*nz)
 hot=mx(0,.76*nx+.48*ny+.42*nz)
 cool=mx(0,-.78*nx+.44*ny+.45*nz)
 rim=hot**7+cool**9
 if tag in ['head','body','wing','lock','bill']:
  # cool indigo, with warm light on the crown, small reflected strokes
  t=.45+.43*nz-.105*nx-.04*ny
  if tag=='head':t=t*.73+.27*((z-1.083)/.38)
  c=ramp(t,[16,13,42],[23,29,67],[33,46,96],[48,66,130],[75,88,153])
  c=add(c,rim,[56,41,48])
  c=add(c,key**11,[35,30,39])
  if tag=='head':
   c=add(c,hot**16,[43,32,27])
   c=add(c,sat(-ny*.48+nz*.88)**8,[13,17,27])
   c=add(c,g((nz-.4)/.35)*g((nx+.75)/.22)*smooth((y-.245)/.09),[19,24,36])
  c=add(c,g((nz+.61)*6),[10,11,16])
  c=add(c,grain*.55+brush,[6,7,10])
  if tag=='lock':
   c=add(c,g((v-.3)*6)*sat(nz)*g((u-2.6)*.67),[42,41,56])
   c=add(c,g((v+.26)*10)*g((u-2.9)*1.1)*sat(nz),[26,29,45])
  if tag=='wing':
   # feather tips curled over the rim
   e=u+.24*sin(v*2)
   d1=abs(z-.893-(.209-X)*.2+.42*(y+.18)-.004*sin(59*X))
   d2=abs(z-.864-(.209-X)*.22+.42*(y+.18)-.003*sin(59*X))
   d=mn(d1,d2)
   c=dark(c,.75*g(d/.0058)*smooth((e-6.6)/1.7))
   c=add(c,g((d-.012)/.006)*smooth((e-6.4)/2),[26,34,48])
   c=add(c,g((e-6.75)*1.26)*sat(nz),[24,25,34])
  if tag in ['body','head','bill']:
   w=ramp(.52+.35*nz-.1*nx-.21*ny,[108,90,124],[205,183,179],[255,240,218],[255,253,240])
   if tag=='body':
    mask=disc(x,z-.766,.198,.235)+.055*(z-.81)
    w=add(w,g((z-.952)/.032),[6,-14,-23])
    c=mix(c,w,ink(mask,.003)*(y<.19))
   else:
    # two lobes of a heart taper into a single cream cheek patch
    f=X/.222
    edge=1.219+.158*sqrt(sat(1-f**2))-.127*mx(0,1-X/.134)**1.75
    base=1.219-.13*sqrt(sat(1-f**2))
    mask=mx(mx(z-edge,base-z),X-.222)
    mask=mx(mask,(y-.099)*.48)
    # a soft ridge at the border, warmer in reflected scarf light
    w=add(w,-g(mask/.014),[22,34,38])
    w=add(w,g((z-1.108)/.044),[9,-21,-17])
    w=add(w,grain,[3,4,5])
    w=mix(w,[255,124,87],.53*g((X-.16)/.039)*g((z-1.194)/.026))
    w=mix(w,[255,154,116],.43*ink(disc(X-.16,z-1.194,.035,.021),.01))
    w=add(w,g((X-.167)/.009)*g((z-1.202)/.004),[11,26,19])
    w=dark(w,.2*g(disc(x,z-1.192,.07,.045)/.014)*(y>-.06))
    c=mix(c,w,ink(mask,.0022))
    c=add(c,g((mask-.009)/.006)*sat(nz+.1)*sat((.15-y)*14),[16,19,29])
    a=(X-.105)+.042*(z-1.25);b=z-1.244
    eye=disc(a,b,.039,.051)
    front=smooth((.115-y)/.04)*(tag!="bill")
    c=dark(c,front*(.19*g((eye-.001)/.005)+.12*g((eye-.004)/.011)*sat(-b*30)))
    iris=ramp((.018-b)/.065,[37,25,37],[17,13,24],[46,21,23],[139,66,25],[249,144,39])
    iris=mix(iris,[18,12,26],ink(disc(a+.003,b-.006,.028,.039),.004)*.8)
    iris=add(iris,g((eye+.009)/.004)*sat(-b*26),[40,37,13])
    iris=add(iris,g((b-.032)/.012),[40,40,52])
    iris=mix(iris,[33,16,25],ink(-eye-.005,.0018))
    c=mix(c,iris,ink(eye,.0016)*front)
    dx=(x-np.sign(x)*.101)+.009
    c=mix(c,[255,255,255],ink(disc(dx,b-.022,.0134,.0152),.0014)*front)
    c=mix(c,[255,227,183],ink(disc(dx-.021,b+.022,.0054,.0054),.001)*front)
    # lifted brows with a slight asymmetry
    h=(X-.064)/.073
    brow=1.297+.027*h+.004*sin(h*pi)+.005*(x>0)
    bw=.011*sat(1-((h-.47)/.54)**2)**.6
    d=mx((abs(z-brow)-bw),mx(-h,h-1)*.073)
    c=dark(c,.17*g((d-.003)/.004)*front)
    c=mix(c,ramp((z-brow)*45+.55,[21,13,30],[28,27,61],[69,72,112]),ink(d,.002)*front)
    if tag=='bill':
     bill=mx(disc(x,z-1.202,.074,.048),y+.048-.002*sat(X/.06))
     t=.52+.37*nz+.15*(z-1.201)*22
     gold=ramp(t,[206,91,7],[250,125,4],[255,166,5],[255,206,12],[255,237,89])
     smile=z-1.192-.027*(X/.07)**2
     gold=dark(gold,.25*g((smile+.003)/.007))
     stroke=mn(abs(smile)-.0039,disc(X-.064,smile,.005,.006))
     gold=mix(gold,[97,32,8],ink(stroke,.0016))
     gold=add(gold,g((smile-.007)/.003),[6,34,33])
     gold=add(gold,g((x+.019)/.019)*g((z-1.222)/.006),[19,26,101])
     c=mix(c,gold,ink(bill,.002))
  c=dark(c,(.69-.28*smooth(u/3) if tag=="wing" else .69)*ao)
  c=add(c,sat(-nz)*.49*(1-ao),[27,17,30])
  if tag=="wing":
   c=add(c,sat((u-3)/5),[16,21,34])
   c=add(c,(sat(-ny*.68+nz*.75)**6+hot**7)*smooth((u+.1)/3.6),[24,26,43])
 elif tag in ['scarf','tail']:
  t=light+.06*sin(34*x+17*y+11*z)
  if tag=='scarf':
   # rolled edges of the wool, tight pinch under the knot
   a=np.arctan2(x,.23-y)
   fold=z-(1.018+.019*sin(2*a+.77)-.009*cos(a-.34)-.012*cos(3*a+.8))
   t+=.22*g((fold+.021)/.019)-.25*g(fold/.012)+.17*g((fold-.028)/.019)
  else:
   t+=.1*sin(v*4+u*.58)+.11*g((v-.6)/.2)
  c=ramp(t,[104,13,35],[162,16,34],[218,34,38],[249,58,41],[255,91,58])
  c=add(c,hot**5+key**8,[31,37,22])
  if tag=='tail':
   band=mx(mn(abs(u+1.07)-.19,abs(u+1.71)-.225),(.29-X)*10)
   c=mix(c,ramp(t,[168,72,27],[255,163,66],[255,223,136],[255,251,217]),ink(band,.065))
   c=dark(c,.21*g((u+.39)/.082))
  c=add(c,brush+.4*grain,[12,8,7])
  c=dark(c,.79*ao)
 else:
  c=coach(tag,x,y,z,X,nx,ny,nz,ao,light,key,hot,grain,brush)
 return c
def badge(x,z,sc=1):
 x=abs(x/sc);z=z/sc
 d=poly(x,z,[(-.08,.119),(.006,.119),(.025,.066),(.065,.007),(.039,-.041),(.029,-.077),(-.08,-.077)])
 d=mx(d,.005-x-sat(-z*100)*.08)
 d=mx(d,.015-np.hypot(x,z-.007))
 d=mn(d,box(x,z+.097,.045,.012,.005))
 for i in range(3):
  h=.014-i*.035;w=.246-.046*i
  a=.082-i*.011
  d=mn(d,poly(x,z,[(a,h),(w,h),(w-.013,h-.017),(w-.032,h-.026),(a-.007,h-.026)]))
 return d*sc
def gild(c,d,x,y,sc=1):
 c=dark(c,.46*ink(d-.006*sc,.004*sc)+.17*g(d/(.013*sc)))
 gold=ramp(.6+.23*sin(29*y)+.09*cos(x*56)+.1*sin(22*x+73*y),[136,52,15],[231,117,10],[255,181,10],[255,218,65],[255,248,187])
 gold=add(gold,g((d+.004*sc)/(.003*sc)),[25,37,93])
 return mix(c,gold,ink(d,.0022))
def coach(tag,x,y,z,X,nx,ny,nz,ao,light,key,hot,grain,brush):
 if tag=='cork':
  cx=np.where(y<-.903,x,.175*np.arctan2(x,z-.557))
  cy=np.where(y<-.903,z,y)
  n=noise(cx*43,cy*42)
  b=noise(cx*113,cy*107)
  t=.54+.37*nz-.09*nx+.15*(n-.5)+.13*(b-.5)+.055*grain-.19*sat((y+.9)*4)
  c=ramp(t,[104,44,18],[159,74,26],[212,123,49],[248,168,71],[255,210,122])
  # tiny pitted flecks with raised lower edges
  for scale in [39,69]:
   u=(cx+cy*.12)*scale;v=cy*scale*1.32
   a=np.floor(u);b=np.floor(v)
   rx=.037+.165*noise(a,b);ry=rx*(.79+.41*noise(a+5,b))
   dx=u-a-.26-.48*noise(a+47,b);dy=v-b-.27-.46*noise(a,b+13)
   d=disc(dx,dy,rx,ry)
   c=add(c,g((d-.038)/.061)*sat(-dy*15),[32,37,19])
   c=dark(c,.34*ink(d,.054))
  c=add(c,g((np.hypot(x,z-.557)-.167)/.006)*smooth((-y-.9)*70),[39,44,37])
  c=add(c,grain,[17,14,11])
  return dark(c,.88*ao)
 if tag=='base':
  h=(z-.23)/.108
  steel=ramp(h,[64,53,69],[141,147,172],[245,237,210],[167,163,174],[106,111,137],[168,181,202],[250,251,255],[255,255,255],[124,129,168])
  steel=add(steel,g((h-.288)/.036),[74,68,45])
  steel=add(steel,g((X-.465)/.024)+g((X-.318)/.028)*.39+g((nx+.45)*6)*.5,[68,63,56])
  for dy in [-1,1]:
   a=disc(X-.387,z-.285,.022,.022)
   c=ramp((z-.262)/.044,[72,70,91],[195,196,215],[255,243,228],[255,255,255],[126,138,172])
   m=smooth((y*dy-.82)*40)
   steel=mix(steel,[48,39,67],m*ink(a-.004,.004))
   steel=mix(steel,c,m*ink(a,.002))
  rail=ramp(h,[14,12,22],[39,38,57],[27,30,48],[57,60,82],[85,93,119],[34,33,58])
  a=abs(y)-.695
  c=mix(rail,steel,ink(-a,.003))
  c=dark(c,.82*ao)
  return c
 if tag=='wheel' or tag=='tub':
  c=ramp(light,[12,11,26],[26,24,38],[38,36,54],[67,64,76],[129,116,103])
  if tag=='wheel':
   c=add(c,(key**11+hot**11),[52,52,55])
   c=mix(c,[243,163,34],ink(box(x,z-.944,.016,.024,.006))*(y<-.245))
  return dark(c,.87*ao)
 # enamelled blue bottle with luminous internal reflected bands
 side=smooth((X-.38)/.1)*smooth((y+.54)/.12)
 bottom=z-.36
 t=.37+.28*nz+.15*(z-.55)*3+.08*cos(6*y)-.05*nx
 if tag in ['seat','neck']:
  t=.26+.62*light
 c=ramp(t,[11,11,43],[13,25,96],[24,50,162],[37,77,224],[70,119,255])
 c=add(c,noise(x*36+z*20,y*53+z*27)-.5,[3,6,11])
 c=add(c,key**8+.75*hot**10,[61,86,71])
 if tag=='glass':
  # roll at shoulders and foot
  q=mx(side,sat((abs(ny)-.2)*2.4))
  c=add(c,g((z-.426)/.021)*q,[21,28,96])
  c=add(c,g((z-.401)/.009)*q,[64,62,137])
  c=add(c,g((z-.68)/.021)*q,[16,43,90])
  c=add(c,g((z-.699)/.006)*q,[104,143,132])
  c=add(c,g((X-.442)/.012)*smooth((z-.68)*22),[32,68,88])
  ends=g((y-.591)/.022)+g((y+.474)/.022)
  c=add(c,ends*sat(abs(nx)*1.9),[50,76,101])
  c=add(c,g((X-.405)/.014)*sat(abs(ny)*1.8),[27,50,88])
  c=add(c,(g((X-.432)/.052)+.34)*ends*g((z-.678)/.027),[145,198,165])
  c=add(c,g((z-.659)/.005)*g((X-.435)/.014),[112,142,102])
  c=add(c,g((z-.709)/.008)*g((X-.437)/.027)*(ends+.5),[103,118,98])
  # coachwork double rule
  d=box(x,z-.533,.373,.129,.053)
  border=mn(abs(d)-.006,abs(d+.024)-.0035)
  border=mx(border,.414-z)
  border=mx(border,.578-y)
  # rear medallion, gold wings in relief
  emblem=badge(x,z-.542)
  drop=badge(x,z-.533)
  c=dark(c,.6*ink(drop-.009,.004)*(y>.573))
  border=mx(border,.024-emblem)
  border=mn(border,mx(.575-y,emblem))
  # gold line sweeps up from a kick at the front
  path=.634-.215/(1+exp((y+.336)*43))
  d=z-path
  k=np.hypot(1,2.1*g((y+.336)/.043))
  stripe=mn(abs(d/k)-.0068,abs((d+.028)/k)-.0035)
  stripe=mx(stripe,mx(.451-X,mx(y-.526,-.436-y)))
  stripe+=.005*smooth((y-.37)*7)
  border=mn(border,stripe)
  bar=box(x,z-.534,.375,.128,.048)
  border=mn(border,mx(mn(abs(bar)-.006,abs(bar+.024)-.0035),mx(y+.48,.195-X)))
  c=gild(c,border,x+y,z)
  # parchment with registration corners under the column
  card=box(x,y+.253,.294,.151,.038)
  card=mx(card,(.703-z)*10)
  c=dark(c,.63*ink(card-.011,.006))
  paper=ramp(.74-.22*y+.1*brush,[197,148,88],[255,220,154],[255,250,222])
  paper=dark(paper,.22*g(card/.006))
  fil=abs(card+.025)-.004
  fil=mn(fil,abs(disc(X-.251,abs(y+.253)-.109,.013,.013))-.003)
  paper=mix(paper,[216,131,22],ink(fil,.0026))
  c=mix(c,paper,ink(card,.002))
 elif tag=='seat':
  c=add(c,g((z-.899)/.01),[54,77,130])
  c=add(c,g((X-.30)/.012),[46,72,112])
  # stitched piping at the outer roll
  border=abs(box(x,z-.795,.29,.078,.044))-.002
  c=dark(c,.49*ink(border,.003))
  c=add(c,g((border-.007)/.004),[15,29,48])
 elif tag=='neck':
  c=add(c,g((y+.688)/.011)+.55*g((y+.63)/.006),[51,74,104])
  c=add(c,g((nx+.54)/.1)*sat(nz*3),[72,87,61])
  c=dark(c,.36*g((y+.618)/.012))
  c=mix(c,[255,186,42],ink(abs(y+.594)-.006,.002))
 c=add(c,grain+brush,[3,4,6])
 return dark(c,.91*ao)

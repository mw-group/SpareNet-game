"""Hydraulic station. Surface construction in (east, south, elevation), metres.
Each patch is an exposed skin. Joined edges are stitched before baking."""
import math,random,json,collections
from math import sin,cos,pi,sqrt,ceil,floor,dist
import numpy as np
plan=json.load(open("refs/plan.json"))
mats=['cast','wall','tile','metal','rock','sand','asphalt','trim','steel','service']
C,W,F,M,R,S,A,T=range(8)
# horizontal trim bands. Suffix V runs the trim vertically.
H,Y,B,G,N,L,D,I=range(8,16)
def vert(m): return m+8
rooms={}
base=.394
def start(name):
 global geo
 geo=rooms[name]=[]
def seq(a,b,step):
 n=max(1,ceil(abs(b-a)/step-1e-5))
 return [a+(b-a)*i/n for i in range(n+1)]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def one(a):return mul(a,1/sqrt(dot(a,a)))
def norm(ax,sign):return tuple(sign if i==ax else 0 for i in range(3))
def face(p,uv,m,n,tag=''):
 if dot(cross(sub(p[1],p[0]),sub(p[-1],p[0])),n)<0:p=p[::-1];uv=uv[::-1]
 geo.append((p,uv,m,tag))
def patch(fun,u,v,n,m,step=base,tag='',uv=None,ss=None):
 if u[1]-u[0]<.0001 or v[1]-v[0]<.0001:return
 us=seq(*u,step);vs=seq(*v,ss or step)
 def mapping(s,t):
  if uv:return uv(s,t)
  if m==FE:return (s*.25,t*.25)
  if m>=GOLD:return stock(m,s,(t-v[0])/(v[1]-v[0]))
  if m<8:return (s*.25,t*.25)
  k=(m-8)%8
  if m>=16:s,t,lo,hi=t,s,*u
  else:lo,hi=v
  scale=4
  if k in (4,5):scale=(hi-lo)*8.
  if k==0:scale=max(1.6,min(4,(hi-lo)*8))
  return (s/scale,1-(k+1)/8+(.072+.856*(t-lo)/(hi-lo))/8)
 grid=[[(fun(x,y),mapping(x,y)) for x in us] for y in vs]
 for row,r in zip(grid,grid[1:]):
  for a,b,c,d in zip(row,row[1:],r[1:],r):
   p,tex=zip(a,b,c,d)
   face(p,tex,m,n,tag)
def xy(x0,x1,z0,z1,h,m=F,sign=1,**kw):
 patch(lambda x,z:(x,z,h),(x0,x1),(z0,z1),(0,0,sign),m,**kw)
def wall(ax,k,a,b,l,r,sign,m=W,**kw):
 if m==L:
  if b>a and r>l:glazing(ax,k,a,b,l,r,sign,kw.get('tag',''))
  return
 if m==G and b-a>.25 and r-l>.21:
  louvres(ax,k,a,b,l,r,sign,kw.get('tag',''))
  return
 patch(lambda u,v:(k,u,v) if ax==0 else (u,k,v),(a,b),(l,r),norm(ax,sign),m,**kw)
def xw(x,*args,**kw):wall(0,x,*args,**kw)
def zw(z,*args,**kw):wall(1,z,*args,**kw)
def strip(p,q,r,s,n,m,step=base,tag=''):
 w=dist(p,q);h=dist(p,s)
 patch(lambda u,v:mix(mix(p,q,u/w),mix(s,r,u/w),v/h),(0,w),(0,h),n,m,step,tag)
def floors(x0,x1,z0,z1,holes,m,step=base):
 xs=sorted({x0,x1,*[x for a,b,c,d in holes for x in (a,b)]})
 for a,b in zip(xs,xs[1:]):
  z=z0
  for c,d in sorted((c,d) for u,v,c,d in holes if a>=u and b<=v):
   xy(a,b,z,c,0,m,step=step)
   z=d
  xy(a,b,z,z1,0,m,step=step)
def bands(ax,k,a,b,l,r,sign,design,step=base,tag=''):
 for top,m in design:
  wall(ax,k,a,b,l,min(top,r),sign,m,step=step,tag=tag)
  l=max(l,top)
  if l>=r:break
def bay(ax,k,a,b,l,r,sign,design,posts=(),pm=vert(B),width=.24,step=base,tag=''):
 # Inset wall, projecting chamfered posts within 28 mm of collision surface
 last=a
 for x in posts:
  left=x-width/2;right=x+width/2
  bands(ax,k,last,left,l,r,sign,design,step,tag)
  def pos(s,t):return (k+sign*min(.028,.7*(s-left),.7*(right-s),t-l,r-t),s,t) if ax==0 else (s,k+sign*min(.028,.7*(s-left),.7*(right-s),t-l,r-t),t)
  for i,j,m in [(left,left+.04,M),(left+.04,right-.04,pm),(right-.04,right,M)]:
   cuts=[l]+[h for h,mm in design if l<h<r]+[r]
   for bot,top in zip(cuts,cuts[1:]):
    patch(pos,(i,j),(bot,top),norm(ax,sign),m,.388,"pier",uv=lambda u,v:stock(m,v,(u-left)/width) if m>=8 else (u/4,v/4))
  last=right
 bands(ax,k,last,b,l,r,sign,design,step,tag)
def road(ax,k,a,b,l,r,sign,m=C,posts=()):
 bay(ax,k,a,b,l,r,sign,[(.28,M),(1.06,W),(1.28,I),(3.66,m),(3.91,D),(r,C)],posts)
def portal(ax,k,t,a,b,h):
 # passage faces meet neighbouring room wall skins at k/t
 for x,d in [(a,1),(b,-1)]:
  for c,e,m in [(k,k+.16,vert(B)),(k+.16,t-.16,C),(t-.16,t,vert(B))]:
   wall(1-ax,x,c,e,0,h,d,m)
 xy(*((k,t,a,b) if ax==0 else (a,b,k,t)),h,M,-1)
def frame(ax,k,s,a,b,lo,hi,outer=.24):
 for i in (a-outer,b):
  def pos(x,y):return (k,x,y) if ax==0 else (x,k,y)
  framed(pos,norm(ax,s),(i,i+outer),(lo,hi),[(.038,.027,FE)],vert(H),'jamb')
 framed(pos,norm(ax,s),(a-outer,b+outer),(hi,hi+.27),[(.038,.026,FE)],B,'jamb')
exec(compile(open('ironwork.py').read(),'ironwork.py','exec'))
def ramp(ax,a,b,l,r,h0,h1):
 # along axis a->b. width l:r. traction bars cut into ramp
 def pos(t,u):return (t,u,h0+(t-a)*(h1-h0)/(b-a)) if ax==0 else (u,t,h0+(t-a)*(h1-h0)/(b-a))
 edge=r-(.35 if h1==3 else .34)
 spans=[(l,l+.22,G),(l+.22,l+.34,Y),(l+.34,edge,F),(edge,r-.22,Y),(r-.22,r,G)]
 for i,j,m in spans:
  if m==F:
   steps=seq(a,b,.43)
   for u,v in zip(steps,steps[1:]):
    patch(pos,(u,v-.116),(i,j),(0,0,1),F,uv=lambda t,w:(t*1.118*.25,w*.25))
    drawbridge(i,j,(0,0,1),pos,[(v-.116,v,TREAD)],m)
  else:patch(pos,(a,b),(i,j),(0,0,1),m,.425)
def throat():
 start('tunnel')
 ramp(1,10,15,-27,-23,0,-2.5)
 ramp(0,-21,-16,15,20,-2.5,0)
 xy(-27,-21,15,15.32,-2.5,G)
 xy(-27,-21.3,15.32,20,-2.5)
 xy(-21.3,-21,15.32,20,-2.5,vert(G))
 xy(-16,-14,15,17.8,0)
 # service tunnel chase. Maintain stripe datum through change in level
 def side(ax,k,a,b,h0,h1,ceilH,s,cat=0):
  def surf(u,v):
   h=h0+(h1-h0)*(u-a)/(b-a)
   return (k,u,h+v) if ax==0 else (u,k,h+v)
  race=(ax==1 and k==20)
  for bot,top,m in ([(0,.24,M),(.24,.76,W)] if race else [(0,.24,M),(.24,1.05,W),(1.05,1.21,I)]):
   patch(surf,(a,b),(bot,top),norm(ax,s),m,.392,uv=(lambda u,v:(u/4,surf(u,v)[2]/4)) if m==W else None)
  datum=1.88 if race else 1.21
  def upper(u,v):
   y=h0+(h1-h0)*(u-a)/(b-a)+datum
   y=y+(ceilH-y)*v
   return (k,u,y) if ax==0 else (u,k,y)
  patch(upper,(a,b),(0,1),norm(ax,s),W,.394,ss=1/ceil((ceilH-min(h0,h1)-datum)/.395),uv=lambda u,v:(u/4,upper(u,v)[2]/4))
 for x,s in [(-27,1),(-23,-1)]:
  side(0,x,10,13,0,-1.5,2.75,s)
  side(0,x,13,15,-1.5,-2.5,1.35,s)
 for ax,k,a,b,s in [(0,-27,15,20,1),(1,20,-27,-21,-1),(1,15,-23,-21,1)]:
  side(ax,k,a,b,-2.5,-2.5,.75,s)
 for z,s in [(15,1),(20,-1)]:
  side(1,z,-21,-19,-2.5,-1.5,1.35,s)
  side(1,z,-19,-16,-1.5,0,2.75,s)
 side(1,15,-16,-14,0,0,2.75,1)
 side(1,17.8,-16,-14,0,0,2.75,-1)
 side(0,-16,17.8,20,0,0,2.75,-1)
 raceway()
 # tunnel soffits with channel girders
 for a,b,c,d,h,ax in [(-27,-23,10,13,2.75,0),(-27,-23,13,15,1.35,0),(-27,-21,15,20,.75,1),(-21,-19,15,20,1.35,1),(-19,-16,15,20,2.75,1),(-16,-14,15,17.8,2.75,1)]:
  ceiling(a,b,c,d,h,ax)
 for ax,k,a,b,l,r,s in [(1,13,-27,-23,1.35,2.75,-1),(1,15,-27,-23,.75,1.35,-1),(0,-21,15,20,.75,1.35,1),(0,-19,15,20,1.35,2.75,1)]:
  bands(ax,k,a,b,l,r,s,[(l+.19,H),(r,C)])
 # exposed east edge of the bedrock plug against the turbine hall
 for a,b,l in [(10,15,0),(15,17.8,2.75),(17.8,20,0),(20,22,0)]:
  # end of roof over doorway is lower, faced with a lintel
  if a==15:bands(0,-14,a,b,l,3.2,1,[(3.06,H),(3.32,B),(4,C)])
  else:bands(0,-14,a,b,l,3.2 if a==17.8 else 4,1,[(.26,M),(1.1,W),(1.29,I),(3.32,W),(4,C)])
roundel=rotor
def portwall(ax,k,a,b,h,s,style=0):
 mid=(a+b)*.5;y=h*.5;size=min(b-a,h)*.414
 for i,j in [(a,mid-size),(mid+size,b)]:
  wall(ax,k,i,j,0,h,s,vert(B))
 for i,j in [(0,y-size),(y+size,h)]:
  wall(ax,k,mid-size,mid+size,i,j,s,M)
 roundel(ax,k,s,mid,y,size,style)
def casing():
 # Fixed concrete generator foundation with sectional red sheet cladding
 a,b=-.65,5.6
 for k,s in [(a,-1),(b,1)]:portwall(0,k,18.6,22,3.45,s,1)
 # bolted straps and ventilation built into the housing
 divs=[a,a+.24,.89,1.1,3.84,4.05,b-.24,b]
 for j,(l,r) in enumerate(zip(divs,divs[1:])):
  if j%2:
   profile=[(.31,C),(.46,B),(1.05,W),(1.21,D),(2.38,W),(2.76,G),(3.19,W),(3.45,D)]
   if j==3:
    bands(1,18.6,l,r,0,.46,-1,profile)
    bands(1,18.6,l,r,2.38,3.45,-1,profile)
    for i,k in ((l,1.51),(3.43,r)):bands(1,18.6,i,k,.46,2.38,-1,profile)
    roundel(1,18.6,-1,2.47,1.42,.96,0)
   else:bands(1,18.6,l,r,0,3.45,-1,profile)
   xy(l,r,18.6,22,3.45,W)
  else:
   zw(18.6,l,r,0,3.45,-1,vert(B if j in (0,6) else D))
   xy(l,r,18.6,22,3.45,vert(B))
def turbine():
 start('turbine')
 holes=[(-11,-5,10,12.8),(-12.5,-10.5,20,22),(-8.8,-8.4,17.9,20.2),(-2.6,-2.2,17.9,20.2),(-6.95,-4.05,21,22),(-7.05,-4.55,14.6,16.1),(-.65,5.6,18.6,22)]
 floors(-14,7,10,22,holes,F)
 # north bridge landing
 ramp(0,-11,-5,10,12.8,0,3)
 for a,b in zip(seq(-11,-5,.75),seq(-11,-5,.75)[1:]):
  p=[(a,12.8,0),(b,12.8,0),(b,12.8,(b+11)*.5)]
  if a>-11:p.append((a,12.8,(a+11)*.5))
  face(p,[(x*.25,h*.25) for x,z,h in p],C,(0,1,0))
 xw(-5,10,12.8,0,2.6,1,C)
 xy(-5,7,10,12.8,2.6,M,-1)
 xy(-5,7,10,12.45,3,F)
 bands(1,12.8,-5,7,2.6,3,1,[(2.82,B),(3,Y)])
 rail=[(-5,-2.2),(.4,3.2),(5.9,7)]
 for a,b in rail:
  for z,s in [(12.45,-1),(12.8,1)]:
   for l,r,m in [(3,3.18,B),(3.83,4,Y)]:zw(z,a,b,l,r,s,m)
   framed(lambda u,v:(u,z,v),(0,s,0),(a,b),(3.18,3.83),[(.046,.026,FE),(.102,.026,INDIGO),(.144,-.025,TYRE)],M,'pressed')
  xy(a,b,12.45,12.8,4,Y)
  for x,s in [(a,-1),(b,1)]:
   if x!=7:xw(x,12.45,12.8,3,4,s,vert(B))
 for a,b in [(-2.2,.4),(3.2,5.9)]:xy(a,b,12.45,12.8,3,H)
 # rear wall, shaped around the control cage, cable riser and casing
 design=[(.24,M),(1.1,W),(1.29,I),(5.66,W),(5.9,B),(6.93,L),(7.4,M)]
 for a,b,l,r in [(-14,-12.5,0,5.5),(-10.5,-8.4,0,5.5),(-8.4,-6.95,0,3),(-6.95,-4.05,2.8,3),(-4.05,-2.6,0,3),(-8.4,-2.6,3.4,5.5),(-2.6,-.65,0,5.5),(-.65,5.6,3.45,5.5),(5.6,7,0,5.5),(-12.5,-10.5,5.2,5.5)]:
  if a==-.65 or (a==-8.4 and l==3.4):
   bay(1,22,a,b,l,r,-1,design,[.78,3.73] if a==-.65 else [-7.85,-4.08],width=.36)
  elif a==-10.5:
   bands(1,22,a,b,l,2.02,-1,design)
   gang(lambda u,t:(u,22,t),(0,-1,0),(a,b),[(2.34,.26,PRIMER,.236,18),(2.72,.14,GOLD,.17,12)],[-10.06,-8.86],W,2.02,3.1)
   bands(1,22,a,b,3.1,r,-1,design)
  else:bands(1,22,a,b,l,r,-1,design)
 for a,b in [(-14,-13.8),(6.9,7)]:
  bands(1,22,a,b,5.5,6.2,-1,design)
 gang(lambda u,t:(u,22,t),(0,-1,0),(-12.85,5.95),[(5.69,.17,PRIMER,.196,14),(5.99,.128,FE,.177,12)],[-12.37,-10.14,-7.66,-5.47,-2.43,.45,3.71,5.36],W,5.5,6.2)
 bands(1,22,-14,7,6.2,7.4,-1,design)
 xw(-14,15,20,3.2,4,1,C)
 # high closure above portal rooms
 for k,l,s in [(-14,4,1),(7,5,-1)]:
  if k==-14:
   gang(lambda u,t:(-14,u,t),(1,0,0),(10,22),[(4.25,.15,INDIGO,.165,14),(4.57,.206,PRIMER,.19,16),(4.89,.11,GOLD,.165,10)],[10.58,13.78,16.63,19.31,21.4],W,4,5.12)
   l=5.12
  bands(0,k,10,22,l,7.4,s,[(5.32,D),(5.7,M),(6.93,L),(7.4,B)])
 for a,b,l in [(-14,-13.8,6),(-13.8,-13,6.2),(-13,7,7.1)]:zw(10,a,b,l,7.4,1,B)
 # roof with transverse truss chords, and crane rails in the two long sockets
 prev=-14
 for x in [-11.5,-7.7,-3.9,-.1,3.7,7]:
  xy(prev,x-.25,10,22,7.4,M,-1,step=.53,tag='roof')
  if x!=7:truss(x-.25,x)
  else:xy(x-.25,x,10,22,7.4,vert(B),-1,step=.53,tag='roof')
  prev=x
 for a,b in [(-13.8,-12.85),(5.95,6.9)]:
  xy(a,b,10,22,5.5,B,-1,step=.53)
  xy(a,b,10,22,6.2,M,step=.53)
  for k,s in [(a,-1),(b,1)]:
   bands(0,k,10,22,5.5,6.2,s,[(5.68,Y),(6.01,M),(6.2,B)],step=.53)
  if a>0:zw(10,a,6.2,5.5,5.65,-1,M)
 # high switch tower and center column
 for a,b,c,d,h in [(-12.5,-10.5,20,22,5.2),(-7.05,-4.55,14.6,16.1,3.75)]:
  xy(a,b,c,d,h,M)
  for k,s in [(a,-1),(b,1)]:
   bands(0,k,c,d,0,h,s,[(.25,C),(1.07,M),(1.26,Y),(2.82,M),(3.23,G),(h,B)])
  for k,s in [(c,-1),(d,1)]:
   if k==22:continue
   zw(k,a,a+.22,0,h,s,vert(B))
   zw(k,b-.22,b,0,h,s,vert(B))
   for bottom,top in [(0,.61),(2.81,h)]:bands(1,k,a+.22,b-.22,bottom,top,s,[(.24,B),(.61,G),(2.81,M),(3.12,Y),(3.5,G),(h,M)])
   for p,q in [(a+.22,(a+b)*.5),((a+b)*.5,b-.22)]:
    framed(lambda u,v:(u,k,v),(0,s,0),(p,q),(.61,2.81),[(.04,.024,FE),(.089,.024,INDIGO),(.134,-.023,TYRE)],M,'pressed')
 # guarded bay B
 for a,b in [(-8.8,-8.4),(-2.6,-2.2)]:
  for z,s in [(17.9,-1),(20.2,1)]:
   bands(1,z,a,b,0,3.4,s,[(.21,B),(2.49,vert(B)),(2.77,Y),(3.4,vert(B))])
  for k,s in [(a,-1),(b,1)]:
   h=3 if k in (-8.4,-2.6) else 3.4
   for l,r,m in [(17.9,18.13,vert(B)),(18.13,19.97,N),(19.97,20.2,vert(B))]:
    if m==N:
     for bot,top in [(0,1.13),(2.52,h)]:bands(0,k,l,r,bot,top,s,[(.21,B),(.94,M),(1.13,B),(2.52,N),(2.77,Y),(h,B)])
     cage_panel(k,l,r,s)
    else:xw(k,l,r,0,h,s,m)
  xy(a,b,17.9,20.2,3.4,vert(B))
 for a,b in [(-8.4,-6.5),(-6.5,-4.5),(-4.5,-2.6)]:
  framed(lambda u,t:(u,t,3),(0,0,-1),(a,b),(17.9,22),[(.058,.024,FE),(.122,.024,INDIGO),(.184,-.024,TYRE)],M,'canopy')
 xy(-8.4,-2.6,17.9,22,3.4,M)
 for l,r,m in [(3,3.063,FE),(3.063,3.323,B),(3.323,3.4,FE)]:zw(17.9,-8.4,-2.6,l,r,-1,m)
 for k,s in [(-8.4,-1),(-2.6,1)]:xw(k,20.2,22,3,3.4,s,B)
 for k,s in [(-6.95,-1),(-4.05,1)]:xw(k,21,22,0,2.8,s,M)
 xy(-6.95,-4.05,21,22,2.8,M)
 portwall(1,21,-6.95,-4.05,2.8,-1,1)
 casing()
def cliff(x,a,b,h,top,s,seed):
 # layered facets with broken benches and independent vertical fault lines
 rand=random.Random(seed)
 slots=sorted({p[1] for row in geo for p in row[0] if abs(p[0]-x)<.0001 and abs(p[2]-h)<.0001})
 cols=seq(a,b,.237)
 for j,z in enumerate(cols):
  if 0<j<len(cols)-1 and slots:
   t=min(slots,key=lambda v:abs(v-z))
   if abs(t-z)<.032:cols[j]=t
 belts=[(0,0),(.11,.11),(.18,.027),(.31,.06),(.325,.34),(.365,.18),(.39,.12),(.43,.19),(.58,.06),(.596,.34),(.632,.21),(.663,.12),(.745,.09),(.76,.14),(.84,.28),(1,.32)]
 grid=[]
 for j,z in enumerate(cols):
  offset=rand.uniform(-.05,.05)
  peak=rand.uniform(.0,.017)
  if j in [0,len(cols)-1]:peak=offset=0
  else:offset+=.09*sin(z*1.52)+.068*sin(z*2.13)
  row=[]
  for i,(t,v) in enumerate(belts):
   f=sin(pi*t)
   d=z+rand.uniform(-.042,.042)*f if j not in (0,len(cols)-1) else z
   y=h+t*(top-h)+offset*f+peak*t+rand.uniform(-.003,.003)*f
   wd=rand.uniform(-.055,.055)*f + v*(.4+1.5*abs(sin(z*.57)))+offset*f*2
   wd=.028*math.tanh(15*(wd-.133)) if i else 0.
   if i in (4,10):wd*=.29
   if t==1:wd=-.018
   if j in [0,len(cols)-1]:wd=0
   row.append((x-s*wd,d,y))
   if i in (4,10):
    # narrow horizontal root with a cantilever on two broken bedding planes
    skin=abs(sin(d*1.83+.44*i))**.49
    block=(.37+.48*sin(d*.86+i)+.13*cos(4*d)+rand.random()*.19)*skin
    extra=.085+max(0,block)*.56
    if j==0 or j==len(cols)-1:extra=.096
    root=row[-1]
    for e,t2 in [(.55,-.043),(1,-.013),(.93,.071+.16*extra),(.31,.064),(.0,.044)]:
     row.append((root[0]+s*e*extra,d,y+t2))

  grid.append(row)
 for row,side in [(grid[0],-1),(grid[-1],1)]:
  for j in (4,15):
   lip=row[j:j+6]
   for i in (0,1,2,4):
    p=[lip[3],lip[i],lip[(i+1)%6]] if i!=2 else [lip[3],lip[4],lip[0]]
    if i==4:p=[lip[4],lip[5],lip[0]]
    face(p,[(x/4,y/4) for x,z,y in p],R,(0,side,0),'shelf')
 for u,v in zip(grid,grid[1:]):
  for j in range(len(u)-1):
   p=[u[j],v[j],v[j+1],u[j+1]]
   if j in [4,5,6,7,8,15,16,17,18,19]:
    slot=(j-4 if j<10 else j-15)
    face(p,[(z*.25,(y+.19*sin(z*.62)+s*(x-xx)*(-1 if slot<2 else 1))*.25) for xx,z,y in p],R,(s if slot==2 else 0,0,-1 if slot<2 else 1 if slot>2 else 0),'shelf')
   else:face(p,[((z+.12*sin(y+z*.7))*.25,(y+.1*sin(z*1.4)+.1*cos(z*.73))*.25) for _,z,y in p],R,(s,0,0))
def dock():
 start('dock')
 # vehicle apron, track across load bays and longitudinal catch drains
 xy(7,8,16.25,19,0,M)
 for a,b,c,d in [(8,10.6,10,22),(10.6,13.6,10,15.35),(13.6,18,10,22),(18,21.7,17,22),(21.7,27.6,10,22),(27.6,30,10,15.5)]:
  for l,r,m in [(10,17.31,A),(17.31,17.61,G),(17.61,18.13,C),(18.13,18.27,Y),(18.27,21,A),(21,21.15,Y),(21.15,22,C)]:
   xy(a,b,max(c,l),min(r,d),0,m)
 # jambs of main access to the machine room
 portal(0,7,8,16.25,19,3.3)
 for k,s in [(7,-1),(8,1)]:
  frame(0,k,s,16.25,19,0,3.3)
  left=[(10,16.01,0,5)] if k==8 else [(10,12.8,0,2.6),(10,12.45,3,5),(12.45,12.8,4,5),(12.8,16.01,0,5)]
  for a,b,l,r in left+[(16.01,19.24,3.57,5),(19.24,22,0,5)]:
   bands(0,k,a,b,l,r,s,[(.3,M),(1.08,W),(1.29,I),(3.94,W),(4.72,L),(5,B)])
 # exposed building returns
 house=[(.34,C),(1.35,W),(1.57,I),(2.45,W),(2.67,B),(3.52,L),(3.78,B),(4.08,W),(4.35,C)]
 for k,s in [(10.6,-1),(13.6,1)]:bay(0,k,15.35,22,0,4.35,s,house,[15.56,18.2,21.75],width=.32)
 bay(1,15.35,10.6,13.6,0,4.35,-1,house,[10.82,13.38],width=.32)
 xy(10.6,13.6,15.35,22,4.35,C,step=.53)
 booth()
 # projected hangar pier
 for k,s in [(18,-1),(21.7,1)]:
  for low,high in [(0,2.48),(3.62,5)]:
   bay(0,k,10,17,low,high,s,[(.25,C),(1.08,W),(1.33,I),(3.7,W),(4,B),(4.75,G),(5,C)],[10.3,13.5,16.7],width=.39)
  gang(lambda u,t:(k,u,t),(s,0,0),(10,17),[(2.73,.123,BRASS,.146,10),(3.01,.179,INDIGO,.185,14),(3.35,.211,PRIMER,.191,16)],[10.71,12.02,13.5,15.13,16.29],W,2.48,3.62)
 bay(1,17,18,21.7,0,5,1,[(.32,B),(1.4,M),(1.62,Y),(3.14,M),(3.51,G),(4.03,B),(5,C)],[18.32,21.38],width=.41,pm=vert(H))
 xy(18,21.7,10,17,5,C,step=.53)
 # retaining wall up against cliff, raised loading block
 road(0,27.6,15.5,22,0,4,-1,C,[16.1,20.75])
 road(1,15.5,27.6,30,0,4,-1,C)
 xy(27.6,30,15.5,22,4,C,step=.53)
 road(0,30,10,15.5,0,5,-1,C,[12,15])
 xw(30,15.5,22,4,5,-1,C)
 cliff(30,10,23,5,9.3,-1,46)
 # inset dispatch bays along south. shutters will be separately placed
 for a,b,l in [(8,10.6,0),(10.6,13.6,4.35),(27.6,30,4)]:
  bands(1,22,a,b,l,5,-1,[(.25,M),(1.1,W),(1.33,I),(3.77,C),(4,B),(4.77,L),(5,C)])
 for a,b in [(13.6,18.25),(18.25,22.95),(22.95,27.6)]:
  for l,r in [(a,a+.25),(b-.25,b)]:
   bands(1,22,l,r,0,5,-1,[(.32,M),(2.16,vert(H)),(3.65,vert(B)),(5,C)])
  bands(1,22,a+.25,b-.25,0,.23,-1,[(.23,B)])
  zw(22,a+.25,b-.25,3.22,3.38,-1,B)
  framed(lambda u,t:(u,22,t),(0,-1,0),(a+.25,b-.25),(.23,3.22),[(.044,.027,FE),(.132,.027,INDIGO),(.175,-.024,TYRE)],M,'shutter')
  awning(a+.25,b-.25)
  bands(1,22,a+.25,b-.25,3.432,5,-1,[(3.63,B),(3.92,W),(4.72,L),(5,C)])
 xy(7,30,22,23,5,C,step=.53)
 # upstand to the roof of the machine hall
 xw(8,10,22,5,7.4,1,W,step=.53)
 zw(22,7,8,5,7.4,1,C)
 xw(7,22,23,5,7.4,1,W)
 zw(10,7,8,6.6,7.4,-1,C)
 xy(7,8,10,22,7.4,M,step=.53)
def awning(a,b):
 # left and right steel end plates close the swept hollow over the shutter opening
 profile=[(22,3.38),(21.62,3.22),(21.29,3.32),(21.29,3.53),(21.38,3.59),(22,3.432)]
 for (z,y),(q,h),m in zip(profile,profile[1:],[G,B,B,Y,C]):
  strip((a,z,y),(b,z,y),(b,q,h),(a,q,h),(0,y-h,q-z),m)
 for x,s in [(a,-1),(b,1)]:
  p=[(x,z,y) for z,y in profile]
  face(p,[(z/4,y/4) for x,z,y in p],M,(s,0,0))
def canal():
 start('canal')
 # Curbs and sandy bed, two thresholds
 xy(22,25.7,-9,3.6,0,S)
 xy(22,25.7,5.15,9,0,S)
 for a,b,m in [(25.7,26.19,S),(26.19,26.49,vert(G)),(26.49,29.1,F),(29.1,29.4,vert(G)),(29.4,30,S)]:
  xy(a,b,-9,9,0,m)
 xy(23,27,-10,-9,0,C)
 xy(23,25.8,9,10,0,C)
 # gate to sluice has floor in neighbour
 portal(0,21,22,-9,-6.95,3.4)
 xw(22,-9,-6.95,3.4,5,1,B)
 xw(22,-6.95,-6.63,0,5,1,vert(B))
 for a,b in [(-6.63,3.6),(5.15,9)]:
  bay(0,22,a,b,0,5,1,[(.4,C),(1.09,W),(1.33,I),(3.55,C),(3.83,D),(4,C),(4.7,G),(5,C)],[-5.8,-1.7,2.86] if a<0 else [8.57],width=.36)
 xw(22,3.6,5.15,4,5,1,C)
 # exposed west return, portions not buried in the sluice
 xw(21,-9,-6.95,3.4,5,-1,C)
 road(0,21,-6.95,3.6,0,5,-1)
 # cantilevered sluice head
 for k,s in [(3.6,-1),(5.15,1)]:
  bay(1,k,22,25.7,0,4,s,[(.29,M),(1.06,W),(1.33,I),(2.71,W),(3.5,G),(4,B)],[22.34,25.36],width=.44)
 bands(0,25.7,3.6,5.15,0,4,1,[(.35,M),(1.6,H),(3.25,M),(3.64,D),(4,C)])
 xy(22,25.7,3.6,5.15,4,C)
 for k,t,a,b,inside,outside in [(-10,-9,23,27,1,-1),(9,10,23,25.8,-1,1)]:
  portal(1,k,t,a,b,2.6)
  for z,s in ((t if k<0 else k,inside),(k if k<0 else t,outside)):
   startx=22 if s==inside else (21 if k<0 else 21.7)
   frame(1,z,s,a,b,0,2.6)
   for p,q,l in [(startx,a-.24,0),(a-.24,b+.24,2.87),(b+.24,30,0)]:
    bands(1,z,p,q,l,5,s,[(.32,M),(1.09,W),(1.31,I),(3.54,W),(3.78,D),(4.65,C),(5,B)])
  xy(21,30,k,t,5,C,step=.53)
 xy(21,22,-9,9,5,C,step=.53)
 for lo,hi,design in [(0,2.24,[(.31,M),(1.19,C),(1.43,W),(2.24,C)]),(3.68,5,[(4.02,I),(5,C)])]:
  bay(0,30,-9,9,lo,hi,-1,design,[-8.52,-4.13,.17,4.58,8.65],pm=vert(D),width=.26)
 gang(lambda u,t:(30,u,t),(-1,0,0),(-9,9),[(2.58,.34,PRIMER,.276,20),(3.09,.29,INDIGO,.263,20),(3.46,.11,BRASS,.158,10)],[-8.52,-6.46,-4.13,-2.04,.17,2.23,4.58,6.64,8.65],C,2.24,3.68)
 cliff(30,-10,10,5,8.6,-1,76)
def generate():
 rooms.clear()
 throat()
 # upper access to the service chase, visible past the headwall from neighbouring high ground
 xy(-27,-14,20,22,4,C,step=.53)
 xy(-23,-14,10,15,4,C,step=.53)
 xy(-27,-23,10,15,3.2,C,step=.53)
 xy(-27,-14,15,20,3.2,C,step=.53)
 zw(20,-27,-14,3.2,4,-1,C,step=.53)
 zw(15,-23,-14,3.2,4,1,C,step=.53)
 xw(-23,10,15,3.2,4,-1,C,step=.53)
 xw(-27,10,20,3.2,4,1,C,step=.53)

 cliff(-27,10,23,4,7.1,1,513)
 turbine()
 dock()
 canal()
 for name,parts in rooms.items():
  global geo
  geo=parts
  hardware(geo)
 return rooms
def build(g):
 # Intersect the parameter lines at common patch edges. Boundary-only refinement
 # retains density inside each patch independently, without leaving T junctions.
 pts={};tri=[]
 for p,uv,m,tag in g:
  ix=[pts.setdefault(tuple(round(k,5) for k in pt),len(pts)) for pt in p]
  for j in range(1,len(ix)-1):
   tri.append(([ix[0],ix[j],ix[j+1]],[uv[0],uv[j],uv[j+1]],m,tag))
 v=list(pts)
 edges=collections.Counter((min(i,j),max(i,j)) for f,*_ in tri for i,j in zip(f,f[1:]+f[:1]))
 boundaries=[edge for edge,count in edges.items() if count==1]
 grid=collections.defaultdict(list)
 for i in set(k for e in boundaries for k in e):
  grid[tuple(map(floor,v[i]))].append(i)
 breaks={}
 from itertools import product
 for a,b in boundaries:
  q=v[a];d=sub(v[b],q);l=dot(d,d)
  if l==0:raise ValueError(('zero edge',q))
  cuts=[]
  for key in product(*[range(floor(min(u,w)),floor(max(u,w))+1) for u,w in zip(q,v[b])]):
   for k in grid[key]:
    if k==a or k==b:continue
    t=dot(sub(v[k],q),d)/l
    if 0<t<1 and dist(mix(q,v[b],t),v[k])<.000013:cuts.append((t,k))
  if cuts:
   cuts.sort();breaks[a,b]=cuts;breaks[b,a]=[(1-t,k) for t,k in reversed(cuts)]
 out=[]
 while tri:
  ix,uv,m,tag=tri.pop()
  for offset in range(3):
   i,j,k=ix;u,w,y=uv
   if (i,j) in breaks:
    first=i;fuv=u
    for t,nextpt in breaks[i,j]+[(1,j)]:
     puv=mix(u,w,t)
     tri.append(([first,nextpt,k],[fuv,puv,y],m,tag))
     first=nextpt;fuv=puv
    break
   ix=[j,k,i];uv=[w,y,u]
  else:out.append((ix,uv,m,tag))
 from stitch import clean
 return clean(v,out)
def audit(v,tr):
 edges=collections.Counter((i,j) for f,*_ in tr for i,j in zip(f,f[1:]+f[:1]))
 loose=[(v[i],v[j]) for (i,j) in edges if (j,i) not in edges]
 multi=[(v[i],v[j]) for i,j in edges if edges[i,j]>1]
 adj=collections.defaultdict(set)
 for i,j in edges:adj[i].add(j);adj[j].add(i)
 comps=[]
 while adj:
  seen=set();check=[next(iter(adj))]
  while check:
   i=check.pop()
   if i in seen:continue
   seen.add(i);check.extend(adj.pop(i))
  comps.append((len(seen),v[i]))
 print('verts',len(v),'tris',len(tr),'edges',len(loose),'multi',len(multi),'shells',comps[:10])
 return loose,multi
def test():
 total=0
 for name,g in generate().items():
  print(name)
  v,tr=build(g)
  total+=len(tr)
  l,ma=audit(v,tr)
  print('multi',ma[:3]);open('tmp/'+name+'.edges','w').write('\n'.join(map(str,l)))
 print('total',total)
def truss(a,b):
 # folded chords, open webbing. Posts connect the upper and lower flanges
 start=len(geo)
 z0,z1=10.08,21.92
 hi,lo=7.22,6.37
 xy(a,b,10,z0,7.4,M,-1)
 xy(a,b,z1,22,7.4,M,-1)
 for k,s in [(a,-1),(b,1)]:
  xw(k,z0,z1,hi,7.4,s,B,step=.54)
  xw(k,z0,z1,lo-.16,lo,s,B,step=.54)
 xy(a,b,z0,z1,lo-.16,vert(B),-1,step=.54)
 for z,s in [(z0,-1),(z1,1)]:
  zw(z,a,b,hi,7.4,s,M);zw(z,a,b,lo-.16,lo,s,M)
 pt=seq(z0+.08,z1-.08,1.5)
 upper=lower=z0
 for j,(p,q) in enumerate(zip(pt,pt[1:])):
  up,down=(p,q) if j%2==0 else (q,p)
  su,sd=(.08,-.23) if j%2 else (-.08,.23)
  if j==0:su=-.08
  u=up+su;d=down+sd
  if j%2:u=up-.23;d=down+.08
  else:u=up+.08 if j else up-.08;d=down-.23
  if j==len(pt)-2:
   if j%2:u=up-.08
   else:d=down-.08
  xy(a,b,upper,u,hi,M,-1,step=2)
  xy(a,b,lower,d,lo,M,step=2)
  upper=u+.16;lower=d+.16
  for x,s in [(a,-1),(b,1)]:
   strip((x,d,lo),(x,lower,lo),(x,upper,hi),(x,u,hi),(s,0,0),vert(B),step=2)
  for l,r,s in [(d,u,-1),(lower,upper,1)]:
   strip((a,l,lo),(b,l,lo),(b,r,hi),(a,r,hi),(0,s,0),M,step=2)
 xy(a,b,upper,z1,hi,M,-1,step=2)
 xy(a,b,lower,z1,lo,M,step=2)
 for i in range(start,len(geo)):geo[i]=geo[i][:3]+('roof',)

if __name__=="__main__":test()

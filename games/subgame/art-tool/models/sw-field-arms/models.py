"""Coordinates here are metres in the shipped frame. Convert once on entry to Blender."""
import numpy as np
from math import sin,cos,pi,atan2,sqrt,radians
T=2*pi
A=np.array
def unit(v):return v/np.linalg.norm(v)
def uv(r,u,v):return r[0]+(r[2]-r[0])*u,r[1]+(r[3]-r[1])*v
def circular(r,a,s=1):return uv(r,.5+.49*s*cos(a),.5+.49*s*sin(a))
class Mesh:
 def __init__(self,name):
  self.name=name;self.verts=[];self.faces=[];self.uv=[]
 def point(self,p):
  self.verts.append(tuple(p));return len(self.verts)-1
 def ring(self,c,U,V,n,start=0,twist=None):
  return [self.point(A(c)+ (A(U)*cos(a)+A(V)*sin(a))*(twist[i] if twist else 1)) for i in range(n) for a in [start+i*T/n]]
 def face(self,v,q):
  if len(v)==4:
   if np.linalg.norm(A(self.verts[v[0]])-self.verts[v[2]])>np.linalg.norm(A(self.verts[v[1]])-self.verts[v[3]]):
    v=v[1:]+v[:1];q=q[1:]+q[:1]
   self.face(v[:3],q[:3]);self.face([v[0]]+v[2:],[q[0]]+q[2:]);return
  self.faces.append(tuple(v));self.uv.append(tuple(q))
 def bridge(self,a,b,r,lo,hi,skip=(),u0=0,u1=1):
  n=len(a);k=len(b);i=j=0
  while i<n or j<k:
   x=(i+1)*k;y=(j+1)*n
   ix=[a[i%n]];q=[(i/n,lo)]
   if x<=y:ix.append(a[(i+1)%n]);q.append(((i+1)/n,lo))
   if y<=x:ix.append(b[(j+1)%k]);q.append(((j+1)/k,hi))
   ix.append(b[j%k]);q.append((j/k,hi))
   if i not in skip:self.face(ix,[uv(r,u0+(u1-u0)*s,t) for s,t in q])
   i+=x<=y;j+=y<=x
 def cap(self,ring,r):
  n=len(ring);q=[circular(r,T*i/n) for i in range(n)]
  for i in range(1,n-1):self.face([ring[0],ring[i],ring[i+1]],[q[0],q[i],q[i+1]])
 def fan(self,ring,center,qs,q):
  k=self.point(center)
  for i in range(len(ring)):self.face([ring[i-1],ring[i],k],[qs[i-1],qs[i],q])
 def sweep(self,p,r,n,U=(1,0,0),start=0,join=None,cap=None,V=None):
  # p rows are x y z, radius, v. A supplied normal defines the bending plane.
  old=join
  for i,row in enumerate(p):
   c=A(row[:3]);radius,t=row[3:]
   tan=unit(A(p[min(i+1,len(p)-1)][:3])-p[max(i-1,0)][:3])
   if V is None:u=unit(A(U));v=unit(np.cross(u,tan))
   else:v=unit(A(V));u=unit(np.cross(tan,v))
   b=self.ring(c,u*radius,v*radius,n,start)
   if old is not None:self.bridge(old,b,r,p[i-1][-1] if i else 0,t)
   if not i and join is None and cap:self.cap(b,cap)
   old=b
  if cap:self.cap(b,cap)
  return b

def pendulum():
 m=Mesh('sw-pendulum');N=32
 # Lens, cut away the two bottom sectors at the waist for the clock fitting.
 def loop(radius,z):
  return [m.point((radius*sin(i*T/N),1.25-radius*cos(i*T/N),z)) for i in range(N)]
 outer=loop(.2,0);inner=[]
 for sign,cx in [(1,127),(-1,385)]:
  old=outer
  def proj(k):
   x,y,z=m.verts[k];return (cx+598*x,126-598*(y-1.25))
  for j,(radius,h) in enumerate([(.188,.014),(.122,.0355)]):
   ring=loop(radius,h*sign)
   if not j:inner.append(ring)
   for i in range(N):
    if j==0 and i in [0,N-1]:continue
    a=[old[i],old[(i+1)%N],ring[(i+1)%N],ring[i]]
    m.face(a,list(map(proj,a)))
   old=ring
  m.fan(ring,(0,1.25,.045*sign),list(map(proj,ring)),(cx,126))
 # Eight sided joint. Order travels around Y, beginning at right on the disc edge.
 m.verts[outer[0]]=(0,1.055,0) # isolated point is removed
 ring=[outer[1],inner[0][1],inner[0][0],inner[0][-1],outer[-1],inner[1][-1],inner[1][0],inner[1][1]]
 rect=(7,258,502,322)
 for t,y,x,z in [(0.08,1.044,.037,.024),(.145,1.036,.024,.021),(.205,1.023,.022,.018),(.235,1.019,.041,.034),(.31,1.001,.041,.034),(.34,.997,.022,.018),(.415,.967,.029,.014),(.69,.135,.023,.012),(.721,.110,.0185,.0185),(.875,-.104,.020,.020),(.904,-.117,.021,.020),(.94,-.136,.012,.012)]:
  b=m.ring((0,y,0),(x,0,0),(0,0,z),8)
  m.bridge(ring,b,rect,0 if y==1.044 else prev,t)
  ring,prev=b,t
 # Hook cross section tapers towards the small return
 p=[(0,-.157,0,.008,.1),(0,-.189,0,.008,.26),(.017,-.202,0,.009,.42),(.024,-.225,0,.009,.55),(.01,-.241,0,.009,.69),(-.014,-.241,0,.009,.8),(-.027,-.227,0,.008,.9),(-.026,-.211,0,.007,1)]
 # tangent points down, U must begin at +x
 old=ring
 for i,(x,y,z,rad,t) in enumerate(p):
  d=unit(A(p[min(i+1,len(p)-1)][:2])-p[max(i-1,0)][:2])
  b=m.ring((x,y,0),A([-d[1],d[0],0])*rad,(0,0,rad),5)
  m.bridge(old,b,(7,459,327,504),p[i-1][-1] if i else 0,t)
  old=b
 m.cap(old,(352,461,394,503))
 # Remap the stem by length rather than giving one ~10 pixel strip to wood.
 # UV orientation across tube now runs vertically.
 for i,face in enumerate(m.uv):
  if 258<=face[0][1]<=322:
   def mapuv(q):
    u=(q[0]-7)/495;t=(q[1]-258)/64
    if max(p[1] for p in face)<=258+64*.415+1e-5:return uv((7,259,240,371),t/.415,u)
    if max(p[1] for p in face)<=258+64*.69+1e-5:return uv((7,383,505,447),(t-.415)/.275,u)
    return uv((252,259,504,371),(t-.69)/.25,u)
   m.uv[i]=list(map(mapuv,face))
 return [m]

def stand():
 m=Mesh('sw-coatstand')
 pole=(6,6,118,505)
 angle=.17
 last=None
 for y,r,n,t in [(-.469,.040,6,1),(-.412,.041,6,.939),(-.394,.046,6,.918),(-.378,.028,6,.893),(-.336,.0198,8,.849),(.38,.020,8,.56),(.415,.028,8,.539),(.434,.036,8,.514),(.454,.032,8,.49),(.475,.020,8,.47),(1.224,.018,10,.21),(1.251,.034,10,.184),(1.268,.042,10,.163),(1.331,.035,10,.112),(1.366,.017,6,.084),(1.485,.013,6,.038),(1.504,.029,6,.025),(1.533,.021,6,.011),(1.555,.009,6,0)]:
  if n==8 or y==1.224:n=6
  b=m.ring((0,y,0),(r,0,0),(0,0,r),n,angle-pi/n)
  if last:
   gaps=range(0,n,2) if y in [-.412,1.331] else ()
   m.bridge(last,b,pole,prev,t,skip=gaps)
   if gaps:
    windows=[[last[i],last[i+1],b[i+1],b[i]] for i in gaps]
    if y<0:feet=windows
    else:hooks=windows
  else:m.cap(b,(452,438,503,490))
  last=b;prev=t
 m.cap(b,(407,450,440,484))
 for i,h in enumerate(feet):
  a=angle+i*T/3;D=A([cos(a),0,sin(a)]);B=A([-sin(a),0,cos(a)])
  rect=(393,8+76*i,505,70+76*i)
  for j,(distance,y,w,t) in enumerate([(.063,-.465,.025,.35),(.115-.009*i,-.577+.013*i,.022,1)]):
   C=D*distance+[0,y,0];U=D*.845+[0,.535,0]
   loop=[m.point(C+w*(B*s+U*r)+[0,(-.010,.008,-.003,.011)[k] if j else 0,0]) for k,(s,r) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)])]
   m.bridge(h,loop,rect,0 if not j else .35,t);h=loop
  m.cap(h,(400,244,457,301))
 for i,h in enumerate(hooks):
  a=angle+i*T/5;D=A([cos(a),0,sin(a)]);B=A([-sin(a),0,cos(a)])
  # scrolls transition from a mortise to a continuous steam-bent curve
  rect=(130+52*i,6,171+52*i,506)
  old=h
  height=(0,.013,-.023,-.062,-.012)[i]
  profile=[(.068,1.34,.019,.096),(.091,1.414,.018,.288),(.158,1.502,.016,.494),(.199,1.57,.015,.635),(.204,1.619,.015,.732),(.188,1.657,.015,.795),(.16,1.674,.016,.855),(.131,1.669,.016,.916),(.12,1.647,.015,.954),(.13,1.628,.010,1)]
  for j,(d,y,r,t) in enumerate(profile):
   C=D*d+[0,y+height*t,0]
   v=unit(A(profile[min(j+1,len(profile)-1)][:2])-profile[max(j-1,0)][:2])
   normal=D*(-v[1])+[0,v[0],0]
   b=m.ring(C,B*r,normal*r,4,-pi*.75)
   m.bridge(old,b,rect,profile[j-1][3] if j else 0,t)
   old=b
  m.cap(b,(399,330,446,377))
 return [m]

def pillow():
 m=Mesh('sw-pillow')
 # Coordinates x, z on a flat bolster, head print faces the sky.
 edge=[(-.275,-.184),(-.166,-.165),(-.015,-.17),(.150,-.176),(.270,-.19),(.254,-.086),(.249,.003),(.249,.1),(.272,.185),(.153,.168),(.017,.166),(-.135,.163),(-.272,.19),(-.256,.087),(-.251,-.003),(-.255,-.108)]
 corner=[-.002,.013,.004,.0,.016,-.004,.011,-.001,-.009,.002,-.002,.003,.01,-.002,.002,-.001]
 ring=[m.point((x,corner[i],z)) for i,(x,z) in enumerate(edge)]
 def pq(i,n,s,bottom=False):
  a=i*16//n
  u,v=[(0,0),(.20,0),(.49,0),(.78,0),(1,0),(1,.24),(1,.5),(1,.76),(1,1),(.77,1),(.53,1),(.24,1),(0,1),(0,.74),(0,.47),(0,.23)][a]
  return uv((8,262,477,506) if bottom else (8,6,477,250),.5+(u-.5)*s,.5+(v-.5)*s)
 def join(a,b,s,t,bot=False):
  for i in range(16):
   if len(b)==16:
    m.face([a[i-1],a[i],b[i],b[i-1]],[pq(i-1,16,s,bot),pq(i,16,s,bot),pq(i,16,t,bot),pq(i-1,16,t,bot)])
   else:
    prev=(i-1)//2;nx=i//2
    v=[a[i-1],a[i],b[nx]];q=[pq(i-1,16,s),pq(i,16,s),pq(nx,8,t)]
    if i%2==0:v.append(b[prev]);q.append(pq(prev,8,t))
    m.face(v,q)
 heights=[[.028,.048,.041,.056,.032,.045,.059,.051,.034,.049,.061,.049,.039,.056,.047,.053],
 [.067,.082,.065,.078,.065,.081,.074,.079,.073,.076,.069,.082,.068,.078,.069,.078],
 [-.05,-.065,-.071,-.060,-.044,-.061,-.07,-.062,-.054,-.068,-.072,-.063,-.049,-.064,-.069,-.064]]
 def puff(index,k):
  return [m.point((x*(k-.046*(i%4==0)),heights[index][i],z*(k-.06*(i%4==0)))) for i,(x,z) in enumerate(edge)]
 a=puff(0,.926);b=puff(1,.713)
 c=[m.point((-.019+.103*cos(i*pi/4-2.36),[.021,.028,.045,.041,.034,.037,.028,.032][i],.01+.074*sin(i*pi/4-2.36))) for i in range(8)]
 join(ring,a,1,.927);join(a,b,.927,.664);join(b,c,.664,.30)
 m.fan(c,(-.024,.002,.008),[pq(i,8,.30) for i in range(8)],(230,133))
 d=puff(2,.8);join(ring,d,1,.71,True)
 m.fan(d,(0,-.078,0),[pq(i,16,.71,True) for i in range(16)],(242,384))
 # A single curved quill slipped between stitches
 loops=[]
 for i,(x,y,z,w) in enumerate([(.254,-.004,-.086,.0),(.27,.019,-.106,.009),(.273,.046,-.139,.012),(.268,.073,-.175,.0008)]):
  loops.append([m.point((x+w*k,y-.005*abs(k),z+w*k)) for k in (-1,0,1)] if i else [ring[5]]*3)
  if i:
   for j in range(2):
    if i==1:
     m.face([loops[0][0],loops[i][j+1],loops[i][j]],[(498,210),(498+j*8,147),(490+j*8,147)])
     continue
    m.face([loops[i-1][j],loops[i-1][j+1],loops[i][j+1],loops[i][j]],[(490+j*8,210-(i-1)*63),(498+j*8,210-(i-1)*63),(498+j*8,210-i*63),(490+j*8,210-i*63)])
 return [m]

def umbrella():
 both=[]
 for open_ in (False,True):
  m=Mesh('open' if open_ else 'closed')
  both.append(m)
  base=(6,393,322,436);caps=(456,454,503,501)
  # J handle. The long part of the crook lies along gripL.
  path=[(0,-.053,.082,.015,0),(0,-.087,.078,.017,.063),(0,-.104,.043,.017,.15),(0,-.095,.017,.017,.22),(0,-.064,0,.018,.26),(0,.073,0,.0185,.55),(0,.10,.011,.017,.612),(0,.114,.04,.015,.69),(0,.114,.089,.016,.8),(0,.114,.101,.010,.84),(0,.114,.195 if not open_ else .452,.009 if not open_ else .013,1)]
  old=None
  for j,(_,y,z,r,t) in enumerate(path):
   d=unit(A(path[min(j+1,len(path)-1)][:3])-path[max(j-1,0)][:3])
   b=m.ring((0,y,z),(r,0,0),A([0,d[2],-d[1]])*r,8 if j==10 and open_ else 5)
   if old is not None:m.bridge(old,b,base,path[j-1][-1],t)
   else:m.cap(b,caps)
   old=b
  if open_:
   pole=old
   # canopy apothem and shell. Three points per gore at each station
   # give each of the eight ribs a taut ridge and rising scalloped hem.
   inner=m.ring((0,.114,.731),(.012,0,0),(0,.012,0),8)
   m.bridge(old,inner,(337,396,503,435),0,1)
   def q(k):
    x,y,z=m.verts[k];return (194+x*354,194-(y-.114)*354)
   s=inner
   for j,(R,Z,slack,sag) in enumerate([(.214,.699,.914,-.015),(.407,.604,.907,-.019),(.525,.488,.859,.044)]):
    ring=[]
    for i in range(24):
     a=i*T/24;rad=R*(slack if i%3 else 1)
     ring.append(m.point((rad*cos(a),.114+rad*sin(a),Z+(sag if i%3 else 0))))
    for i in range(24):
     x=i//3 if not j else i
     y=((i+1)//3)%8 if not j else (i+1)%24
     v=[s[x],ring[i],ring[(i+1)%24]]
     if y!=x:v+=[s[y]]
     m.face(v,list(map(q,v)))
    if j==1:middle=ring
    s=ring
   # Steel stretchers in compression, exposed below the canopy
   for i in range(8):
    a=T*i/8;D=A([cos(a),sin(a),0]);U=A([-sin(a),cos(a),0])
    root=pole[i];tip=middle[i*3]
    a0=A(m.verts[root]);a1=A(m.verts[tip])
    start=.951*a0+.049*a1;end=.063*a0+.937*a1
    f=[m.point(v) for v in (start-U*.006,start+U*.006,end+U*.006,end-U*.006)]
    m.face(f,[(341,453),(365,453),(365,499),(341,499)])
    m.face([f[0],f[1],root],[(341,453),(365,453),(353,449)])
    m.face([f[2],f[3],tip],[(365,499),(341,499),(353,503)])
   old=inner
  else:
   cloth=(396,6,505,378)
   for j,(z,r,tw,t) in enumerate([(.21,.062,0,.054),(.307,.046,.28,.232),(.346,.046,.31,.307),(.476,.055,.83,.54),(.652,.038,1.32,.827),(.737,.016,1.69,1)]):
    ring=m.ring((0,.114,z),(r,0,0),(0,r,0),16,tw,[1 if i%2==0 else .735 for i in range(16)])
    if not j:
     for i,k in enumerate(ring):
      x,y,_=m.verts[k];m.verts[k]=(x,y,z+(.009 if i%2 else -.016)-.009*sin(i*T/8))
    m.bridge(old,ring,cloth,prev if j else 0,t)
    old=ring;prev=t
  for j,(z,r,t) in enumerate([(.744,.021,.24),(.76,.014,.46),(.812,.008,1)]):
   b=m.ring((0,.114,z),(r,0,0),(0,r,0),5)
   m.bridge(old,b,(7,449,319,503),prev if j else 0,t)
   old=b;prev=t
  m.cap(old,caps)
  if not open_:
   # Forward and down, rotated about the grip centre
   m.verts=[(x,y,z+.089*max(0,min(1,(z-.115)/.62))) for x,y,z in m.verts]
   a=.85
   m.verts=[(x,cos(a)*y-sin(a)*z,sin(a)*y+cos(a)*z) for x,y,z in m.verts]
 return both

def casement():
 m=Mesh('frame')
 # continuous rails and stiles with raised putty around both lights
 front=.127;back=.077
 def plan(a):
  x,y,z=m.verts[a];return 164+x*490,231-y*490
 side=(333,8,374,502)
 def band(a,b,top=0,bot=1):
  for k in range(len(a)):
   v=[a[k-1],a[k],b[k],b[k-1]]
   d=np.linalg.norm(A(m.verts[a[k-1]])-m.verts[a[k]])
   m.face(v,[uv(side,x,y) for x,y in [(top,0),(top,d),(bot,d),(bot,0)]])
 def plane(loop,inner):
  for i in range(len(loop)):
   f=[loop[i-1],loop[i],inner[i],inner[i-1]];m.face(f,list(map(plan,f)))
 def xy(x0,x1,y0,y1,z):return [m.point((x,y,z)) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
 outer=[];wells=[[],[]]
 for sign,z in [(1,front),(-1,back)]:
  out=xy(-.31,.31,-.45,.45,z-sign*.008)
  outer.append(out)
  edge=xy(-.301,.301,-.441,.441,z)
  plane(out,edge)
  v={}
  for ix,x in enumerate((-.301,-.242,.242,.301)):
   for iy,y in enumerate((-.441,-.383,-.032,.032,.383,.441)):
    if ix in [0,3] and iy in [0,5]:v[ix,iy]=edge[{(0,0):0,(3,0):1,(3,5):2,(0,5):3}[ix,iy]]
    elif ix in [1,2] and iy in range(1,5):v[ix,iy]=m.point((x,y,z))
  # stiles and rails meet in fitted mitres
  faces=[[(0,0),(3,0),(2,1),(1,1)],[(0,5),(3,5),(2,4),(1,4)],[(1,2),(2,2),(2,3),(1,3)]]
  for a,b in [(0,1),(3,2)]:
   faces += [[(a,0),(b,1),(b,2)],[(a,0),(b,2),(b,3),(a,5)],[(a,5),(b,3),(b,4)]]
  for keys in faces:
   f=[v[key] for key in keys]
   if keys==faces[2] and sign==-1:bar=f
   elif keys==faces[-2] and sign==1:stile=f
   else:m.face(f,list(map(plan,f)))
  for j,(y0,y1) in enumerate([(-.383,-.032),(.032,.383)]):
   opening=[v[1,1+2*j],v[2,1+2*j],v[2,2+2*j],v[1,2+2*j]]
   bead=xy(-.234,.234,y0+.008,y1-.008,z+sign*.004)
   inset=xy(-.224,.224,y0+.018,y1-.018,z-sign*.011)
   plane(opening,bead);plane(bead,inset)
   wells[j].append(inset)
 # Leave the side facing the hinge knuckles open.
 for k in (1,2,3):
  a,b=outer;f=[a[k-1],a[k],b[k],b[k-1]]
  m.face(f,[uv(side,x,y) for x,y in [(0,0),(0,.9),(1,.9),(1,0)]])
 def socket(border,holes,project):
  from mathutils.geometry import delaunay_2d_cdt
  from mathutils import Vector
  vs=border+sum(holes,[]);q=[project(v) for v in vs]
  poly=[[vs.index(i) for i in row] for row in [border]+holes]
  pts,_,fs,src,_,_=delaunay_2d_cdt([Vector(pt) for pt in q],[],poly,0,1e-5)
  def inside(pt,loop):
   x,y=pt;flag=False
   for i,k in enumerate(loop):
    a,b=q[loop[i-1]];c,d=q[k]
    if (b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b):flag=not flag
   return flag
  for face in fs:
   ix=[src[k][0] for k in face]
   center=A([q[k] for k in ix]).mean(0)
   if inside(center,poly[0]) and not any(inside(center,h) for h in poly[1:]):
    m.face([vs[k] for k in ix],[q[k] for k in ix])
 for w in wells:band(*w,.16,.79)
 # Knuckle of the old iron butt hinges
 metal=(386,7,505,83);cap=(453,95,500,142)
 cut=[]
 for y in [-.298,.305]:
  h=None
  for d,r,t in [(-.061,.011,0),(-.050,.014,.10),(.050,.014,.90),(.061,.011,1)]:
   b=[]
   for x,z in [(0,-.011),(-.014,-r),(-.024,-.007),(-.024,.007),(-.014,r),(0,.011)]:
    b.append(m.point((-.310+x,y+d,.102+z)))
   if h:m.bridge(h,b,metal,prev,t,skip=(5,))
   else:m.cap(b,cap);a=b
   h=b;prev=t
  m.cap(h,cap)
  cut.append([a[0],a[-1],b[-1],b[0]])
 # The holes share their long edges with the hinge mounting strips.
 for i,H in enumerate(cut):
  a,b,c,d=H
  H[:]=[a,a+6,a+12,d,c,c-6,c-12,b]
 def sideuv(i):
  x,y,z=m.verts[i];return uv(side,(z-.085)/.034,.45+y)
 socket([outer[0][0],outer[0][3],outer[1][3],outer[1][0]],cut,sideuv)
 # Curved latch, its backplate, screws and rust are painted on the stile
 latch=[(.274,0,.127,.02,0),(.274,0,.150,.015,.085),(.258,.006,.164,.012,.17),(.225,.017,.164,.009,.37),(.172,-.009,.164,.008,.62),(.141,-.011,.164,.010,.72),(.126,.006,.164,.01,.82),(.135,.027,.164,.009,.91),(.155,.022,.164,.008,1)]
 old=None
 for j,(x,y,z,r,t) in enumerate(latch):
  tangent=unit(A(latch[min(j+1,len(latch)-1)][:3])-latch[max(j-1,0)][:3])
  if j<2:u=unit(np.cross(tangent,[0,1,0]));v=np.cross(u,tangent)
  else:v=unit(np.cross(tangent,[0,0,1]));u=np.cross(tangent,v)
  b=m.ring((x,y,z),u*r,v*r,5)
  if j==0:socket(stile,[b],plan)
  if old:m.bridge(old,b,(385,157,505,218),latch[j-1][-1],t)
  old=b
 m.cap(old,cap)
 # Low forged D pull for a vertical grip, ends socket into the solid rail.
 grip=[(-.022,-.010,.077,.017,0),(-.018,-.043,.055,.015,.115),(-.012,-.073,.035,.015,.21),(0,-.064,0,.017,.295),(0,.064,0,.017,.705),(.012,.073,.035,.015,.79),(.018,.043,.055,.015,.885),(.022,.010,.077,.017,1)]
 old=None
 for j,(x,y,z,r,t) in enumerate(grip):
  tangent=unit(A(grip[min(7,j+1)][:3])-grip[max(j-1,0)][:3])
  if j==0 or j==7:tangent=A([0,0,1 if j else -1])
  u=A([1,0,0]);v=unit(np.cross(u,tangent))
  b=m.ring((x,y,z),u*r,v*r,6)
  if old:m.bridge(old,b,(385,232,505,298),grip[j-1][-1],t)
  else:first=b
  old=b
 socket(bar,[first,b],plan)
 glass=Mesh('glass');shards=Mesh('shards')
 for j,y0 in enumerate([-.365,.05]):
  v=[(-.224,y0,.102),(.224,y0,.102),(.224,y0+.315,.102),(-.224,y0+.315,.102)]
  glass.face(list(map(glass.point,v)),[(64 if x<0 else 264,231-490*(y0+.1575)-430*(y-y0-.1575)) for x,y,z in v])
  # Broken slivers held at the rebates
  for i,(edge0,n,s,t,d) in enumerate([(0,0,.12,.63,.095),(1,1,.26,.87,.062),(2,2,.3,.95,.107),(3,3,.12,.37,.045)]):
   if i==1+j:continue
   a=A(v[(edge0+2*j)%4]);b=A(v[(edge0+1+2*j)%4])
   D=unit(b-a);V=A([-D[1],D[0],0])
   B=a+(b-a)*s;E=a+(b-a)*t
   vs=[B,B+(E-B)*.36+V*d,E]
   if (i+j)%2==0:vs.insert(2,B+(E-B)*.61+V*d*.28)
   r=(387,320,505,430)
   f=[shards.point(q) for q in vs]
   q=[uv(r,u,vv) for u,vv in ([(0,1),(.36,0),(.61,.72),(1,1)] if len(vs)==4 else [(0,1),(.36,0),(1,1)])]
   if len(f)==4:
    for ix in [(0,1,2),(0,2,3)]:shards.face([f[k] for k in ix],[q[k] for k in ix])
   else:shards.face(f,q)
 return [m,glass,shards]

makers=dict(pendulum=pendulum,coatstand=stand,umbrella=umbrella,casement=casement,pillow=pillow)
if __name__=='__main__':
 for name,fn in makers.items():
  ms=fn()
  print(name,sum(len(m.faces) for m in ms))
  for m in ms:print(' ',m.name,len(m.faces),A(m.verts).min(0),A(m.verts).max(0))

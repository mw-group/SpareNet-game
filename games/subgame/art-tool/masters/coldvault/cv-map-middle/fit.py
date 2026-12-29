"""Extruded and bent steel sections in station-local coordinates. Ring order
is defined by the transported cross section. No solid primitives or booleans."""
import numpy as np,math,random
from math import cos,sin,pi,ceil,sqrt
import geo
from collections import Counter
def unit(v):return v/np.linalg.norm(v)
def cross(a,b):return np.array((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
def wall(room,axis,x,d):
 global basis,origin,owner
 owner=room
 origin=np.zeros(3);origin[axis]=x
 u,v=geo.axes[axis]
 basis=np.eye(3)[[u,v,axis]]
 basis[2]*=d
def world(a):return np.array(a)@basis+origin
def coords(code,uu,vv,offset):
 u=(np.asarray(uu)+offset)/4
 if code in 'swbrlgpa':
  v=1-('swbrlgpa'.index(code)+.50+np.clip(np.array(vv)*1.2,-.368,.368))/8
 else:v=np.array(vv)/4+offset*.734
 return np.stack([u,v],-1)
def emit(loops,code,closed,cap,group,offset,circular=False,curve=None,shade=''):
 # The unfolded u follows the length, v is the arc length around each profile.
 rings=np.array(loops)
 m,n,_=rings.shape
 if curve is None:
  curve=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rings.mean(axis=1),axis=0),axis=-1))]
 wrap=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rings[0],-1,0)-rings[0],axis=-1))]
 wrap-=wrap[-1]/2
 if code in 'swbrlgpa' and wrap[-1]>.29:wrap*=.286/wrap[-1]
 uv=coords(code,*np.meshgrid(curve,wrap,indexing='ij'),offset)
 ix=np.arange(m*n).reshape(m,n)
 a=ix[:-1];b=ix[1:]
 faces=np.stack((a,np.roll(a,-1,1),np.roll(b,-1,1),b),axis=-1)
 tex=np.stack((uv[:-1,:-1],uv[:-1,1:],uv[1:,1:],uv[1:,:-1]),axis=-2)
 if not closed:
  faces=faces[:,:-1];tex=tex[:,:-1]
 f=faces.reshape(-1,4)[:,[0,1,2,0,2,3]].reshape(-1,3)
 t=tex.reshape(-1,4,2)[:,[0,1,2,0,2,3]].reshape(-1,3,2)
 mats=[(geo.idx[code],shade,group,code)]*len(f)
 if closed and cap:
  for side,bit in [(0,1),(-1,2)]:
   if not (cap&bit):continue
   axis=unit(rings[side,1]-rings[side,0])
   nrm=unit(cross(axis,rings[side,2]-rings[side,0]))
   ort=cross(nrm,axis)
   local=rings[side]-rings[side].mean(axis=0)
   cu=coords(code,local@axis,(local@ort)*min(1,.27/max(np.max(abs(local@ort)),1.e-6)) if code in 'swbrlgpa' else local@ort,offset)
   # Convex fan from perimeter
   ci=np.array([(0,i,i+1) for i in range(1,n-1)])
   if side==0:ci=ci[:,::-1]
   f=np.vstack([f,ix[side][ci]])
   t=np.vstack([t,cu[ci]])
   mats.extend([(geo.idx[code],shade,group,code)]*len(ci))
 parts[owner].append((rings.reshape(-1,3),f,t,mats))
def rounded(w,h,r):
 a=w/2;b=h/2;r=min(a*.77,b*.77,r)
 if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
 p=[]
 for l,(x,y) in enumerate([(a-r,b-r),(-a+r,b-r),(-a+r,-b+r),(a-r,-b+r)]):
  k=4 if high else 1
  for j in range(k+1):
   t=pi*.5*(l+j/k)
   p.append((x+cos(t)*r,y+sin(t)*r))
 return p
def beam(a,b,w,h,code='N',r=.009,aim=(0,0,1),cap=3,pitch=.4,skew=0,shade=''):
 a,b=world(a),world(b)
 d=unit(b-a);length=np.linalg.norm(b-a)
 e=np.array(aim)@basis
 if abs(d@e)>.999:e=basis[0]
 u=unit(cross(e,d));v=cross(d,u)
 if skew:
  u,v=u*cos(skew)+v*sin(skew),v*cos(skew)-u*sin(skew)
 xy=np.array(rounded(w,h,r))
 section=np.outer(xy[:,0],u)+np.outer(xy[:,1],v)
 nr=ceil(length/(pitch*(.54 if high else 1)))
 rings=np.linspace(a,b,nr+1)[:,None,:]+section
 emit(rings,code,True,cap,305,rng.uniform(0,4),shade=shade)
def plate(x,y,w,h,dep,thick,code='N',r=.016,rim=.012,shade='',back=0):
 # Pressed panel: rounded plan plus a rolled perimeter at the lid.
 sections=[(dep,0),(dep+thick-rim,0)] if rim else [(dep,0)]
 if rim:
  steps=4 if high else 1
  sections+=[(dep+thick-rim+rim*sin(.5*pi*i/steps),rim*(1-cos(.5*pi*i/steps))) for i in range(1,steps+1)]
 else:sections.append((dep+thick,0))
 rings=[]
 for z,o in sections:
  xy=np.array(rounded(w-2*o,h-2*o,r))
  if np.linalg.det(basis)<0:xy=xy[::-1]
  rings.append(world(np.column_stack([xy[:,0]+x,xy[:,1]+y,np.full(len(xy),z)])))
 emit(rings,code,True,2+back,305,rng.uniform(0,4),shade=shade)
def path(nodes,radius=.24,pitch=.4):
 p=np.array(nodes,dtype=float)
 a=[p[0]]
 for i in range(1,len(p)-1):
  u,v=unit(p[i-1]-p[i]),unit(p[i+1]-p[i])
  reach=min(radius,np.linalg.norm(p[i]-p[i-1])*.46,np.linalg.norm(p[i]-p[i+1])*.46)
  start,end=p[i]+reach*u,p[i]+reach*v
  c=start+reach*v
  if abs(u@v)<.001:
   for theta in np.linspace(0,pi/2,17 if high else 6):
    a.append(c-reach*(v*cos(theta)+u*sin(theta)))
  else:a.append(p[i])
 a.append(p[-1])
 b=[p[0]]
 for p,q in zip(a,a[1:]):
  count=max(1,ceil(np.linalg.norm(p-q)/(pitch*(.44 if high else 1))))
  b.extend(np.linspace(p,q,count+1)[1:])
 return b
def hose(points,rad,code='s',n=10,cap=3,flat=False,shade=''):
 p=world(points)
 if np.isscalar(rad):rad=np.full(len(p),rad)
 n=n*(3 if high and not flat else 1)
 theta=(np.arange(n)/n)*2*pi+pi/n
 ds=np.diff(p,axis=0);ds/=np.linalg.norm(ds,axis=1)[:,None]
 v=np.vstack([ds[0],ds[:-1]+ds[1:],ds[-1]])
 v/=np.linalg.norm(v,axis=1)[:,None]
 u=np.eye(3)[abs(v[0]).argmin()]
 rings=[]
 for r,x,d in zip(rad,p,v):
  u=unit(u-d*(u@d))
  rings.append(x+r*(np.outer(np.cos(theta),u)+np.outer(np.sin(theta),cross(d,u))))
 emit(rings,code,True,cap,305 if flat else 310,rng.uniform(0,4),shade=shade)
def bolt(x,y,z,r=.034,ma='s'):
 hose([(x,y,z),(x,y,z+.024),(x,y,z+.033)],[r,r,r*.79],ma,6,2,True)
def beamx(a,b,y,z,w,h,code='N',**kw):beam((a,y,z),(b,y,z),w,h,code,**kw)
def beamy(x,a,b,z,w,h,code='N',**kw):beam((x,a,z),(x,b,z),w,h,code,**kw)
def frame(x,y,w,h,z,wf,dp,code='N',bottom=True,edge=.01):
 # Folded, hollow section. Replace butt faces with continuous mitres.
 rings=[]
 for dz,off in [(z,0),(z+dp-edge,0),(z+dp,edge),(z+dp,wf-edge),(z+dp-edge,wf),(z,wf)]:
  a,b=w/2-off,h/2-off
  pts=[(x-a,y-b if bottom else y-h/2,dz),(x+a,y-b if bottom else y-h/2,dz),(x+a,y+b,dz),(x-a,y+b,dz)]
  if not bottom:pts=[pts[i] for i in (1,2,3,0)]
  if np.linalg.det(basis)<0:pts=pts[::-1]
  rings.append(world(pts))
 # Unwrap each reveal independently with equal subdivision on adjacent folds
 verts=[];ix=[];uv=[];mat=[]
 for j in range(4 if bottom else 3):
  q=np.array(rings)
  n=ceil(np.linalg.norm(q[0,j]-q[0,(j+1)%4])/(.21 if high else .4))
  gr=np.linspace(q[:,j],q[:,(j+1)%4],n+1)
  arc=0
  for k in range(len(q)-1):
   d=math.dist(q[k,j],q[k+1,j])
   off=rng.random()*3
   for m in range(n):
    p=[gr[m,k],gr[m+1,k],gr[m+1,k+1],gr[m,k+1]]
    a=len(verts);verts.extend(p)
    tw=math.dist(q[k,j],q[k,(j+1)%4])/n
    tex=coords(code,[m*tw,(m+1)*tw,(m+1)*tw,m*tw],[arc,arc,arc+d,arc+d],off)
    for f in [(0,1,2),(0,2,3)]:
     ix.append([a+i for i in f]);uv.append(tex[list(f)])
     mat.append((geo.idx[code],'',305,code))
   arc+=d
 parts[owner].append((np.array(verts),np.array(ix),np.array(uv),mat))
def vent(x,y,w,h):
 frame(x,y+h/2,w+.126,h+.126,.001,.071,.129,'N')
 m=round(h/.105)
 for i in range(m):
  v=y+(i+.5)*h/m
  beamx(x-w/2+.009,x+w/2-.009,v,.069,.037,.1,'s',r=.005,cap=0,skew=.48,shade='smoke')
 for u in [x-w/2+.047,x+w/2-.047]+([x] if w>1.2 else []):
  beamy(u,y-.029,y+h+.029,.149,.043,.04,'a',r=.006)
def joint(x,y,width=.42,height=.54):
 plate(x,y,width,height,0,.145,'N',.037,.016)
 plate(x,y,width-.037,height-.041,.145,.042,'p',.029,.009)
 plate(x-.038,y+.052,width*.42,.064,.187,.031,'a',.009,.004)
 for s in (-1,1):
  bolt(x+s*(width/2-.061),y-height/2+.072,.187,.023)
  bolt(x+s*(width/2-.061),y+height/2-.072,.187,.023)
def bundle(x0,x1,y0,y1,count=3,sep=.104,code='s',depth=.105,rad=.031):
 # Return bend, rail clips and screwed pull box.
 sw=1 if x1>x0 else -1
 yl=y0-(count-1)*sep/2
 yc=y1-.27
 joint(x1,yc,max(.42,count*sep+.15))
 for i in range(count):
  y=yl+i*sep
  x=x1+sw*(i-(count-1)*.5)*sep
  hose(path([(x0,y,depth),(x,y,depth),(x,y1,depth)],.23+sep*i),rad,code if i!=1 else 'a',10,1)
 for u in np.linspace(x0+.24*sw,x1-sw*(.59+sep*count),max(2,ceil(abs(x1-x0)/2.32))):
  mount(u,y0,depth,rad,count*sep+.115,False)
 if yl-y1>.84:
  for v in np.linspace(y1+.29,yl-.51,ceil((yl-y1)/1.48)):
   mount(x1,v,depth,rad,count*sep+.115,True)
def mount(x,y,d,r,w,hor):
 dims=(w,.066) if hor else (.066,w)
 plate(x,y,*dims,0,d-r-.002,'N',0,0)
 plate(x,y,*dims,d+r-.001,.034,'s',.005,0,back=1)
 for i in (-1,1):
  t=i*(w/2-.029)
  u,v=(x+t,y) if hor else (x,y+t)
  plate(u,v,.054,.054,d-r-.002,2*r+.001,'a',0,0)
def conduit(x,y,bot,count=2,sep=.106,depth=.086):
 for i in range(count):
  u=x+(i-(count-1)*.5)*sep
  hose(path([(u,bot,depth),(u,y,depth)]),.033,'a' if i else 's',10)
 for v in np.linspace(bot+.24,y-.26,ceil((y-bot)/1.83)):
  mount(x,v,depth,.033,count*sep+.115,True)
def entrance(x1,x2,b,t):
 # Pressed steel rims follow the outer face without reducing the clear span.
 x=(x1+x2)/2
 frame(x,(t+b)/2+.04,x2-x1+.26,t-b+.08,.002,.065,.055,'N',False)
 for s,u in [(-1,x1-.25),(1,x2+.25)]:
  beamy(u,b+.11,t-.04,.059,.094,.116,'N')
  for v in [b+.21,t-.17]:
   bolt(u,v,.117)
 beamx(x1-.39,x2+.39,t+.396,.103,.14,.204,'N')
 for u in (x1-.22,x,x2+.22):
  bolt(u,t+.396,.205,.042)
def elbows():
 wall('gate',0,-30,1)
 vent(-5.5,.54,1.31,.55)
 bundle(-8.9,5.82,3.73,1.97)
 conduit(5.82,1.43,0,2)
 bundle(-8.84,-3.03,3.24,2.16,2,.085,'a')
 conduit(-3.03,1.62,.25,1)
 wall('gate',0,-22,-1)
 vent(-1.09,.69,1.52,.55)
 bundle(-8.92,1.54,4.32,2.51,3,.096)
 conduit(1.54,1.97,0,2)
 for side in [-1,1]:
  wall('gate',2,9*side,-side)
  entrance(-27,-23,0,2.6)
  if side==-1:bundle(-29.92,-27.87,4.03,2.1,2)
 for side in [-1,1]:
  name='switch' if side<0 else 'sluice'
  for outer in (0,1):
   wall(name if outer else 'yard',0,side*(13+outer),side if outer else -side)
   entrance(5.85*side if side>0 else -8.55,8.55 if side>0 else -5.85,0,3.5)
   if outer:
    vent(.89 if side<0 else 1.41,2.43,1.86,.51)
    # The service shed occupies almost half of this return.
    if side<0:bundle(-8.91,-.69,4.66,1.95,2)
    else:bundle(8.91,-.69,4.66,1.95,2)
    conduit(-.69,1.41,.22)
   else:
    vent(-3.1,.60,1.71,.61)
    bundle(-5.28,1.29,4.68,2.14,3,.112)
    conduit(1.29,1.6,.06,3,.1)
    bundle(5.57,3.81,5.19,2.61,2,.098,'a')
    conduit(3.81,2.07,0)
  # Both service sheds have an integral transformer grille
  for a,b,c in [(17.8,min(-9*side,-2*side),max(-9*side,-2*side)),(18.6,min(9*side,3.6*side),max(9*side,3.6*side))]:
   wall(name,0,side*a,side if a==17.8 else -side)
   x=(b+c)/2
   for u in (x-.62,x+.62):vent(u,2.68,1.02,.48)
   bundle(b+.14,c-.82,4.36,1.50,2)
   conduit(c-.82,.96,0,1)
   conduit(b+.605,4.15,0,2)
   # steel rail with cleats
   beamx(b+.04,c-.04,4.82,.087,.123,.128,'N')
   frame(x,2.92,2.96,.98,0,.068,.083,'V')
  wall(name,2,-2*side,side)
  frame(side*15.9,2.87,2.27,2.07,.0,.103,.105)
  for j in range(5):
   beamx(side*15.9-.96,side*15.9+.96,2.16+.336*j,.062,.123,.084,'V',skew=.27)
  for x in (14.61,17.19):conduit(x*side,4.27,.31,1)
  wall(name,2,3.6*side,-side)
  conduit(side*19.79,4.15,.32)
  wall('yard',2,side*9,-side)
  vent(-6.1,.55,1.83,.54)
  if side<0:vent(9.7,.61,1.66,.55)
  bundle(2.54,-8,5.68,2.6,3,.10,'s',.14)
  conduit(-8,2.06,0)
  bundle(12.91,8.53,4.89,2.28,2)
  conduit(8.53,1.74,0,1)
  # Steel portal returns abut the underside of the bridge
  beamy(2.85,3,5.624,.067,.15,.134,'N',cap=2)
  for h in [3.194,5.491]:bolt(2.85,h,.134,.031)

def build(detail=False):
 global rng,high,parts
 fixtures.clear()
 rng=random.Random(6175);high=detail
 parts={k:[] for k in geo.rooms}
 for cb in (elbows,gantry,bridge,canopy,trays,stations,service):
  cb()
  print(cb.__name__,sum(len(p[1]) for pieces in parts.values() for p in pieces),flush=True)
 return parts

def gantry():
 # Outward and inward rolled collars, running rails and stiffeners
 for side,x in ((1,-6.6),(-1,-8.15)):
  wall('yard',0,x,side)
  for y in (5.73,6.705):
   beamx(-6.9,6.9,y,.046,.077,.091,'Y')
  for z in [-6.8,-5.4,-4.49,-3.23,-1.84,-.295,.99,2.13,3.32,4.52,5.42,6.805]:
   beamy(z,6.08,6.665,.043,.094,.088,'Y',cap=1)
   bolt(z,6.56,.087,.031,'a')
   bolt(z,6.165,.087,.031,'a')
  # Upper service bus, electrical return and stand-offs
  for y in (6.833,6.949):
   hose(path([(-6.4,y,-.02),(6.4,y,-.02)]),.035,'a',10)
  for z in np.linspace(-6.3,6.3,8):
   plate(z,6.88,.065,.24,-.17,.112,'Y',.009,.008)
  wall('yard',0,(-6.85 if side==1 else -7.9),side)
  for sg in [-1,1]:
   z=sg*4.9
   for d in (-1,1):
    beamy(z+d*.413,1.397,5.59,.039,.078,.078,'Y')
   for h in (1.695,3.054,4.397,5.437):
    beamx(z-.374,z+.374,h,.038,.105,.072,'Y',cap=0)
    for u in (z-.289,z+.289):bolt(u,h,.074,.04,'a')
   beam((sg*4.348,4.91,-.246),(sg*3.665,5.595,-.246),.14,.16,'Y')
   beam((sg*4.378,4.70,-.246),(sg*3.43,5.629,-.246),.055,.167,'Y')
   for d in (-1,1):
    plate(z+d*.357,1.337,.185,.12,.0,.069,'N',.018)
    bolt(z+d*.357,1.337,.069,.039)
  # Housing around the twin hoist bearings
  wall('yard',0,-6.3 if side>0 else -8.45,side)
  frame(-1.475,5.293,2.193,.637,.002,.068,.091,'N')
  for z in (-2.206,-.739):
   hose([(z,5.297,.0),(z,5.297,.048),(z,5.297,.08),(z,5.297,.125),(z,5.297,.154)],
        [.219,.219,.163,.163,.142],'a',20,2)
   hose([(z,5.297,.154),(z,5.297,.184)],.087,'Y',8,2,True)
  for u in np.linspace(-1.843,-1.106,8):
   beamy(u,5.12,5.463,.044,.041,.085,'s',r=.006,shade='smoke')
  # Rollers and trunnions in the lower sheave
  wall('yard',0, -7. if side>0 else -7.75,side)
  hose([(-1.45,4.51,d) for d in [0,.065,.092,.117,.15]],[.254,.254,.216,.132,.113],'Y',24,2)
  hose([(-1.45,4.51,.15),(-1.45,4.51,.198)],.077,'a',8,2,True)
  for z in [-1.69,-1.21]:bolt(z,4.279,.001,.045,'a')
 # Hoses hang from the underside, outboard of the travelling saddle.
 wall('yard',1,5.65,-1)
 for x in (-7.478,-7.325):
  for za,zb,d in [(-4.33,-2.666,.49),(-.296,1.30,.62),(1.42,3.99,.42)]:
   pts=[(x,za+(zb-za)*u,.038+d*(4*u*(1-u))**.68) for u in np.linspace(0,1,36 if high else 14)]
   hose(pts,.037,'b',10,0)
 # Welded taper from swivel into a forged hook. The tip turns back in.
 wall('yard',1,3.9,-1)
 hose([(-7.375,-1.45,h) for h in (0,.06,.086,.14,.206,.31)],
      [.21,.21,.15,.15,.156,.108],'a',20,2)
 ts=np.linspace(0,1,105 if high else 38)
 pts=[];rs=[]
 for t in ts:
  angle=t*4.94
  pts.append((-7.375+.052*sin(2*angle),-1.45+.225*sin(angle),.68-.274*cos(angle)))
  rs.append(.093-.021*t-.05*t**6)
 hose([(-7.375,-1.45,.31)]+pts,[.098]+rs,'s',14,2,shade='smoke')
def bridge():
 # Top-hung hopper lights, jambs, meeting stiles. The panes are fitted separately.
 for side,x in ((-1,3.),(1,6.2)):
  wall('bridge',0,x,side)
  for h,d,w in [(2.677,.081,.095),(2.96,.048,.103),(3.845,.072,.103),(5.734,.098,.115)]:
   beamx(-6.197 if h<5 else -8.38,6.197 if h<5 else 8.38,h,d/2,w,d,'V')
  for z in (-6.05,-2.10,2.10,6.05):
   beamy(z,3.04,3.777,.04,.179,.082,'N')
   beamy(z,3.924,5.643,.051,.184,.099,'V')
   for h in (3.182,3.682,4.036,5.517):
    bolt(z,h,.082 if h<3.92 else .101,.038)
  for lo,hi in [(-5.9,-2.25),(-1.95,1.95),(2.25,5.9)]:
   # Transom stays high, keeping the tested line through the lower pane
   beamx(lo,hi,5.239,-.062,.069,.09,'V',cap=0)
   for u in (1/3,2/3):
    z=lo+(hi-lo)*u
    beamy(z,3.92,5.2045,-.062,.052,.086,'V',cap=0,r=.006)
    beamy(z,5.2735,5.65,-.062,.052,.086,'V',cap=0,r=.006)
    beamy(z,3.04,3.79,.039,.053,.073,'V')
   # Wired, opalescent fanlights above the through-view window rebate
   for j in range(3):
    a=lo+(hi-lo)*j/3+(.026 if j>0 else 0)
    b=lo+(hi-lo)*(j+1)/3-(.026 if j<2 else 0)
    beamx(a,b,5.46175,-.065,.3765,.036,'Z',r=0,cap=0,shade='glaze')
   for j in [lo+.086,hi-.086]:
    bolt(j,3.855,.09,.033)
  # Brackets supporting the canopy
  for z in (-6.322,6.322):
   beam((z*1.014,4.97,-.112),(z*1.104,5.607,-.112),.115,.154,'V')
   beamy(z,4.83,5.646,-.116,.093,.14,'V')
 wall('bridge',1,5.65,-1)
 for z in (-6.08,-2.10,2.10,6.08):
  beamx(3.535,5.679,z,.074,.155,.145,'N')
 for x in [3.459,5.751]:
  beam((x,-8.95,.191),(x,8.95,.191),.048,.121,'V')
  hose(path([(x+.017,-8.95,.10),(x+.017,8.95,.10)]),.03,'a',8,0)
 for height in (2.6,5.65):
  wall('bridge',1,height,-1)
  for z in ((-4.88,0,4.88) if height<3 else (-4.12,0,4.12)):
   # Ceiling tray accepts the light unit listed in places.json
   beamx(3.85,5.35,z,.04,.30,.078,'N')
   beamx(3.922,5.278,z,.107,.177,.055,'l',shade='coolwhite')
   for x in [3.89,5.31]:
    beam((x,z-.14,.115),(x,z+.14,.115),.063,.073,'a')
def canopy():
 wall('gate',2,5.7,-1)
 for y in (3.497,3.951):
  beamx(-26.5,-22.,y,.062,.082,.124,'N',cap=1)
 for x in (-26.349,-25.269,-24.19,-23.1,-22.186):
  beamy(x,3.541,3.91,.071,.055,.097,'N',cap=0)
  bolt(x,3.613,.12,.035);bolt(x,3.835,.12,.035)
 wall('gate',0,-26.5,-1)
 for y in (3.497,3.951):beamx(5.761,8.992,y,.061,.082,.121,'N')
 wall('gate',1,3.45,-1)
 for x in (-25.849,-24.56,-23.19):
  beam((x,5.931,.071),(x,8.935,.071),.127,.14,'N')
 # Electrical gallery over former security recess
 wall('gate',0,-22.8,-1)
 frame(-5.35,3.651,5.51,.739,0,.057,.101)
 for z in np.arange(-7.89,-2.67,.34):
  beamy(z,3.35,3.96,.05,.051,.094,'N')
 wall('gate',0,-22,-1)
 bundle(-6.9,-4.89,2.704,1.756,3)
 conduit(-4.89,1.216,0,3)
def trays():
 for s in [-1,1]:
  wall('yard',2,9*s,-s)
  for v in (6.039,6.212):
   beamx(-9.33,2.92,v,.359,.092,.053,'N',r=.006)
  for j in range(3):
   z=.087+j*.097
   hose(path([(-9.362,6.14,z),(2.968,6.14,z)]),.041,'a' if j!=1 else 'b',8)
  for x in np.linspace(-9.212,2.743,14):
   beam((x,5.959,0),(x,5.959,.437),.068,.068,'s',aim=(0,1,0),r=0,cap=2)
   beamy(x,5.993,6.273,.412,.065,.05,'s',r=0)
  for x in [-9.91,6.62]:
   wall('yard',2,(8.25 if x<0 else 8.4)*s,-s)
   beamx(x-.34,x+.34,6.309,.069,.157,.136,'N')
   for t in (-.25,.25):bolt(x+t,6.309,.137,.04)
 # Rolled edge of the crane bases
 for s in (-1,1):
  wall('yard',1,1.2,1)
  frame(-7.375,4.9*s,1.339,1.226,.001,.071,.072,'N')
  for x in [-8.007,-6.745]:
   for z in [-.561,.561]:bolt(x,4.9*s+z,.074,.042,'a')
fixtures=[]
def lightbox(x,y,length=.7,warm=True,caged=False):
 # Recessed service strips and warning lenses built into steel trim
 plate(x,y,length+.174,.283,0,.112,'a',.053,.024)
 plate(x,y,length+.084,.207,.112,.062,'s',.037,.019)
 plate(x,y,length,.131,.174,.048,'l',.028,.026,'warmwhite' if warm else 'coolwhite')
 beamx(x-length*.5-.067,x+length*.5+.067,y+.122,.191,.036,.157,'N',r=.006)
 if caged:
  for i in range(3):beamy(x+length*.33*(i-1),y-.104,y+.104,.247,.03,.033,'a',r=0)
  beamx(x-length*.5-.03,x+length*.5+.03,y-.122,.192,.036,.16,'a',r=.005)
 fixtures.append((world((x,y,.424)).tolist(),warm))
def gallery(x,y,w,h):
 # Steel subframe with wired vision panels and a lip at the sill
 frame(x,y,w,h,.0,.077,.088,'N')
 n=round(w/.773)
 for i in range(n):
  l=x-w/2+.077+(w-.154)*i/n
  r=x-w/2+.077+(w-.154)*(i+1)/n
  if i:
   beamy(l,y-h/2+.077,y+h/2-.077,.061,.055,.085,'V',cap=0)
   l+=.0275
  if i<n-1:r-=.0275
  # Glazed faces sit on a return above a blind recess
  plate((l+r)*.5,y,r-l,h-.154,.0,.05,'Z',0,0,'glass' if i%3 else 'vision')
 beamx(x-w/2-.066,x+w/2+.066,y-h/2-.032,.091,.062,.182,'V')
def stations():
 wall('gate',0,-30,1)
 lightbox(-1.48,2.901,.415,True,True)
 gallery(1.46,2.752,3.389,.81)
 wall('gate',0,-22,-1)
 lightbox(.47,3.31,.38,True,True)
 gallery(3.745,3.312,2.574,.855)
 lightbox(-5.748,2.181,.764)
 for s in (-1,1):
  wall('gate',2,9*s,-s)
  if s==-1:
   gallery(-25,4.121,4.107,1.203)
   lightbox(-25,3.255,1.035,True)
  else:
   lightbox(-28.105,2.983,.426,True,True)
  wall('yard',0,13*s,-s)
  u=7.2*s
  lightbox(u,4.183,1.08)
  if s==-1:
   gallery(-2.592,2.817,4.097,1.24)
   lightbox(-3.04,3.914,.762,True)
  else:
   gallery(-3.028,2.659,3.241,1.04)
   lightbox(-3.32,3.6,.651,False)
  wall('yard',2,9*s,-s)
  lightbox(-6.662,3.71,.404,True,True)
  lightbox(10.273,3.41,.435,True,True)
  lightbox(4.6,6.232,.916,True)
  name='switch' if s<0 else 'sluice'
  wall(name,0,14*s,s)
  lightbox(u,4.168,.778)
  lightbox(s*3.54,3.277,.552,True,True)
  wall(name,2,-2*s,s)
  lightbox(s*15.906,4.114,.64,False)
  wall(name,0,21*s,-s)
  if s<0:
   gallery(2.863,2.998,3.756,.958)
   lightbox(-1.304,2.829,.455,True,True)
   lightbox(7.947,4.135,.683)
  # Linear indicators in the fascia flanking the service door
  wall(name,0,17.8*s,s)
  lightbox(-5.5*s,3.762,.718,s>0)
  wall(name,0,18.6*s,-s)
  lightbox(6.3*s,3.762,.68,False)
def service():
 # Pressed-in sill, conduit and copper dash under hand-height windows
 for x,s in ((3.30,1),(5.90,-1)):
  wall('bridge',0,x,s)
  beamx(-6.18,6.18,3.866,.052,.064,.103,'V',r=.008)
  hose(path([(-6.18,3.232,.076),(6.18,3.232,.076)]),.037,'a',10)
  for z in np.linspace(-5.945,5.945,7):mount(z,3.232,.076,.037,.202,False)
 # Galvanised drip edges on the inclined slab
 for s in (-1,1):
  wall('yard',2,6.2*s,-s)
  beam((-3.78,.279,.016),(1.454,2.897,.016),.114,.032,'N')
  for k in range(9):
   t=(k+.46)/9
   bolt(-3.78+5.234*t,.279+2.618*t,.032,.03,'s')
 # Segmented pillar retainers and gussets
 for s in [-1,1]:
  for inward,z in [(-s,4.4*s),(s,5.4*s)]:
   wall('yard',2,z,inward)
   for a in [-7.785,-6.965]:
    beamy(a,1.37,5.603,.037,.088,.074,'Y')
   for h in (1.695,3.054,4.397,5.437):
    beamx(-7.741,-7.009,h,.035,.112,.068,'Y')
    for u in (-7.65,-7.1):bolt(u,h,.069,.036,'a')
 # Cable cleats along the shuttle guide rail
 wall('yard',1,5.65,-1)
 for x in (-8.017,-6.739):
  for lo,hi in [(-4.357,-2.624),(-.296,4.357)]:
   beam((x,lo,.048),(x,hi,.048),.057,.096,'a')
   for z in np.arange(lo+.144,hi-.061,.73):
    bolt(x,z,.096,.04,'s')
if __name__=='__main__':
 for r,l in build().items():
  print(r,len(l),sum(len(t) for v,t,u,m in l))

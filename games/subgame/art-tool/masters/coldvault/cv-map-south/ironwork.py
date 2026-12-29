"""Exposed surface profiles used in studio.py. Joint coordinates use (east,south,up)."""
FE=24
GOLD,PRIMER,INDIGO,TYRE,BRASS,VENT,TREAD,JADE=range(25,33)
def matid(c):return np.where(c<7,c,np.where(c==FE,8,np.where(c>=GOLD,9,7)))
def stock(m,u,v):
 if m<8 or m==FE:return (u/4,v/4)
 return (u/4,1-((m-GOLD if m>=GOLD else (m-H)%8)+1)/8+.009+.107*v)
def panel(p,n,m,tag='',phase=0):
 # square metric unwrap with separate 16 px padded bands for flanges and paint
 u=one(sub(p[1],p[0]));v=one(cross(n,u))
 au=[dot(q,u) for q in p];av=[dot(q,v) for q in p]
 lo,hi=min(av),max(av)
 uv=[stock(m,w+phase,t if m<8 or m==FE else (t-lo)/max(hi-lo,.00001)) for w,t in zip(au,av)]
 face(p,uv,m,n,tag)
def register(fun,span,l,h,normal,holes,m,uv=None,tag='',step=.39):
 # Sorted rectangular through-sockets for integrated saddles. Continuous skin
 lo,hi=span
 x=lo
 for a,b,c,d in sorted(holes):
  assert a>=x-.00001 and b<=hi+.00001 and c>=l and d<=h,(span,l,h,a,b,c,d,x)
  for j,k,g,t in [(x,a,l,h),(a,b,l,c),(a,b,d,h)]:
   patch(fun,(j,k),(g,t),normal,m,step,tag,uv)
  x=b
 patch(fun,(x,hi),(l,h),normal,m,step,tag,uv)
def conduit(fun,normal,a,b,h,dia,paint,saddles,off,n=16,tag='tube',trim=FE,phase=0):
 # Constant-section pipe with chamfered ferrules. A section is omitted at the
 # rear of each coupling. Four side faces take it back to a slot in the wall.
 radius=dia*.5;holes=[]
 axial=one(sub(fun(b,h),fun(a,h)));vertical=one(sub(fun(a,h+1),fun(a,h)))
 def loc(u,y,v):return add(fun(u,h+y),mul(normal,v))
 f=max(0,min(.033,radius-.0155/sin(pi/n)));shoulder=.036 if radius>.055 else .031
 curve=(tag=='tube')
 if curve:
  # Quarter bend terminating in a recessed wall coupling. Maintain a 34 mm
  # service gap at the connection, and clip the socket to the end clearance.
  off=max(off,radius+.114)
  a+=off+radius-.025;b-=off+radius-.025
  saddles=list(saddles)
  saddles[0]=max(a+.214,saddles[0]);saddles[-1]=min(b-.214,saddles[-1])
  f=0
 runs=[(a,radius-f,trim),(a+.043,radius,trim)]
 for u in saddles:
  runs.extend([(u-.14,radius,paint),(u-.101,radius+shoulder,trim),(u-.06,radius+shoulder,trim),(u-.026,radius+shoulder-.014,TYRE),(u+.026,radius+shoulder-.014,trim),(u+.064,radius+shoulder,TYRE),(u+.105,radius+shoulder,trim),(u+.144,radius,trim)])
 runs.extend([(b-.043,radius,paint),(b,radius-f,trim)])
 def section(t,r):
  return [loc(t,r*sin(2*pi*(i-.5)/n),off-r*cos(2*pi*(i-.5)/n)) for i in range(n)]
 # avoid a thin central fan by a single polygonal cap
 def cap(u,sign):
  ring=section(u,radius-f)
  panel(ring,mul(axial,sign),trim,tag+'end')
 if curve:
  for end,sg in [(a,-1),(b,1)]:
   bend=off-.034
   k=max(4,int(math.pi*.5*(bend-radius)/.0305))
   prev=section(end,radius)
   def elbow(t,j):
    w=math.tau*(j-.5)/n
    r=bend-radius*cos(w)
    return loc(end+sg*r*sin(t),radius*sin(w),.034+r*cos(t))
   for ix in range(k):
    t0=math.pi*.5*ix/k;t1=math.pi*.5*(ix+1)/k
    mid=(t0+t1)*.5
    curr=[elbow(t1,j) for j in range(n)]
    for j in range(n):
     m=(j+1)%n;angle=math.tau*j/n
     f=[prev[j],prev[m],curr[m],curr[j]]
     nn=add(mul(vertical,sin(angle)),mul(add(mul(axial,sg*sin(mid)),mul(normal,cos(mid))),-cos(angle)))
     mat=paint if ix<k-1 else FE
     uv=[stock(mat,phase+end+sg*bend*t,z if mat!=FE else z*math.tau*radius) for t,z in [(t0,j/n),(t0,(j+1)/n),(t1,(j+1)/n),(t1,j/n)]]
     face(f,uv,mat,nn,'bend')
    prev=curr
   panel(prev,mul(normal,-1),TYRE,'cap')
 else:
  cap(a,-1);cap(b,1)
 for (p,r,_),(q,R,m) in zip(runs,runs[1:]):
  sk=any(abs(p-u+.026)<.0001 for u in saddles)
  xs=seq(p,q,.396)
  if p< -21 <q and tag=='tube':
   xs=seq(p,-21,.39)+seq(-21,q,.39)[1:]

  for low,high in zip(xs,xs[1:]):
   ra=r+(low-p)/(q-p)*(R-r);rb=r+(high-p)/(q-p)*(R-r)
   ar=section(low,ra);br=section(high,rb)
   for j in range(n):
    k=(j+1)%n
    pp=[ar[j],br[j],br[k],ar[k]]
    if j==0 and sk:
     wd=.024
     roots=[loc(low,-wd,0),loc(high,-wd,0),loc(high,wd,0),loc(low,wd,0)]
     holes.append((low,high,h-wd,h+wd))
     for t,nn in enumerate([mul(vertical,-1),axial,vertical,mul(axial,-1)]):
      o=(t+1)%4
      panel([roots[t],roots[o],pp[o],pp[t]],nn,FE,tag+'foot')
     continue
    ang=2*pi*j/n
    nn=add(mul(vertical,sin(ang)),mul(normal,-cos(ang)))
    tuv=[stock(m,u+phase,t if m!=FE else t*math.tau*radius) for u,t in [(low,j/n),(high,j/n),(high,(j+1)/n),(low,(j+1)/n)]]
    face(pp,tuv,m,nn,tag if r==R else tag+'join')
 return holes
def gang(fun,normal,span,heights,saddles,m=W,low=0,high=1,tag='tube',uv=None):
 bounds=[low]+[(p[0]+q[0])*.5 for p,q in zip(heights,heights[1:])]+[high]
 for i,(h,d,finish,offset,n) in enumerate(heights):
  holes=conduit(fun,normal,span[0]+.054,span[1]-.054,h,d,finish,saddles,offset,n,tag,phase=i*.51)
  register(fun,span,bounds[i],bounds[i+1],normal,holes,m,uv=uv)
def raceway():
 # Red, blue and ochre code stays in order through both changes in grade.
 # The pipe profiles are sheared in elevation along the original 1:2 slope.
 def surface(u,t):return (u,20,t-2.5+max(0,u+21)*.5)
 low=.76;high=1.88
 normal=(0,-1,0)
 levels=[(.948,.20,GOLD,.205,16),(1.301,.214,INDIGO,.205,16),(1.656,.222,PRIMER,.205,16)]
 for i,(h,d,c,off,n) in enumerate(levels):
  # split wall at change in slope
  hs=conduit(surface,normal,-26.88,-16.12,h,d,c,[-26.36,-24.6,-22.6,-21.22,-20.24,-18.6,-16.6],off,n,phase=.43*i)
  for u,v in [(-27,-21),(-21,-19),(-19,-16)]:
   register(surface,(u,v),[low,1.12,1.48][i],[1.12,1.48,high][i],normal,[r for r in hs if u<r[0]<v],W,lambda u,t:(u/4,surface(u,t)[2]/4))
def ceiling(a,b,c,d,h,ax):
 # Exposed ladder tray and insulated high-voltage feeds
 def surf(u,t):return (t,u,h) if ax==0 else (u,t,h)
 p,q=(a,b) if ax==0 else (c,d)
 start,end=(c,d) if ax==0 else (a,b)
 n=(0,0,-1)
 mid=p+.68
 for u,v,m in [(p,mid-.31,C),(mid-.31,mid-.22,B),(mid+.22,mid+.31,B),(mid+.31,q,C)]:
  patch(surf,(start,end),(u,v),n,m)
 marks=seq(start+.36,end-.36,1.65)
 gang(surf,n,(start,end),[(mid-.135,.087,TYRE,.121,8),(mid+.059,.083,BRASS,.121,8)],marks,FE,mid-.22,mid+.22,'cable')
def framed(fun,normal,u,v,design,core,tag='',uv=None):
 # inset profiles, depths in metres. Each loop shares its edges with the last
 a,b=u;l,h=v
 def corners(inset,depth):
  return [add(fun(x,y),mul(normal,depth)) for x,y in [(a+inset,l+inset),(b-inset,l+inset),(b-inset,h-inset),(a+inset,h-inset)]]
 prev=corners(0,0)
 for inset,depth,m in design:
  p=corners(inset,depth)
  for j in range(4):
   k=(j+1)%4
   segment=[prev[j],prev[k],p[k],p[j]]
   panel(segment,normal,m,tag)
  prev=p
 if tag=='sash':
  sash(fun(a,l)[0],a+inset,b-inset,l+inset,h-inset,normal[0])
  return
 patch(lambda x,y:add(fun(x,y),mul(normal,depth)),(a+inset,b-inset),(l+inset,h-inset),normal,core,.38,tag,uv)
def glazing(ax,k,a,b,l,r,s,tag):
 n=norm(ax,s)
 def surf(u,t):return (k,u,t) if ax==0 else (u,k,t)
 if b-a<.35 or r-l<.28:
  patch(surf,(a,b),(l,r),n,B);return
 spans=seq(a,b,1.72)
 for j,(p,q) in enumerate(zip(spans,spans[1:])):
  if k in (10.6,13.6,15.35):mat=JADE if j%3!=1 else L
  else:mat=L
  office=(ax==0 and k in (10.6,13.6) and abs(a-18.36)<.001)
  framed(surf,n,(p,q),(l,r),[(.039,.026,FE),(.081,.026,INDIGO),(.121,0 if office else -.026,FE)],mat,'sash' if office else 'panes')
def louvres(ax,k,a,b,l,r,s,tag):
 # Recessed aluminium blades folded from a continuous sheet
 n=norm(ax,s)
 def pt(x,y,t=0):return (k+s*t,x,y) if ax==0 else (x,k+s*t,y)
 count=max(1,round((r-l)/.154));pitch=(r-l)/count
 for i in range(count):
  y=l+pitch*i
  for j,(t1,d1,t2,d2,m) in enumerate([(0,0,.26,-.026,TYRE),(.26,-.026,.78,.027,FE),(.78,.027,1,0,INDIGO)]):
   lo=y+pitch*t1;hi=y+pitch*t2
   def surface(x,z):
    w=min(1,(x-a)/.05,(b-x)/.05)
    return pt(x,z,w*(d1+(d2-d1)*(z-lo)/(hi-lo)))
   for p,q in [(a,a+.05),(a+.05,b-.05),(b-.05,b)]:patch(surface,(p,q),(lo,hi),n,m,.39,'blade')
def drawbridge(a,b,n,fun,coats,m):
 # recessed cleats crossing the ramp width
 for u,v,layer in coats:
  def surf(x,y):
   h=min(.024,max(0,min((x-u)*.65,(v-x)*.65)),(y-a)*.64,(b-y)*.64)
   return add(fun(x,y),mul(n,h))
  for p,q in [(u,u+.038),(u+.038,v-.038),(v-.038,v)]:
   for c,d in [(a,a+.04),(a+.04,b-.04),(b-.04,b)]:
    patch(surf,(p,q),(c,d),n,layer if p==u+.038 else FE,.39)
def rotor(ax,k,s,mid,h,size,style=0):
 # invariant opening and pivot. A scroll of eight curved fan blades is embossed
 # in the intake. The drill face uses a bolted bronze locking ring.
 goal=ax==1 and k==21
 n=48
 normal=norm(ax,s)
 def point(r,d,i,twist=0,square=False):
  angle=math.tau*(i/n+twist)
  u,v=cos(angle),sin(angle)
  if square:r/=max(abs(u),abs(v))
  x,y=mid+u*r,h+v*r
  return (k+s*d,x,y) if ax==0 else (x,k+s*d,y)
 def surface(r,d,t=0,sq=False):return [point(r,d if type(d)!=list else d[j],j,t,sq) for j in range(n)]
 def join(p,q,m,bolts=0,tag='ring'):
  for i in range(n):
   j=(i+1)%n
   mm=m if type(m)!=list else m[i]
   f=[p[i],p[j],q[j],q[i]]
   u,v=i*2/n,j*2/n
   if mm==M or mm==FE:uv=[(pt[1-ax]/4,pt[2]/4) for pt in f]
   else:uv=[stock(mm,a,b) for a,b in [(4*u,1),(4*v,1),(4*v,0),(4*u,0)]]
   face(f,uv,mm,normal,'stud' if bolts and i%bolts==0 else tag)
 p=surface(size,0,0,True)
 accent=BRASS if goal else (GOLD if style else PRIMER)
 for r,d,m,bolts in [(.961,0,M,0),(.913,-.005,FE,0),(.813,-.005,accent,4),(.778,-.015,FE,0),(.727,-.028,TYRE,0)]:
  q=surface(r*size,d)
  join(p,q,m,bolts);p=q
 if goal:
  for r,d,m,b in [(.69,-.005,BRASS,0),(.595,-.005,INDIGO,6),(.55,0,FE,0),(.409,0,M,0),(.366,-.005,BRASS,0),(.277,-.005,INDIGO,9),(.235,-.004,TYRE,0)]:
   q=surface(r*size,d)
   join(p,q,m,b);p=q
  # deeply recessed quadrant lock
  handwheel(p,mid,k,h,s)
 else:
  for r,t in [(.678,0),(.55,.01),(.412,.023),(.318,.033)]:
   depth=[[-.028,-.027,.021,.026,.01,-.008][j%6] for j in range(n)]
   q=surface(r*size,depth,t)
   join(p,q,[(TYRE,INDIGO,FE,FE,FE,VENT)[j%6] for j in range(n)],tag='impeller')
   p=q
  for r,d,m in [(.279,.027,accent),(.243,.023,FE)]:
   q=surface(r*size,d,.033)
   join(p,q,m)
   p=q
  panel(p,normal,INDIGO,'bearing')
def hardware(g):
 # Replace selected webs with a through ring and low domed stud. The cap
 # shares the source patch boundary so no back polygons or decals are needed.
 count=len(g)
 for j in range(count):
  pts,us,m,tag=g[j]
  if len(pts)!=4 or (tag=="roof" and j%3==1):continue
  if tag!='stud' and not (m in (vert(B),B,D,vert(D)) and tag not in ('pier','jamb','shutter','canopy','pressed','tube','panes','ring','tubejoin','blade','cable','roll')):continue
  p,q,r,s=pts
  w,h=dist(p,q),dist(p,s)
  if min(w,h)<.157 and tag!='stud':continue
  if min(w,h)<.069 or max(w,h)>1.31:continue
  if tag!='stud' and max(w,h)<.24:continue
  n=one(cross(sub(q,p),sub(s,p)))
  if abs(dot(sub(p,r),n))>.0001:continue
  o=mix(mix(p,q,.5),mix(r,s,.5),.5);miduv=mix(mix(us[0],us[1],.5),mix(us[2],us[3],.5),.5)
  u=one(sub(q,p));v=one(cross(n,u))
  # octagon flanked by a mitred square
  radius=min(.058,min(w,h)*.43)
  if radius<.0579 and tag!='stud':continue
  if radius<.047:continue
  prefix='roof' if tag=='roof' else 'fastener'
  ring=[];ringuv=[]
  for i in range(8):
   t=math.tau*i/8-math.pi*.75
   a,b=cos(t)*radius,sin(t)*radius
   ring.append(add(add(o,mul(u,a)),mul(v,b)))
   ringuv.append(add(add(miduv,mul(sub(us[1],us[0]),a/w)),mul(sub(us[-1],us[0]),b/h)))
  for i in range(4):
   k=(i+1)%4
   for ip,iq,iy,uvp,uvq,uvy in [(pts[i],pts[k],ring[2*i+1],us[i],us[k],ringuv[2*i+1]),(pts[k],ring[2*k],ring[2*i+1],us[k],ringuv[2*k],ringuv[2*i+1]),(pts[i],ring[2*i+1],ring[2*i],us[i],ringuv[2*i+1],ringuv[2*i])]:
    face([ip,iq,iy],[uvp,uvq,uvy],m,n,prefix)
  # Preserve .03 m between ring vertices at the crown
  top=[add(mix(o,a,.04/radius),mul(n,.032 if tag=='stud' else .026)) for a in ring]
  for i in range(8):
   k=(i+1)%8
   panel([ring[i],ring[k],top[k],top[i]],n,FE,prefix)
  panel(top,n,BRASS if tag=='stud' else FE,prefix)
  g[j]=None
 g[:]=[row for row in g if row is not None]
def cage_panel(k,a,b,s):
 # Expanded metal set into pressed returns. Four chamfered facets form the
 # edge of each perforation in the blind grille. Security backing is opaque.
 n=(s,0,0)
 def point(u,v,t=0):return (k+t*s,u,v)
 l,h=1.13,2.52
 xs=seq(a,b,.161);ys=seq(l,h,.159)
 for u,v in zip(xs,xs[1:]):
  for p,q in zip(ys,ys[1:]):
   corners=[point(u,p),point(v,p),point(v,q),point(u,q)]
   base=[point(u+.031,p+.031,-.028),point(v-.031,p+.031,-.028),point(v-.031,q-.031,-.028),point(u+.031,q-.031,-.028)]
   for j in range(4):
    t=(j+1)%4
    panel([corners[j],corners[t],base[t],base[j]],n,FE,'grille')
   panel(base,n,TYRE,'lattice')
def handwheel(p,mid,k,h,s):
 # Spur coupling and one-piece three spoke cast bronze rim.
 # Triangulate a square drive through the lock plate, then expand to twelve
 # sides beyond the gasket. The hub and rim share each radial arm.
 axis=(0,s,0)
 def point(radius,t,depth):
  return (mid+radius*cos(t),k+s*depth,h+radius*sin(t))
 def radial(t):return (cos(t),0,sin(t))
 def ortho(t):return (-sin(t),0,cos(t))
 def capring(na,r,dep,phase):
  return [point(r,math.tau*(j+phase)/na,dep) for j in range(na)]
 p0=capring(4,.034,-.004,.5)
 # two annuli with quad-to-multiple-of-four transitions
 def fan(a,b,n,m,tag):
  direction=mul(axis,-1) if n==3 else axis
  for j in range(4):
   k=(j+1)%4;i=j*n
   for r in range(i,i+n):
    panel([a[j if r-i<n//2 else k],b[r],b[(r+1)%len(b)]],direction,m,tag)
   panel([a[j],a[k],b[i+n//2]],direction,m,tag)
 fan(p0,p[6:]+p[:6],12,BRASS,'lock')
 inner=capring(12,.062,.057,.5)
 # align diagonal vertex of square with nearest index
 fan(p0,inner[1:]+inner[:1],3,FE,'lock')
 brackets=[]
 for rad,d,m in [(.063,.099,FE),(.107,.143,BRASS),(.107,.191,INDIGO),(.081,.221,BRASS)]:
  q=capring(12,rad,d,.5)
  for j in range(12):
   f=[inner[j-1],inner[j],q[j],q[j-1]]
   if d==.191 and j%4==0:brackets.append(f)
   else:panel(f,radial(math.tau*j/12),m,'boss')
  inner=q
 panel(inner,axis,FE,'boss')
 rings=[]
 n=36
 for i in range(n):
  t=math.tau*(i-.5)/n
  ring=[]
  for j in range(6):
   w=math.tau*(j+.5)/6
   ring.append(point(.338+.042*cos(w),t,.167+.042*sin(w)))
  rings.append(ring)
 for i in range(n):
  t=math.tau*i/n
  for j in range(6):
   w=math.tau*(j+1)/6
   nxt=(i+1)%n
   f=[rings[i][j],rings[nxt][j],rings[nxt][(j+1)%6],rings[i][(j+1)%6]]
   if j==2 and i%12==0:
    stem=brackets[i//12]
    top=f[::-1]
    for b,nn in enumerate((mul(axis,-1),ortho(t),axis,mul(ortho(t),-1))):
     c=(b+1)%4
     panel([stem[b],stem[c],top[c],top[b]],nn,BRASS,'spoke')
   else:panel(f,add(mul(radial(t),cos(w)),mul(axis,sin(w))),BRASS,'wheel')
def sash(k,a,b,l,h,s):
 # Partly open wired-glass jalousie. Slot centres stay within 27 mm of
 # the tested plane. The returning edges form the inside of the same wall.
 d=k-s*.037
 n=(s,0,0)
 pitch=(h-l-.052)/6.
 for j in range(7):
  y=l+j*pitch
  xy(min(k,d),max(k,d),a,b,y,FE)
  xy(min(k,d),max(k,d),a,b,y+.052,INDIGO,-1)
  for t,side in ((a,1),(b,-1)):
   zw(t,min(k,d),max(k,d),y,y+.052,side,FE)
  if j<6:
   # continuous mesh of small wires within the cast safety glazing
   for x,side in [(k,s),(d,-s)]:
    patch(lambda u,t:(x,u,t),(a,b),(y+.052,y+pitch),(side,0,0),JADE,.39,'panes',uv=lambda u,t:stock(JADE,u,.08+(t-l)*1.31))
def booth():
 # The two opposing windows look into one room. Top and bottom rails of the
 # sash terminate directly in these four internal walls.
 a,b=10.637,13.563
 c,d=18.24,21.72
 l,h=.38,4.11
 for x,s in [(a,1),(b,-1)]:
  for lo,hi in [(l,2.791),(3.399,h)]:
   bands(0,x,c,d,lo,hi,s,[(1.59,M),(1.81,I),(2.64,W),(2.791,FE),(3.49,FE),(h,C)])
  for u,v in [(c,18.481),(19.854,20.096),(21.469,d)]:
   xw(x,u,v,2.791,3.399,s,vert(B))
 for z,side in [(c,1),(d,-1)]:
  bands(1,z,a,b,l,h,side,[(.56,M),(1.59,W),(1.81,I),(2.55,C),(2.77,B),(3.72,L),(h,C)])
 xy(a,b,c,d,l,F)
 for z,q,m in [(c,19.71,C),(19.71,19.85,B),(19.85,20.19,L),(20.19,20.33,B),(20.33,d,C)]:
  xy(a,b,z,q,h,m,-1)

import bpy,bmesh,os,sys,math,json
import numpy as np
from math import sin,cos,pi,sqrt,atan2,radians,asin
from mathutils import Vector
from collections import Counter
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
T=2*pi
charts=json.load(open('tmp/charts.json'))
def uv(tex,a,b):
 name,w,h,x,y,dx,dy=charts[tex]
 return ((x+a*dx)/w,1-(y+b*dy)/h)
class Mesh:
 def __init__(self):
  self.vertices=[];self.idx={};self.faces=[];self.info=[];self.stats=Counter()
 def vertex(self,p):
  key=tuple(round(k,6) for k in p)
  if key not in self.idx:
   self.idx[key]=len(self.vertices);self.vertices.append(tuple(p))
  return self.idx[key]
 def face(self,points,tex,coords,flip=False):
  idx=[self.vertex(p) for p in points]
  assert len(set(idx))==len(points),(tex,points)
  if flip:idx=idx[::-1];coords=coords[::-1]
  self.faces.append(idx);self.info.append((tex,coords))
  self.stats[category]+=len(idx)-2
 def build(self,objname,meshname):
  me=bpy.data.meshes.new(meshname)
  me.from_pydata(self.vertices,[],self.faces)
  obj=bpy.data.objects.new(objname,me)
  bpy.context.collection.objects.link(obj)
  tex=me.uv_layers.new()
  mats={}
  for p,(key,points) in zip(me.polygons,self.info):
   sheet=charts[key][0]
   if sheet not in mats:
    mats[sheet]=len(mats)
    m=bpy.data.materials.new(('lit_shine' if objname=='hard-light' else 'solid')+'_'+sheet)
    m.use_nodes=True
    n=m.node_tree.nodes.new('ShaderNodeTexImage')
    n.image=bpy.data.images.load(os.path.abspath('tmp/'+sheet+'.jpg'),check_existing=True)
    m.node_tree.links.new(n.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(m)
   p.material_index=mats[sheet]
   for i,(a,b) in zip(p.loop_indices,points):tex.data[i].uv=uv(key,a,b)
  bm=bmesh.new()
  bm.from_mesh(me)
  bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4 and f.calc_area()<.02],quad_method="BEAUTY")
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  for e in bm.edges:
   if e.is_manifold:e.smooth=e.calc_face_angle()<.68
  for f in bm.faces:f.smooth=True
  print(objname,sum(self.stats.values()),dict(self.stats),'boundary',sum(e.is_boundary for e in bm.edges),'multi',sum(len(e.link_faces)>2 for e in bm.edges))
  bm.to_mesh(me);bm.free()
  me.update()
  return obj
hard=Mesh();bulbs=Mesh()
M=hard
def face(*a,**kw):M.face(*a,**kw)
def rect(p,k,a=0,b=0,c=1,d=1):
 face(p,k,[(a,b),(c,b),(c,d),(a,d)])
def circle(p,A,B,r,n,phase=0):
 return [p+r*(A*cos(T*i/n+phase)+B*sin(T*i/n+phase)) for i in range(n)]
def cap(r,k,s=.5,phase=0,swap=False):
 n=len(r)
 face(r,k,[(.5+s*cos(T*i/n+phase),.5+s*sin(T*i/n+phase)*(-1 if swap else 1)) for i in range(n)])
def strip(r0,r1,k,a=0,b=1,flip=False,span=(0,1),skip=()):
 n=len(r0)
 for i in range(n):
  if i in skip:continue
  j=(i+1)%n
  t=span[0]+(span[1]-span[0])*i/n;u=span[0]+(span[1]-span[0])*(i+1)/n
  pts=[r0[i],r0[j],r1[j],r1[i]]
  if flip:rect(pts,k,t,a,u,b)
  else:face(pts,k,[(a,t),(a,u),(b,u),(b,t)])
def disk(r0,r1,k,a,b,phase=0):
 n=len(r0)
 for i in range(n):
  j=(i+1)%n
  face([r0[i],r0[j],r1[j],r1[i]],k,[(.5+f*cos(T*z/n+phase),.5+f*sin(T*z/n+phase)) for f,z in [(a,i),(a,j),(b,j),(b,i)]])
def loft(p,D,A,B,n,profile,k,flip=False,start=None,phase=0):
 for z,r,u in profile:
  curr=circle(p+D*z,A,B,r,n,phase)
  if start is None:first=curr
  else:strip(start,curr,k,last,u,flip)
  start=curr;last=u
 return first,curr
# Panel returns and cut-outs are part of the surfaces they meet.
holes={1:[],-1:[]}
feet={1:[],-1:[]}
def panel(boundary,apertures,project,unproject,chart,key):
 from mathutils.geometry import delaunay_2d_cdt
 points=[];rings=[]
 for loop in [boundary]+apertures:
  rings.append(list(range(len(points),len(points)+len(loop))))
  points.extend(V(project(q)) for q in loop)
 pts,es,tri,vmap,emap,fmap=delaunay_2d_cdt(points,[],rings,0,1e-6)
 for polygon,sources in zip(tri,fmap):
  new=[pts[i] for i in polygon]
  cx,cy=sum(new,V((0,0)))/3
  def inside(ids):
   verts=[points[i] for i in ids]
   return sum((a.y>cy)!=(b.y>cy) and cx<a.x+(cy-a.y)*(b.x-a.x)/(b.y-a.y) for a,b in zip(verts,verts[1:]+verts[:1]))%2
  if any(inside(loop) for loop in rings[1:]):continue
  face([unproject(*p) for p in new],key,[chart(*p) for p in new])
def stage():
 global category
 category='masonry'
 for side in [1,-1]:
  # floor stops cleanly at the bearing faces of the parapet
  def fl(x,y):return (x*side,y*side,0)
  for x0,x1 in [(-4.494,-4.45),(-4.15,4.15),(4.45,4.494)]:
   a,b=.5+x0/8.988,.5+x1/8.988
   bound=[fl(x0,0),fl(x1,0)]
   if x1!=4.494:bound.append(fl(x1,6.985 if side==1 else .5))
   bound.extend([fl(x1,7.4835),fl(x0,7.4835)])
   if x0!=-4.494:bound.append(fl(x0,6.985 if side==1 else .5))
   panel(bound,holes[side] if x0==-4.15 else [],lambda p:(p[0]*side,p[1]*side),fl,lambda x,y:(.5+x/8.988,y/7.494),'floor')
  for x0,x1 in zip([-4.494,-4.45,-4.15,4.15,4.45],[-4.45,-4.15,4.15,4.45,4.494]):
   rect([fl(x0,7.4835),fl(x1,7.4835),fl(x1,7.494),fl(x0,7.494)],'floor',.5+x0/8.988,7.4835/7.494,.5+x1/8.988,1)
   a,b=V(fl(x0,7.494)),V(fl(x1,7.494))
   rect([a,b,b-Z*.1,a-Z*.1],'sill',.5+x0/8.988,0,.5+x1/8.988,1)
  for y0,y1 in zip([-7.494,-7.4835,0,7.4835],[-7.4835,0,7.4835,7.494]):
   a,b=V(fl(4.494,y0)),V(fl(4.494,y1))
   rect([a,b,b-Z*.1,a-Z*.1],'sill',(y0+7.494)/14.988,0,(y1+7.494)/14.988,1)
  # courses keyed into a stepped running-bond end. The long faces share all vertices.
  def w(a,y,z):return (side*(4.15+a),y,z)
  for row in range(5):
   za=.25*row;zb=za+.25 if row!=4 else 1.2475
   y0=-7.985 if row%2 else -7.4835
   y1=6.985 if row%2 else 7.4835
   zlist=[(za,.0), (zb,.0)] if row!=4 else [(za,0),(1.218,0),(zb,.022)]
   for (lo,fil0),(hi,fil1) in zip(zlist,zlist[1:]):
    for o in (0,1):
     a,b=fil0 if not o else .3-fil0,fil1 if not o else .3-fil1
     for j,(yst,ye) in enumerate([(-7.985,-.5),(-.5,7.4835)]):
      cuts=[y for y in [y0,-7.4835,-.5,6.985,y1] if yst<=y<=ye and y0<=y<=y1]
      cuts=sorted(set(cuts))
      for l,h in zip(cuts,cuts[1:]):
       k=('outside' if o else 'wall')+str(j)
       openings=[loop for cy,cz,loop in feet[side] if not o and l<cy<h and lo<cz<hi]
       bound=[w(b,l,hi),w(b,h,hi),w(a,h,lo),w(a,l,lo)]
       if row==0 and l<0<h:bound.insert(3,w(a,0,lo))
       if openings or len(bound)>4:
        panel(bound,openings,lambda p:(p[1],p[2]),lambda y,z:w(a,y,z),lambda y,z:((y-yst)/(ye-yst),1-z/1.2475),k)
       else:rect(bound,k,(l-yst)/(ye-yst),1-hi/1.2475,(h-yst)/(ye-yst),1-lo/1.2475)
    for y in (y0,y1):rect([w(fil1,y,hi),w(.3-fil1,y,hi),w(.3-fil0,y,lo),w(fil0,y,lo)],'wallcap',0,(zb-hi)/.25,1,(zb-lo)/.25)
   if row!=4:
    for l,h in [(-7.985,-7.4835),(6.985,7.4835)]:
     rect([w(0,l,zb),w(0,h,zb),w(.3,h,zb),w(.3,l,zb)],'edge',0,0,.055,.333)
  for j,(l,h) in enumerate([(-7.4835,-.5),(-.5,6.985),(6.985,7.4835)]):
   rect([w(.022,l,zb),w(.022,h,zb),w(.278,h,zb),w(.278,l,zb)],'coping'+str(min(j,1)),(l+7.4835 if not j else l+.5)/8,0,(h+7.4835 if not j else h+.5)/8,1)
def tee(P,D,r,n,k,along,L,R,theta,rad):
 # The branch grows out of a window in the barrel. The ten-sided mouth
 # rolls into a forged socket, then into the narrower mating stem.
 c=round((theta+.25)*n)
 H=Z*cos(theta*T)+D*sin(theta*T)
 E=D*cos(theta*T)-Z*sin(theta*T)
 skip=[i%n for i in range(c-2,c+2)]
 strip(L,R,k,*along,skip=skip)
 outside=[L[i%n] for i in range(c-2,c+3)]+[R[i%n] for i in range(c+2,c-3,-1)]
 ph=.7*T
 A=Y*cos(ph)+E*sin(ph);B=Y*sin(ph)-E*cos(ph)
 throat=[]
 for i in range(10):
  point=rad*(A*cos(T*i/10)+B*sin(T*i/10))
  throat.append(P+point+H*sqrt(r*r-point.dot(E)**2))
 uv0=[(0,i*.25) for i in range(5)]+[(1,1-i*.25) for i in range(5)]
 uv1=[(.5+.287*cos(ph-i*T/10),.5+.287*sin(ph-i*T/10)) for i in range(10)]
 for i in range(10):
  j=(i+1)%10
  face([outside[i],outside[j],throat[j],throat[i]],'saddle'+str({0:0,.25:1,-.25:2}[theta]),[uv0[i],uv0[j],uv1[j],uv1[i]])
 lip=circle(P+H*(r+.019),A,B,rad*.97,10)
 strip(throat,lip,'collar',.10,.33)
 return P+H*(r+.019),H,A,B,lip
def plumbing():
 global category
 for side in (-1,1):
  D=-side*X
  connections={}
  for key,x,z,r,n in [(0,3.2,2.5,.16,16),(1,3.85,.45,.13,12),(2,3.85,.85,.09,12)]:
   category='barrels'
   base=X*side*x+Z*z
   k='tube'+str(key)
   def ring(y,a):return circle(base+Y*y,-D,Z,a,n)
   l=ring(-7,r*.91)
   cap(l,'hub',.499)
   prev=ring(-6.979,r)
   strip(l,prev,'collar',.7,.27)
   for cy in (-5.2,-2.6,0,2.6,5.2,7.06):
    end=cy-.081
    start=max(-6.979,cy-2.519) if cy!=7.06 else 5.281
    outlets=[]
    if key==0:outlets=[(-3.9,-.25,.097),(3.9,-.25,.097)]
    if key==2:outlets=[(-3.9,0,.078),(3.9,0,.078),(-1.3,0,.053),(1.3,0,.053),(-2.05,.25,.058),(.55,.25,.058)]
    a=0
    for y,theta,rad in sorted(outlets):
     if not start<y<end:continue
     h=rad*1.47
     L,R=ring(y-h,r),ring(y+h,r)
     b=(y-h-start)/(end-start);e=(y+h-start)/(end-start)
     strip(prev,L,k,a,b)
     connections[(key,y)]=tee(base+Y*y,D,r,n,k,(b,e),L,R,theta,rad)
     prev=R;a=e
    l=ring(end,r)
    strip(prev,l,k,a,1)
    prev=l
    if cy<7:
     category='unions';u=0
     for offset,scale,w in [(-.080,1.20,.13),(-.061,1.30,.305),(.061,1.30,.695),(.080,1.20,.87),(.081,1,1)]:
      b=ring(cy+offset,r*scale)
      if key!=0 and offset==.061:
       strip(prev,b,'collar',u,w,skip=[11,0])
       rim=[prev[-1],prev[0],prev[1],b[1],b[0],b[-1]]
       for depth,width,height in [(.197,.040,.034),(.276,.041,.033),(.30,.068,.043)]:
        q=base+cy*Y-D*depth
        pad=[q+i*width*Y+j*height*Z for i,j in [(-1,-1),(-1,0),(-1,1),(1,1),(1,0),(1,-1)]]
        strip(rim,pad,'mount',.15,.95);rim=pad
       feet[side].append((cy,z,pad))
      else:strip(prev,b,'collar',u,w)
      prev=b;u=w
     category='barrels'
   l=ring(7,r*.91)
   strip(prev,l,'collar',.27,.7)
   cap(l,'hub',.499)
  for y in (-3.9,3.9):
   category='elbows'
   p,H,A,B,row=connections[2,y]
   q,h,U,W,dest=connections[0,y]
   # elbow with a rolled bead at the foot and socket at the crown
   for z,r,a,b in [(1.005,.086,.31,.72),(1.023,.075,.72,1)]:
    curr=circle(p+Z*(z-p.z),A,B,r,10);strip(row,curr,'collar',a,b);row=curr
   center=p+Z*(2.265-p.z)+D*.235
   def turn(phi):
    E=D*cos(phi)-Z*sin(phi)
    return [center-.235*E+.075*(Y*cos(.7*T-i*T/10)+E*sin(.7*T-i*T/10)) for i in range(10)]
   end=turn(0)
   strip(row,end,'tube3',0,.679)
   row=end
   for j in range(1,7):
    end=turn(j*pi/12)
    strip(row,end,'tube3',.679+.037*(j-1),.679+.037*j)
    row=end
   near=[q-D*.044+.075*(Y*cos(.7*T-i*T/10)-Z*sin(.7*T-i*T/10)) for i in range(10)]
   strip(row,near,'tube3',.901,1)
   # upper saddle points outwards, so the two angular orders reverse
   dest=[dest[(14-i)%10] for i in range(10)]
   strip(near,dest,'collar',0,.68)
  if connections:
   for y in [-1.3,1.3]:gauge(D,y,connections[2,y])
   for y in [-2.05,.55]:valve(D,y,connections[2,y])
def lamps():
 global M,category
 category='pendants'
 for x in [-2.3,2.3]:
  for y in [-3.4,3.4]:
   p=X*x+Y*y
   a,b=loft(p,Z,X,Y,8,[(2.864,.014,1),(3.4,.014,0)],'rope',True)
   cap(b,'rope',.3)
   profile=[(2.864,.032,0),(2.844,.046,.10),(2.824,.045,.15),(2.804,.076,.207),(2.792,.103,.246),(2.769,.148,.373),(2.726,.184,.543),(2.673,.217,.715),(2.666,.238,.755),(2.648,.24,.839),(2.639,.224,.884),(2.672,.097,.981),(2.68,.056,1)]
   first,end=loft(p,Z,X,Y,20,profile[:-1],'shade',True)
   strip(end,circle(p+Z*2.68,X*.9510565,Y,.056,20),'shade',.981,1,True)
   # cord enters the finial
   def adapter(a,b):
    i=j=0;n=len(a);m=len(b)
    while i<n or j<m:
     if (i+1)/n<(j+1)/m:
      face([a[i%n],a[(i+1)%n],b[j%m]],'bronze',[(.68,.36),(.84,.36),(.81,.51)])
      i+=1
     else:
      face([a[i%n],b[(j+1)%m],b[j%m]],'bronze',[(.68,.36),(.84,.36),(.81,.51)])
      j+=1
   adapter(a,first)
   M=bulbs
   row=None
   for z,r,t in [(2.68,.056,0),(2.643,.093,.21),(2.594,.100,.444),(2.548,.087,.663),(2.519,.060,.82),(2.505,.035,.94)]:
    curr=circle(p+Z*z,X*.9510565,Y,r,20)
    if row is not None:strip(row,curr,'bulb',old,t,True)
    row=curr;old=t
   for j in range(20):
    face([row[j],row[(j+1)%20],p+Z*2.50],'bulb',[(j/20,.94),((j+1)/20,.94),((j+.5)/20,1)])
   M=hard
def build():
 plumbing();lamps()
 wood();stage()
 hard.build('hard','hard')
 bulbs.build('hard-light','hard.001')
def bridge(a,b,k,u,v):
 # Annular transition between two different radial resolutions
 n=len(a);m=len(b);i=j=0
 while i<n or j<m:
  p=[a[i%n],b[j%m]];tex=[(u,i/n),(v,j/m)]
  ca=(i+1)/n;cb=(j+1)/m
  if cb<=ca+1e-7:
   j+=1;p.append(b[j%m]);tex.append((v,j/m))
  if ca<=cb+1e-7:
   i+=1;p.append(a[i%n]);tex.append((u,i/n))
  face(p,k,tex)
def gauge(D,y,src):
 global category
 category='pressure'
 p,H,A,B,row=src
 for z,r,a,b,k in [(1.004,.054,.3,.72,'collar'),(1.026,.035,.72,1,'collar'),(1.213,.035,.23,.03,'stem')]:
  curr=circle(p+(z-p.z)*Z,A,B,r,10)
  strip(row,curr,k,a,b);row=curr
 center=p+(1.213-p.z)*Z+D*.107
 for j in range(1,6):
  phi=j*pi/10
  E=D*cos(phi)-Z*sin(phi)
  curr=[center-.107*E+.035*(Y*cos(.7*T-i*T/10)+E*sin(.7*T-i*T/10)) for i in range(10)]
  strip(row,curr,'stem',.05,.278);row=curr
 # work around the instrument with image up aligned to world up
 C=-D*3.85+Y*y+Z*1.32
 A=(-D).cross(Z)
 sign=round(A.dot(Y))
 row=[row[((7 if sign==1 else 2)-i*sign)%10] for i in range(10)]
 new=circle(C+.117*D,A,-Z,.061,30)
 bridge(row,new,'bronze',0,.19)
 back=circle(C+.117*D,A,-Z,.156,30)
 disk(new,back,'hub',.17,.48)
 row=back
 for offset,r,u,v in [(.14,.186,.22,.48),(.176,.189,.48,.61),(.185,.2,.61,.82),(.207,.2,.82,.99)]:
  curr=circle(C+D*offset,A,-Z,r,30)
  strip(row,curr,'bronze',u,v);row=curr
 for z,r,r0 in [(.219,.184,.2),(.219,.173,.184),(.21,.161,.173)]:
  curr=circle(C+D*z,A,-Z,r,30)
  disk(row,curr,'dial',r0*2.5,r*2.5)
  row=curr
 cap(row,'dial',.4025)
def valve(D,y,src):
 global category
 category='valves'
 p,H,A,B,row=src
 for length,r,a,b,k in [(.039,.061,.33,.7,'collar'),(.055,.035,.7,1,'collar'),(.084,.033,.03,.3,'stem')]:
  curr=circle(p+H*length,A,B,r,10)
  strip(row,curr,k,a,b);row=curr
 C=-D*3.62+Y*y+Z*.85
 A=Z;B=Y
 # order at tee is Y*cos(phi)-Z*sin(phi)
 row=[row[(-i)%10] for i in range(10)]
 hub0=circle(C-D*.022,A,B,.054,16)
 bridge(row,hub0,'stem',.37,.52)
 hub1=circle(C+D*.022,A,B,.054,16)
 strip(hub0,hub1,'stem',.54,.705,skip=[j for j in range(16) if j%4 in [0,3]])
 top=circle(C+D*.036,A,B,.045,16)
 disk(hub1,top,'screw',.5,.396)
 cap(top,'screw',.396)
 # the web and torus meet on a common boundary
 tor=[]
 N=28
 for i in range(N):
  E=Z*cos(i*T/N)+Y*sin(i*T/N)
  tor.append(circle(C+E*.171,E,D,.0225,8))
 for i in range(N):
  strip(tor[i],tor[(i+1)%N],'wheel',i/N,(i+1)/N,skip=[3,4] if i%7 in [6,0] else [])
 for j in range(4):
  m=7*j;k=j*4
  U=Z*cos(j*pi/2)+Y*sin(j*pi/2)
  W=Y*cos(j*pi/2)-Z*sin(j*pi/2)
  rim=[tor[m-1][5],tor[m][5],tor[(m+1)%N][5],tor[(m+1)%N][4],tor[(m+1)%N][3],tor[m][3],tor[m-1][3],tor[m-1][4]]
  hub=[hub0[k-1],hub0[k],hub0[k+1],hub1[k+1],hub1[k],hub1[k-1]]
  middle=circle(C+U*.09-D*.004,W,D,.0165,6,-5*pi/6)
  strip(hub,middle,'spoke',0,.38)
  # align flare into hand grip
  a=circle(C+U*.136,W,D,.0175,8,-3*pi/4)
  bridge(middle,a,'spoke',.38,.78)
  strip(a,rim,'spoke',.78,1)
def wood():
 global category
 category='firewood'
 rng=np.random.default_rng(193)
 for s in (1,-1):
  for e in (1,-1):
   # Split rounds with a knocked arris at both ends. Contact points are on the
   # six packing axes, all other facets get a different hand-hewn profile.
   for row in range(4):
    for col in range(6-row):
     x=2.40*e+(col-(5-row)*.5)*.24
     z=.12+row*.21
     y1=rng.uniform(5.56,5.628)
     y2=rng.uniform(6.425,6.50)
     arr=[]
     for i in range(12):
      a=i*T/12
      r=rng.uniform(.106,.121) if i%2 else (.11996 if i%6==0 else .12088)
      if i in [3,9]:r=.12
      arr.append((X*cos(a)-Z*sin(a))*r)
     p=X*x+Z*z
     ends=[]
     for t,y in enumerate((y1,y2)):
      mid=p+s*y*Y
      K='cut'+str(int((col+3*row+e+s*t+6)%6 + 6*(row>=2 or col==0)))
      near=[mid+q*rng.uniform(.85,.935) for q in arr]
      far=[mid+q+s*(1-2*t)*Y*rng.uniform(.012,.029) for q in arr]
      phase=.22*sin(row*1.6+col+s+t)
      cap(near,K,.443,phase)
      disk(near,far,K,.443,.496,phase)
      ends.append(far)
     g='bark'+str(0 if row==3 else 1 if col in (0,5-row) or row==2 else 2)
     l=rng.integers(12)
     # seam is below the log, top catches the lamp
     a,b=ends
     a=a[9:]+a[:9];b=b[9:]+b[:9]
     strip(a,b,g,0,1,span=(0,1) if l%2 else (1,0))
 category='buckets'
 for s in [-1,1]:
  p=s*(1.1*X+5.9*Y)
  prof=[(.170,.16,0),(.155,.158,.124),(.143,.163,.136),(.128,.161,.246),(.118,.155,.26),(.064,.15,.735),(.054,.155,.755),(.036,.153,.87),(.027,.146,.886),(0,.141,1)]
  first,end=loft(p,Z,-s*Y,X,24,prof,'pail',True)
  holes[s].append(end)
  inner=circle(p+.17*Z,-s*Y,X,.14,24)
  strip(first,inner,'staves',0,.086,True)
  base=circle(p+.019*Z,-s*Y,X,.126,24)
  strip(inner,base,'staves',.086,1,True)
  cap(base,'cut1',.365)
 category='shovels'
 for s in [-1,1]:
  A=X*s;B=Y*s
  p=B*5.826-A*1.132
  # Folded iron scoop, curved in section, drawn up into a socket
  xys=[(-1,-.92),(-.83,-.46),(-.43,-.10),(0,0),(.43,-.1),(.83,-.46),(1,-.92)]
  xys=xys+[(x+.041*math.copysign(1,x) if x else 0,y+.34) for x,y in reversed(xys)]
  prev=None
  for j,(z,w,t) in enumerate([(0,.105,1),(.022,.121,.93),(.193,.127,.265),(.232,.114,.108)]):
   row=[]
   for x,y in xys:
    h=z+(.034*(1-abs(x)) if j==3 else 0)
    row.append(p+(-.125*h+x*w)*A+(.31*h+y*.051)*B+Z*h)
   if j:
    for i in range(14):
     q=(i+1)%14
     if i in (6,13):
      rect([prev[i],prev[q],row[q],row[i]],'bronze',.46,.12,.50,.58)
     else:
      rect([prev[i],prev[q],row[q],row[i]],'scoop'+str(int(i>6)),.5+xys[i][0]*.477,t0,.5+xys[q][0]*.477,t)
   else:
    holes[s].append(row)
   prev=row;t0=t
  pivot=p-.036*A+.094*B+.29*Z
  shaft=(B*6.3-A*1.32+Z*1.25)-pivot
  h=shaft.length;D=shaft.normalized()
  W=D.cross(A).normalized();U=W.cross(D)
  top=circle(pivot,U,W,.038,14,-pi*.93)
  strip(prev,top,'grip',0,.064)
  prev=top;a=.064
  for z,r,b in [(.094,.033,.136),(.11,.03,.164),(.12,.023,.185),(h-.21,.023,.824),(h-.16,.027,.87),(h-.122,.028,.92),(h-.054,.027,.95),(h-.024,.036,.965),(h-.005,.035,.98),(h+.009,.023,1)]:
   row=circle(pivot+D*z,U,W,r,14,-pi*.93)
   strip(prev,row,'grip',a,b)
   prev=row;a=b
  cap(row,'cut9',.34)

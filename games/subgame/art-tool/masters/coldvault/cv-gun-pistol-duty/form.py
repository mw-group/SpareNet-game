from shared import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import bpy,bmesh
# design coordinates in mm: right, aft from nose, down from top plane
origin=np.array([0,147.,78.])
flip=np.array([1.,-1,-1])
def handspace(a):return (np.asarray(a)-origin)*flip
def design(t):return (np.asarray(t)-origin)*flip
def ringpairs(n):return [(i,(i+1)%n) for i in range(n)]
def section(center,rx,ry,n,phase=0):
 return [(center[0]+rx*cos(2*pi*i/n+phase),center[1]+ry*sin(2*pi*i/n+phase)) for i in range(n)]
def strip(a,b,fn,tag,skip=()):
 for i,j in ringpairs(len(a)):
  if i in skip:continue
  f=[a[i],a[j],b[j],b[i]]
  M.f(f,tag,lambda p:fn(p,i))
def detail(world,eye,master):return (world,eye,master)[grade]
def cap(loop,tag,fn,holes=(),extras=()):
 from mathutils.geometry import delaunay_2d_cdt
 ls=[loop]+list(holes)
 allpts=sum(ls,[])+list(extras)
 xy=[Vector(fn(p)) for p in allpts]
 lines=[];base=0
 for poly in ls:
  lines.extend((i+base,j+base) for i,j in ringpairs(len(poly)))
  base+=len(poly)
 v,_,faces,vids,_,_=delaunay_2d_cdt(xy,lines,[],0,2e-6)
 if len(vids)!=len(xy) or not all(len(q)==1 for q in vids):
  raise ValueError((tag,len(xy),len(v),[list(a) for a,l in zip(v,vids) if len(l)!=1][:10]))
 tris=np.array([[vids[i][0] for i in t] for t in faces])
 cen=np.asarray(xy)[tris].mean(1)
 accepted=np.zeros(len(cen),bool)
 for path in ls:
  p=np.array([fn(q) for q in path])
  sel=np.where(((cen>p.min(0))&(cen<p.max(0))).all(1))[0]
  x,y=cen[sel].T
  a,b=p.T[:,None,:];c,d=np.roll(p,1,axis=0).T[:,None,:]
  accepted[sel]^=np.logical_xor.reduce(((b>y[:,None])!=(d>y[:,None]))&(x[:,None]<(c-a)*(y[:,None]-b)/(d-b+1.e-18)+a),axis=1)
 for tri in tris[accepted]:
  M.f([allpts[i] for i in tri],tag,fn)
def rr(cx,cy,w,h,r,n,shear=0,tilt=0):
 # radiused rectangle, with two independent slopes
 path=[]
 for k in range(4):
  for j in range(n+1):
   a=(k+j/n)*pi/2
   u=(w-r)*(1 if k in (0,3) else -1)+r*cos(a)
   v=(h-r)*(1 if k in (0,1) else -1)+r*sin(a)
   path.append((cx+u+shear*v,cy+v+tilt*u))
 return path
def fillet(path,n,f=.3,stop=()):
 a=[]
 for i,q in enumerate(path):
  if i in stop:a.append(q);continue
  p=np.array(path[i-1]);e=np.array(path[(i+1)%len(path)])
  q=np.array(q)
  for u in np.linspace(0,1,n+1):
   a.append(tuple(q+f*((p-q)*(1-u)**2+(e-q)*u*u)))
 return a
def inset(tag,fn,project,path,profile,fill=True):
 # each ring flows into the parent surface. No separate decals or floating caps.
 norm=offset_loop(path)
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1]))<0:norm*=-1
 for k,(dx,h) in enumerate(profile):
  ring=[project(a+dx*u,b+dx*v,h) for (a,b),(u,v) in zip(path,norm)]
  if k==0:outer=ring
  else:strip(prev,ring,lambda p,i:fn(p),tag)
  prev=ring
 if fill:cap(prev,tag,fn)
 return outer,prev
def roll(width,depth):
 # paired tangencies at the shoulder and the floor
 return [(width*u,depth*v) for u,v in detail([(0,0),(1,1)],[(0,0),(.27,.10),(.73,.90),(1,1)],[(0,0),(.15,.018),(.3,.13),(.4,.32),(.6,.68),(.7,.87),(.85,.982),(1,1)])]
def enduv(p):return p[0],p[2]
def sideuv(p):return p[1],p[2]
def topuv(p):return p[1],p[0]
def start(name,bone='gun'):
 global M
 M=Part(name,bone)
 parts.append(M)
class Part:
 def __init__(self,name,bone):
  self.name='gun-'+name;self.bone=bone;self.verts=[];self.keys={};self.faces=[];self.uv=[];self.tags=[]
 def f(self,ps,tag,fn):
  face=[];uv=[]
  for p in ps:
   key=tuple(round(float(x),5) for x in p)
   if key not in self.keys:
    self.keys[key]=len(self.verts);self.verts.append(key)
   face.append(self.keys[key]);uv.append(fn(p))
  if len(set(face))<3:raise ValueError((self.name,ps))
  self.faces.append(face);self.uv.append(uv);self.tags.append(tag)
 def finish(self):
  mesh=bpy.data.meshes.new(self.name)
  mesh.from_pydata(self.verts,[],self.faces)
  me=bmesh.new();me.from_mesh(mesh)
  bad=[e for e in me.edges if not e.is_manifold]
  if bad:raise ValueError((self.name,len(bad),[[tuple(v.co) for v in e.verts] for e in bad[:6]]))
  bmesh.ops.recalc_face_normals(me,faces=list(me.faces))
  if me.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(me,faces=list(me.faces))
  me.to_mesh(mesh);me.free()
  mesh.calc_loop_triangles()
  self.tris=[];self.coords=[];self.charts=[]
  for tri in mesh.loop_triangles:
   f=tri.polygon_index;ids=list(tri.vertices)
   self.tris.append(ids);self.charts.append(self.tags[f])
   self.coords.append([self.uv[f][self.faces[f].index(i)] for i in ids])
  self.coords=np.array(self.coords,float);self.tris=np.array(self.tris)
  self.verts=np.array(self.verts)
  self.obj=bpy.data.objects.new(self.name,mesh)
  bpy.context.collection.objects.link(self.obj)
  self.obj.data.uv_layers.new(name='Atlas')
  self.obj.data.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
  mesh.update()
def offset_loop(path):
 v=np.array([p[:2] for p in path],float)
 a=v-np.roll(v,1,axis=0);a/=np.linalg.norm(a,axis=1)[:,None]
 b=np.roll(a,-1,axis=0)
 return (a+b)[:,::-1]*[-1,1]/np.maximum(0.3,1+(a*b).sum(1))[:,None]
def frame():
 start('chassis')
 # s, v, half breadth, edge roll
 outer=[(5,29.028,13,1.3),(57,29.028,13,1.3),(73,29.028,14.7,1.4),(113,29.028,15.4,1.4),(146,29.028,15.6,1.4),(178,29.028,14.5,1.4),
 (187,32.7,13,2),(193,34.2,11,1.55),(193,37,10,1.35),(188,39.1,11,1.75),(179,40.2,12.7,2.7),(173,42,13.2,3),(169,46,13.7,4),(168.5,51,14.4,5),(171,61,15.5,6),(179,81,16.65,7),(185,100,16.6,7),(187.5,110.4,16.4,5.65),(192,119.2,17.1,5.4),
 (132,124,17.1,5.4),(132,118,16.5,5),(130,111,15.8,5),(128,106,15.9,4.5),(128,103,16,4.7),(125,93,16.1,5),(122.4,89,16,4.2),(122.4,85,15.8,4),(119,74,15,3.7),(116.5,69.5,13.1,2.9),(112,67.4,9.3,2),
 (98,67,7.3,1.8),(81,67,7.3,1.8),(75,66.4,7.5,1.9),(71,64,7.7,1.85),(69,60,7.9,1.85),(67,47,8.1,1.8),(63,43.3,11.5,1.8),(57,43.3,12.8,1.55),(10,43.3,12.8,1.55),(6,40,12.7,1.6)]
 inner=[(81,43.3,10.7,1.25),(77,44.2,9,1.25),(74,47.5,8.1,1.3),(75.9,58,7.5,1.35),(79,61.1,7.3,1.35),(92,61.8,7.3,1.3),(108,61.8,8.2,1.35),(113,60.6,10,1.4),(114.6,57,12.2,1.6),(112,48,13.6,1.75),(108,44.4,13.4,1.6),(103,43.3,12.7,1.3)]
 outer=[(s,v+2.75 if 67<s<119 and 58<=v<70 else v,w,r) for s,v,w,r in outer]
 inner=[(s,v+2.75 if v>=57 else v,w,r) for s,v,w,r in inner]
 outer[6:10]=[(185,31.8,13.3,1.9),(190,33.2,12.4,1.75),(192.4,34.1,10.9,1.6),(193,35.1,10.5,1.5),(193,36.35,10.3,1.35),(191.5,37.85,10.7,1.4),(188,39.1,11,1.75)]
 def curve(row,k):
  return fillet(row,detail(1,2,4),.29,stop=(0,11) if k else (0,1,2,3,4,5,16,17,21,22,33,34,40,41))
 ends=[];ins=[]
 for side in [-1,1]:
  tag='frame'+str(side)
  loops=[];es=[]
  for path in [outer,inner]:
   ns=offset_loop(path)
   for theta in np.linspace(0,90,detail(4,7,13)):
    # centre wall to broad side
    row=[(side*(w-r+r*sin(radians(theta))),s+n[0]*r*(1-cos(radians(theta))),v+n[1]*r*(1-cos(radians(theta)))) for (s,v,w,r),n in zip(path,ns)]
    row=curve(row,path is inner)
    if theta:strip(prev,row,lambda p,i:sideuv(p),tag)
    else:es.append(row)
    prev=row
   loops.append(row)
  ends.append(es);ins.append(loops)
  flank(side,tag,loops)
 # wrap bands, parameterized by arc length
 for k,path in enumerate([outer,inner]):
  path=curve(path,k)
  u=0;last=''
  for i,j in ringpairs(len(path)):
   q,r=path[i],path[j]
   if q[1]==119.2:continue
   tag='guard' if k else ('deck' if q[1]==29.028 and r[1]==29.028 else 'spine' if q[0]>=168 else 'strap' if q[0]>=112 else 'chin')
   if last!=tag:u=0
   last=tag
   d=math.dist(q[:2],r[:2])
   M.f([ends[0][k][i],ends[0][k][j],ends[1][k][j],ends[1][k][i]],tag,lambda p:(u+(0 if abs(p[1]-q[0])+abs(p[2]-q[1])<.00001 else d),p[0]))
   u+=d
 # flared hollow magazine mouth
 def well(x,t,z):return (x,162+t-.28*z,121.6-.08*t-z)
 def uv(p):return p[1],p[0]
 def mouth(w,a,h):
  return [well(x,t,h) for x,t in [(-w,-a+3),(-w+3,-a),(w-3,-a),(w,-a+3),(w,a-3),(w-3,a),(-w+3,a),(-w,a-3)]]
 bottom=[well(-11.7,-30,0),well(11.7,-30,0),well(11.7,30,0),well(-11.7,30,0)]
 a=mouth(10.7,22.4,0);b=mouth(10.6,21.8,76)
 cap(bottom,'wellrim',uv,[a[::-1]])
 strip(a,b,lambda p,i:((i+(p==a[(i+1)%8] or p==b[(i+1)%8]))*14,p[2]),'well')
 cap(b,'wellend',uv)
def flank(sign,tag,loops):
 holes=[loops[1]]
 def side(s,z,h=0):
  a=np.interp(s,[5,57,74,112,146,161,179],[12.95,12.95,14.6,15.3,15.6,15.15,13.7])
  b=np.interp(z,[40,56,76,94,112,124],[15.25,15.48,15.88,16.11,16.20,16.54])
  w=a+(b-a)*min(1,max(0,(z-41)/22))
  u=s-143-.31*(z-58)
  return ((w+h+max(0,min(1,(z-51)/9))*(.29-.0011*u*u))*sign,s,z)
 def add(path,prof):
  holes.append(inset(tag,sideuv,side,path,prof)[0])
 arc=detail(1,3,7)
 # The overmould and its three finger ribs share vertices with the grip.
 path=rr(152.4,86.9,18.8,28.7,6.2,arc+1,.31,-.078)
 path=[(s,z+max(0,1-(z-57)/32)*max(0,(144-s)*.21)) for s,z in path]
 prof=detail([(0,0),(.8,-.49),(1.55,.23)],[(0,0),(.39,-.08),(.78,-.53),(1.12,-.53),(1.48,.12),(1.88,.24)],[(0,0),(.25,-.04),(.5,-.20),(.72,-.49),(.91,-.57),(1.15,-.49),(1.34,-.08),(1.62,.21),(1.96,.24)])
 field,inner=inset(tag,sideuv,side,path,prof,False);holes.append(field)
 pads=[]
 for i in range(3):
  z=87+7*i
  pads.append(inset(tag,sideuv,side,rr(145+.31*(z-58),z,11.65,1.7,1.48,arc+1,.3,-.53),[(u,.24+t) for u,t in roll(.77,.46)])[0])
 cap(inner,tag,sideuv,pads)
 # Thumb relief and rail undercut
 add(rr(34.5,36.6,24.8,3.56,1.3,arc,-.10),roll(.76,-1.1))
 add(rr(78,36.2,11.4,3.35,2.7,arc,-.18),roll(1.6,-1.12))
 # Catch, paddle, transverse locking screw
 add(rr(124,48.7,5.9,4.2,2.55,arc,-.3),[(0,0),(.61,-.48),(.98,1.36),(1.45,1.72)] if not low else roll(1.24,1.36))
 lever=[(114.4,33.8),(115.4,32.7),(145.2,32.1),(146.8,33.4),(146.3,37.55),(145,38.65),(131,38.65),(129.5,36),(115.5,36)]
 add(lever,roll(.86,1.55))
 add(section((103,35.8),4.04,4.04,detail(10,24,56)),[(0,0),(.35,-.46),(.65,.46),(1,.71)] if not low else roll(.72,.50))
 # Additional support under the web and magazine catch.
 add(rr(146.8,48.32,13.7,4.81,3.93,arc,-.12,-.085),roll(1.97,-.89))
 support=[(118,40),(153,42),(160,49),(122,56),(129,54),(134,54),(140,55),(151,54),(130,44),(136,41),(125,42),(120,61),(132,78),(166,72),(172,90),(179,106),(135,109),(142,117)]
 cap(loops[0],tag,sideuv,holes,[side(*p) for p in support[:8]])
def magazine():
 start('magazine','mag')
 def loop(w,l,r,z):
  return [(x,162+t-.28*z,121.6-.08*t-z) for x,t in rr(0,0,w,l,r,detail(2,5,12))]
 rows=[(15.5,30,5,-11),(16.5,31.5,6,-10.4),(17.2,32.5,6,-8.5),(17.2,32.5,6,-5.75),(16.55,31.95,6,-5),(16.55,31.95,6,-4.25),(17.2,32.5,6,-3.55),(17.2,32.5,6,-2),(16,31,5,-.055),(9.6,20,3,-.055),(9.6,20,3,2),(9.6,20,3,60),(8,18,3,68),(6.8,17,3,71)]
 if low:rows=[rows[i] for i in (0,2,6,8,9,11,12,13)]
 ref=loop(*rows[2]);D=np.r_[0,np.cumsum([math.dist(ref[i],ref[j]) for i,j in ringpairs(len(ref))])]
 for l,pars in enumerate(rows):
  ring=loop(*pars)
  if not l:cap(ring,'heel',topuv)
  elif prevz==pars[-1]:strip(prev,ring,lambda p,i:topuv(p),'maglip')
  else:
   for i,j in ringpairs(len(ring)):
    def uv(p):
     x,s,v=p;t=(s-162+(121.6-v)*.28)/1.0224
     return D[i+(p==prev[j] or p==ring[j])],v+.08*t
    M.f([prev[i],prev[j],ring[j],ring[i]],'mag',uv)
  prev=ring;prevz=pars[-1]
 # Rolled, contrasting follower within the lips. Hull stays closed during the swap.
 def follower(s,x,h):return (x,s,50.6-.08*(s-142.12)-h)
 rise=detail([(0,0),(.77,-.67),(1.64,.91),(3.3,2.32)],[(0,0),(.44,-.72),(.82,-.87),(1.13,-.25),(1.46,.82),(2.32,1.84),(3.51,2.4)],[(0,0),(.26,-.38),(.44,-.78),(.61,-.91),(.82,-.87),(.98,-.72),(1.13,-.25),(1.46,.82),(1.89,1.41),(2.32,1.84),(2.95,2.19),(3.51,2.4)])
 cavity=inset('round',topuv,follower,rr(142.12,0,14.66,5.42,4.19,detail(2,5,12)),rise)[0]
 cap(prev,'round',topuv,[cavity])
def slide():
 start('slide','slide')
 def rail(s,w=14.9,h=0,b=29):
  return [(x,s,v) for x,v in [(-w+2.3,b),(-w,b-2.5),(-w,7+h),(-w+1,4.6+h),(-w+5.1,h),(-6,h),(w-5.1,h),(w-1,4.6+h),(w,7+h),(w,18.8),(w,b-2.5),(w-2.3,b)]]
 n=detail(2,4,10)
 def bore(s,circ=False,r=9.2):
  pts=[(-7.5,21),(-10.4,18),(-10.4,7),(-9,4.3),(-7.2,2.7),(-6,2.7),(7,2.7),(9.7,4.6),(10.5,7),(10.5,18.75),(9.6,20.3),(7,21)]
  def make(i,k):
   t=k/n
   if circ:
    A=[124,156,194,217,235,248,295,320,339,388,413,440,484]
    a=radians(A[i]+(A[i+1]-A[i])*t)
    return (r*cos(a),s,11.7+r*sin(a))
   x,v=np.array(pts[i])*(1-t)+np.array(pts[(i+1)%12])*t
   bend=.003*sin(pi*t)
   return x*(1+bend),s,v+bend*(v-11.7)
  return [make(i,k) for i in range(12) for k in range(n)]
 U=[-40,-36.6,-17.1,-14.5,-9.8,-6,9.8,14.5,17.1,28.9,36.6,40]
 def uv(p,i):return p[1],U[i+(p==a[j] or p==b[j])]
 rows=[rail(0,12.9,.7,26.2),rail(.6,13.5,.35,27.2),rail(3,14.1),rail(36,14.1),rail(47,14.1),rail(56),rail(90),rail(123),rail(132),rail(178),rail(181,14.55,.45,28.75),rail(183.2,13.65,1.25,27.9),rail(184,12.5,2.6,27)]
 for a,b in zip(rows,rows[1:]):
  for i,j in ringpairs(12):
   if a[0][1]==90 and 5<=i<9:continue
   if i==5 and a[0][1] in (123,132):continue
   if 3<=a[0][1]<178 and (i==1 or (i in (8,9) and a[0][1]!=90)):continue
   M.f([a[i],a[j],b[j],b[i]],'under' if i==11 else 'blue',topuv if i==11 else lambda p:uv(p,i))
 # A shallow stepped relief on the rear top flat.
 def plane(s,x,h):return (x,s,-h)
 upper=rows[7:10]
 top=[r[5] for r in upper]+[r[6] for r in upper[::-1]]
 recess=inset('blue',topuv,plane,rr(138,1.65,11.98,5.07,2.63,detail(1,4,9)),roll(1.02,-.81))[0]
 cap(top,'blue',topuv,[recess])
 # panel the long faces, leaving the ejection opening connected to the interior
 for sign,startrow,endrow in [(-1,2,9),(1,2,6),(1,7,9)]:
  def uvside(p):return p[1],sign*(10.1+p[2])
  def side(s,v,h):return (sign*(14.1+min(.8,max(0,(s-47)*.8/9))+h),s,v)
  segment=rows[startrow:endrow+1]
  loop=([a[2] for a in segment]+[a[1] for a in segment[::-1]]) if sign<0 else ([a[8] for a in segment]+[segment[-1][9]]+[a[10] for a in segment[::-1]]+[segment[0][9]])
  holes=[]
  def add(path,prof):
   holes.append(inset('blue',uvside,side,path,prof)[0])
  for rear in [False,True]:
   if (rear and endrow!=9) or (not rear and startrow!=2):continue
   for k in range(8 if rear else 4):
    s=(140.1+4.82*k) if rear else (10.5+4.42*k)
    path=rr(s-2.25,16.2,1.58,8.28 if rear else 7.54,1.05,detail(1,3,7),-.28)
    add(path,roll(.6,-1.12))
  if startrow==2:
   e=130 if sign<0 else 85
   add(rr((e+27)/2,13.4,(e-27)/2,4.16,2.16,detail(1,4,9),-.3),roll(1.12,-.86))
  if sign>0 and endrow==9:
   add(rr(130.25,12.6,5.1,3.42,1.72,detail(1,3,8),-.18),roll(.84,-1.23))
  cap(loop,'blue',uvside,holes)
 # rear backplate and striker boss
 def rear(x,v,h):return x,184+h,v
 socket,plate=inset('tail',enduv,rear,rr(0,15.9,9.33,10.04,2.15,detail(2,6,15)),[(0,0),(.38,-.21),(.60,-1.53),(.94,-1.53),(1.24,-.61),(1.56,-.4)],False)
 cap(rows[-1],'tail',enduv,[socket])
 boss=inset('tail',enduv,rear,section((0,13.5),4.92,4.92,detail(16,40,90)),[(0,-.4),(.42,-.78),(.76,-1.55),(1.34,-1.55),(1.72,-1.08),(2.3,-1.08),(2.69,-1.4),(2.98,-2.2)] if not low else [(0,-.4),(.8,-1.55),(1.67,-1.08),(3,-2.2)])[0]
 lock=inset('tail',enduv,rear,rr(0,21.54,4.47,1.2,1.04,detail(2,4,9)),[(u,h-.4) for u,h in roll(.63,-.96)])[0]
 cap(plate,'tail',enduv,[boss,lock])
 tunnels=[bore(0,True,9.9),bore(1,True),bore(9,True),bore(50),bore(90),bore(123),bore(131)]
 cap(rows[0],'nose',enduv,[tunnels[0][::-1]])
 for a,b in zip(tunnels,tunnels[1:]):
  strip(a,b,lambda p,i:(p[1],(i+(p==a[(i+1)%(12*n)] or p==b[(i+1)%(12*n)]))*6/n),'tunnel',range(5*n,9*n) if a[0][1]==90 else ())
 cap(tunnels[-1],'stop',enduv)
 for s in [90,123]:
  a=next(a for a in rows if a[0][1]==s);b=bore(s)
  cap(a[5:10]+b[5*n:9*n+1][::-1],'cut'+str(s),enduv)
  if s==90:c,d=a,b
 for i in (5,9):
  M.f([a[i],b[i*n],d[i*n],c[i]],'cut'+str(i),topuv if i==9 else sideuv)
def barrel():
 start('breech','part1')
 n=detail(24,56,136)
 def tube(s,r):
  return [(r*cos(t),s,11.7+r*sin(t)) for t in [i*2*pi/n-pi/2 for i in range(n)]]
 rings=[tube(s,r) for s,r in [(33,5),(0,5),(-1.34,5.62),(-1.7,5.94),(-1.7,7.42),(-1.38,7.88),(0,8.35),(3.2,8.35),(3.75,8.06),(4.45,8.06),(4.92,8.35),(75,8.35),(84,8.35)]]
 if low:rings=[rings[i] for i in (0,1,3,4,6,12)]
 for s in (87,119):
  ring=[]
  for x,_,v in tube(s,1):
   z=v-11.7;f=min(9.5/max(abs(x),.0001),8.35/max(abs(z),.0001),15/(abs(x)+abs(z)))
   ring.append((x*f,s,11.7+z*f))
  rings.append(ring)
 cap(rings[0],'dark',enduv)
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  for i,j in ringpairs(n):
   def uv(p):return (p[1],(i+(p==a[j] or p==b[j]))*64/n)
   idx=k if not low else [0,1,3,5,6,7,8][k]
   M.f([a[i],a[j],b[j],b[i]],'lining' if idx==0 else 'crown' if idx<6 else 'barrel',enduv if 1<=idx<=5 else uv)
 for i,j in ringpairs(n):M.f([rings[-1][i],rings[-1][j],(0,119,11.7)],'breech',enduv)
def lamp():
 start('illuminator')
 step=detail(2,4,12);n=16*step
 def ring(s,r):
  def radius(i):
   if s in (-2.42,1.58,12.46,16.01):return r-.48*(.5+.5*cos(2*pi*i*16/n))
   return r
  return [(radius(i)*sin(2*pi*i/n),s,60-radius(i)*cos(2*pi*i/n)) for i in range(n)]
 def body(s,w,top,bt):
  shape=[(0,top),(w-6,top),(w+.31,top),(w+1.27,top+3.1),(w,51),(w,bt-5),(w-3,bt-1),(w-6,bt),(0,bt),(-w+6,bt),(-w+3,bt-1),(-w,bt-5),(-w,51),(-w-1.27,top+3.1),(-w-.31,top),(-w+6,top)]
  row=[]
  for i,j in ringpairs(16):
   a,b=np.array(shape[i]),np.array(shape[j])
   c,d=np.array(shape[i-1]),np.array(shape[(j+1)%16])
   for k in range(step):
    u=k/step;v=1-u
    x,z=a*v+b*u+.12*(v**5*(c+b-2*a)+u**5*(a+d-2*b))
    if 46.6<z<50.9:x-=np.sign(x)*1.45*sin(pi*(z-46.6)/4.3)
    row.append((x,s,z))
  return row
 dish=[(1,2.85),(.6,3.56),(-.03,5.58),(-1.57,8.2),(-2,9.56),(-2.85,9.88),(-3.26,10.25),(-4.45,10.69),(-5,11.23),(-5,12.5),(-4.4,13.34),(-3,14)]
 stock=[(-3,14),(-2.42,14.19),(1.58,14.19),(2.16,13.82),(2.56,13.28),(3.2,13.2),(10.94,13.2),(11.45,13.4),(11.87,14),(12.46,14.2),(16.01,14.2),(16.62,13.93),(17.12,13.51),(17.81,13.36)]
 vals=[(22,14,43.41,71.64),(24,14.84,43.41,71.88),(26.1,15,43.41,71.88),(51.68,15,43.41,71.88),(53.87,14.45,43.41,71.45),(54.3,13.94,43.41,71.3),(55.14,13.94,43.41,71.3),(55.59,14.24,43.41,71.13),(57,14,43.41,69.6),(60.3,11.97,45.29,67.63),(61,11.1,46,67)]
 if low:
  dish=[dish[i] for i in [0,4,8,9,11]]
  stock=[stock[i] for i in [0,2,4,6,9,11,13]]
  vals=[vals[i] for i in [0,2,3,8,10]]
 rings=[ring(s,r) for s,r in dish]
 cap(rings[0],'glass',enduv)
 for l,(a,b) in enumerate(zip(rings,rings[1:])):
  strip(a,b,lambda p,i:enduv(p),'bezel')
 rings=[ring(s,r) for s,r in stock]+[body(*q) for q in vals]
 for a,b in zip(rings,rings[1:]):
  for i,j in ringpairs(n):
   def uv(p):
    k=i+int(p==a[j] or p==b[j])
    return p[1],(k*6/step if p[1]<=18 else np.interp(k/step,range(17),[0,7.5,11.5,14.5,20,34,38,41,48,55,58,62,76,81.5,84.5,88.5,96]))
   M.f([a[i],a[j],b[j],b[i]],'light',uv)
 btn=inset('switch',enduv,lambda x,v,h:(x,61+h,v),rr(0,57.4,9.25,6.8,2.5,detail(1,4,9)),[(0,0),(.65,-.62),(1.24,1.4),(1.64,1.95)])[0]
 cap(rings[-1],'switch',enduv,[btn])
def trigger():
 start('trigger','trigger')
 path=[(97,43.55),(102.8,43.55),(100.3,47),(99.85,50),(100.6,53.25),(102,55.45),(105.6,58.3),(105.6,60.4),(102,59.5),(98.2,57.7),(95.7,54.4),(94.85,51.5),(95.2,47.6)]
 path=fillet(path,detail(1,3,7),.3,stop=(0,1,6,7))
 ns=offset_loop(path)
 for side in (-1,1):
  for i,a in enumerate(np.linspace(0,pi/2,detail(2,4,8))):
   ring=[(side*(3.3+.7*sin(a)),s+ds*.7*(1-cos(a)),v+dv*.7*(1-cos(a))) for (s,v),(ds,dv) in zip(path,ns)]
   if i:strip(prev,ring,lambda p,i:sideuv(p),'hook'+str(side))
   else:base=ring
   prev=ring
  cap(ring,'hook'+str(side),sideuv)
  if side==1:
   u=0
   for i,j in ringpairs(len(path)):
    d=math.dist(path[i],path[j])
    M.f([last[i],last[j],base[j],base[i]],'bow',lambda p:(u+(d if sideuv(p)==path[j] else 0),p[0]))
    u+=d
  last=base
def sight(front):
 start('blade' if front else 'notch','slide')
 label='post' if front else 'rear'
 shape=([(-2.3,-.03),(-2.3,-5.9),(-1.5,-7.25),(1.5,-7.25),(2.3,-5.9),(2.3,-.03)] if front else
 [(-11.98,-.03),(-11.98,-2.6),(-10.3,-6.8),(-8.9,-7.6),(-3.3,-7.6),(-3.3,-2.6),(3.3,-2.6),(3.3,-7.6),(8.9,-7.6),(10.3,-6.8),(11.98,-2.6),(11.98,-.03)])
 shape=fillet(shape,detail(1,3,6),.12)
 def edge(x,v,j,h=0):return (x,((16.7 if j else 9.15-v*.57) if front else (177.8+v*.18 if j else 156-v*1.1))+h,v)
 for j in [0,1]:
  tag=label+str(j)
  ring=[edge(x,v,j) for x,v in shape]
  holes=[]
  if j:
   for x in ([0] if front else [-6.9,6.9]):
    holes.append(inset(tag,enduv,lambda x,z,h:edge(x,z,1,h),section((x,-4.95),1.94 if front else 1.91,1.94 if front else 1.91,detail(12,30,64)),[(0,0),(.26,-.4),(.54,-.42)] if low else [(0,0),(.16,-.06),(.28,-.56),(.49,-.58),(.62,-.23),(.79,-.17)])[0])
   u=0
   for i,h in ringpairs(len(shape)):
    d=math.dist(shape[i],shape[h])
    M.f([last[i],last[h],ring[h],ring[i]],label,lambda p:(p[1],u+(d if enduv(p)==shape[h] else 0)))
    u+=d
  cap(ring,tag,enduv,holes)
  last=ring
def build(level=1):
 global low,parts,grade
 grade=level;low=grade==0;parts=[]
 frame();magazine();slide();barrel();lamp();trigger();sight(False);sight(True)
 for part in parts:part.finish()
 print(['World','View','Master'][grade],[(m.name,len(m.tris)) for m in parts],sum(len(m.tris) for m in parts),flush=True)
 return parts

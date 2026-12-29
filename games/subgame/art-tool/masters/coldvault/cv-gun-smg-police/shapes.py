"""Indigo. Dimensioned lofts in local prop coordinates (millimeters).
The same continuous patches are sampled at three resolutions, with common charts."""
import bpy, bmesh, math, numpy as np
from math import sin,cos,pi
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
A=np.array
def detail(world,eye,sculpt):
 return (world,eye,sculpt)[lod]
def arclen(pts):
 return np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=-1))]
def edgecoords(loop):
 return arclen([*loop,loop[0]])

class Panel:
 def __init__(self,name,joint='gun'):
  self.name,self.joint=name,joint
  self.faces=[];self.lookup={};self.verts=[];self.tiles={}
  pieces.append(self)
 def chart(self,label,u,v,d):
  self.tiles[label]=(u,v,d)
 def point(self,p):
  t=tuple(np.round(p,5))
  if t not in self.lookup:
   self.lookup[t]=len(self.verts);self.verts.append(t)
  return self.lookup[t]
 def face(self,label,points,uv):
  vs=[self.point(p) for p in points]
  assert len(set(vs))==len(vs),(self.name,label,points)
  self.faces.append((vs,label,A(uv,float)))
 def plane(self,label,loops,axes,d):
  v=np.concatenate(loops)[:,list(axes)]
  self.chart(label,*np.ptp(v,axis=0),d)
  planar(self,label,loops,axes,lambda pt:pt[:,list(axes)]-v.min(0))
 def strip(self,label,rings,L=None,S=None,d=6,mask=None):
  n=len(rings[0])
  if L is None:L=np.r_[0,np.cumsum(np.mean(np.linalg.norm(np.diff(rings,axis=0),axis=-1),axis=1))]
  if S is None:S=np.mean([edgecoords(r) for r in rings],0)
  self.chart(label,L[-1],S[-1],d)
  for i,(r,t) in enumerate(zip(rings,rings[1:])):
   for j in range(n):
    if mask and mask(i,j):continue
    k=(j+1)%n
    self.face(label,[r[j],r[k],t[k],t[j]],[(L[i],S[j]),(L[i],S[j+1]),(L[i+1],S[j+1]),(L[i+1],S[j])])
 def build(self,layout=None):
  ob=bpy.data.objects.new('gun-'+self.name,bpy.data.meshes.new(self.name))
  bpy.context.collection.objects.link(ob);self.ob=ob
  me=ob.data
  me.from_pydata(self.verts,[],[v for v,_,_ in self.faces]);me.update()
  bm=bmesh.new();bm.from_mesh(me)
  bad=[tuple(tuple(round(y,3) for y in v.co) for v in e.verts) for e in bm.edges if not e.is_manifold]
  assert not bad,(self.name,len(bad),bad[:5])
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  for f in bm.faces:f.smooth=True
  for e in bm.edges:e.smooth=e.calc_face_angle()<math.radians(54)
  bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
  self.tri=np.array([tuple(t.vertices) for t in me.loop_triangles])
  self.pos=A(self.verts)
  self.labels=np.array([self.faces[t.polygon_index][1] for t in me.loop_triangles])
  self.nor=np.array([t.normal[:] for t in me.loop_triangles])
  self.cn=np.array([[me.corner_normals[j].vector[:] for j in t.loops] for t in me.loop_triangles])
  print(self.name,len(self.tri),round(sum(t.area for t in me.loop_triangles)),flush=True)
  if layout:self.unwrap(layout)
 def unwrap(self,layout):
  me=self.ob.data
  uv=me.uv_layers.new(name='Indigo')
  for poly,(v,t,coords) in zip(me.polygons,self.faces):
   for idx in poly.loop_indices:
    a,b=coords[v.index(me.loops[idx].vertex_index)]
    uv.data[idx].uv=layout[(self.name,t)](a,b)
  self.uv=np.array([[uv.data[j].uv[:] for j in t.loops] for t in me.loop_triangles])
  me.calc_tangents(uvmap='Indigo')
  self.tan=np.array([[(*me.loops[j].tangent[:],me.loops[j].bitangent_sign) for j in t.loops] for t in me.loop_triangles])

def inset(loop,b):
 if hasattr(loop,'shrink'):return loop.shrink(b)
 pts=A(loop,float)
 e=np.roll(pts,-1,0)-pts
 s=np.sign(np.sum(pts[:,0]*e[:,1]-pts[:,1]*e[:,0]))
 n=np.stack((-e[:,1],e[:,0]),1)*s/np.linalg.norm(e,axis=1)[:,None]
 m=n+np.roll(n,1,0)
 return pts+m*(b/np.sum(n*m,axis=1))[:,None]

def planar(p,tag,loops,axes,uv):
 pts=np.concatenate(loops);co=pts[:,list(axes)]
 edges=[];idx=0;polys=[]
 for l in loops:
  ids=list(range(idx,idx+len(l)));idx+=len(l)
  polys.append(ids)
  edges.extend(zip(ids,ids[1:]+ids[:1]))
 # odd-even fill of the constrained triangulation preserves collinear boundary points
 vs,es,fs,orig,_,_=delaunay_2d_cdt([Vector(v) for v in co],edges,[],0,1e-5)
 assert all(len(o)==1 for o in orig) and len(orig)==len(pts),(p.name,tag,'crossed profiles',len(orig),len(pts),[v for v,o in zip(vs,orig) if len(o)!=1][:6])
 tc=uv(pts)
 ids=np.array([orig[v][0] for v in range(len(orig))])[fs]
 x,y=co[ids].mean(1).T
 hit=np.zeros(len(x),bool)
 for a,b in edges:
  (u,v),(s,t)=co[[a,b]]
  if v!=t:hit^=((v>y)!=(t>y))&(x<((s-u)*(y-v)/(t-v)+u))
 for ii in ids[hit]:p.face(tag,pts[ii],tc[ii])

def stitch(p,tag,a,b,u,v):
 for i in range(len(a)):p.face(tag,[a[i-1],a[i],b[i],b[i-1]],[u[i-1],u[i],v[i],v[i-1]])

class Profile(np.ndarray):pass
def roundbox(y,z,w,h,r,angle=0,slant=0,n=None):
 n=n or detail(1,3,9)
 coords=[]
 for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  for t in np.linspace(j*pi/2,(j+1)*pi/2,n+1):
   u=a*(w/2-r)+r*cos(t);v=b*(h/2-r)+r*sin(t);u+=v*slant
   coords.append([y+u*cos(angle)-v*sin(angle),z+v*cos(angle)+u*sin(angle)])
 result=A(coords).view(Profile)
 result.shrink=lambda d:roundbox(y,z,w-2*d,h-2*d,r-d,angle,slant,n)
 return result
def disk(y,z,r,n=None):
 return A([(y+r*cos(t),z+r*sin(t)) for t in np.arange(n or detail(8,16,48))*2*pi/(n or detail(8,16,48))])
def lift(loop,axis,val):
 return np.insert(A(loop),axis,val,axis=1)
def panelcuts(p,tag,edge,axis,sg,uv,cuts):
 # Form the recesses and bosses in the surface itself. Each depth profile is
 # expressed as inset and elevation, and has one UV parametrization on all LODs.
 axes=[i for i in range(3) if i!=axis];zc=edge[0][0][axis]
 edges=list(edge)
 for loop,profile in cuts:
  outer=lift(loop,axis,zc);edges.append(outer)
  if profile is None:continue
  for d,h in profile:
   inner=lift(inset(loop,d),axis,zc+sg*h)
   stitch(p,tag,outer,inner,uv(outer),uv(inner));outer=inner
  planar(p,tag,[outer],axes,uv)
 planar(p,tag,edges,axes,uv)

def lip(d,h):
 return detail([(d,h)],[(d*.38,h*.14),(d*.77,h*.89),(d,h)],
               [(d*s,h*(.5-.5*cos(pi*s))) for s in np.linspace(.1,1,10)])
def pin(y,z,r,depth=1.4):
 path=detail([(.26,-.55),(.6,depth)],[(.34,-.54),(.65,-.61),(.88,depth*.76),(1.24,depth)],
  [(.12,-.04),(.27,-.42),(.41,-.7),(.55,-.74),(.66,-.48),(.77,.42*depth),(.9,.82*depth),(1.03,.96*depth),(1.26,depth),(1.6,depth)])
 return disk(y,z,r),path

def plate(name,outline,hole=None,width=15,b=2,sideD=6.5,edgeD=6.3,joint='gun',axis=0,center=0,cuts=None,warp=None):
 p=Panel(name,joint)
 axes=[i for i in range(3) if i!=axis]
 sides=[[],[]]
 for k,edge in enumerate([outline]+([hole] if hole is not None else [])):
  rings=[];n=detail(2,4,12)
  for sign in [-1,1]:
   for j in range(n+1):
    f=pi/2*j/n
    pts=inset(edge,b*(1-sin(f))*(-1 if k else 1))
    a=lift(pts,axis,center+sign*(width-b*(1-cos(f))))
    if j==0:sides[int(sign>0)].append(a)
    if sign<0:rings.append(a)
    else:rings.insert(n+1,a)
  L=np.linspace(0,b*pi*.5,n+1)
  L=np.r_[L,2*width+b*(pi-2)-L[::-1]]
  p.strip('edge'+str(k),rings,L,edgecoords(edge),d=edgeD)
 for side,loops in enumerate(sides):
  tag='face'+str(side)
  lo=np.min(outline,0)
  p.chart(tag,*(np.max(outline,0)-lo),sideD)
  panelcuts(p,tag,loops,axis,side*2-1,lambda pts:pts[:,axes]-lo,cuts(side) if cuts else [])
 if warp:p.verts=[tuple(warp(*v)) for v in p.verts]
 return p

def receiver():
 p=Panel('receiver')
 # The underside swells to form the fore-end. Shoulder beads, collar,
 # barrel jacket and sight rib use the same series of sections.
 def cross(y,depth,taper,w,floor,relief=0):
  front=w>22.01
  half=[(0,floor)]
  m=detail(2,5,13)
  h=6 if not front else 7.8
  for a in np.linspace(0,pi/2,m+1):
   half.append((w-h+h*sin(a),floor+h-h*cos(a)))
  i1=len(half)-1
  half.extend([(w,73.6),(w-.65,75.2),(21.1,76.1),(21.1,77.1),(22,77.85),(22,95.2)])
  i2=len(half)-1
  amax=math.acos(.34)
  for a in np.linspace(0,amax,detail(7,11,32)+1)[1:]:
   half.append((22*cos(a),95.2+11.8*sin(a)))
  # two shallow rolled rails and a pressed flat spine
  if lod:
   half.extend([(6.85,106.72),(6.1,107),(5.4,107),(4.86,106.38),(4.55,105.96),(3.98,105.82)])
  else:half.extend([(5.4,107),(4,105.82)])
  half.append((0,105.82))
  r=A([(s*(x*taper+relief*min(1,x/10)),y,82+depth+(z-82)*taper+relief*(z-82)/25) for s,rr in [(-1,half[:-1]),(1,half[::-1][:-1])] for x,z in rr])
  return r,i1,i2
 stations=[(-73.85,-13,.815,20,60),(-72.2,-12,.87,20,60),(-69,-8.5,.91,20,60),(-67,-6.2,.925,21,60),(-66.4,-6,.87,21,60),(-65.3,-5,.91,21,60),(-59,-.5,.98,22,60),(-57,0,1,22,60,.12),(-54.1,0,1,22,60,.12),(-53.4,0,1,22,60,-.9),(-52.5,0,1,22,60),(-49,0,1,22,60),(-12,0,1,22,60),(24,0,1,22,60),(60,0,1,22,60),(96,0,1,22,60),(131.5,0,1,22,60),(134,0,1,22,57),(137,0,1,23,52),(141,0,1,25,46),(145,0,1,26,44),(150,0,1,26,44),(185,0,1,26,44),(222,0,1,26,44),(259,0,1,26,44),(265,0,1,26,44),(266,0,1,25,45),(267,0,1,26,45),(270,0,1,25.7,46),(273,0,1,24,49),(275,0,1,21,55),(276,0,1,20,58,-1),(277,0,1,21,58),(285,0,1,21,58),(287.5,0,1,20,59),(288,0,1,20,59,-.85),(289,0,1,20,60),(292,0,.9,20,60),(293,0,.84,20,60)]
 key=[-73.85,-69,-59,-54.1,-52.5,-49,60,131.5,134,141,145,265,270,275,277,287.5,293]
 rows=[s for s in stations if lod or s[0] in key]
 rr=[cross(*s)[0] for s in rows];_,j,k=cross(*rows[0]);n=len(rr[0])
 # common UV, measured on a fully rounded section
 ref,_,_=cross(0,0,1,22,60);S=edgecoords(ref)
 S[:j+1]*=1.42
 extra=S[j]-edgecoords(ref)[j]
 S[j+1:n-j]+=extra;S[n-j:]=S[-1]+2*extra-S[j::-1]
 # identical end points for every angular sampling
 S[j:k+1]=np.r_[27,45,46.6,49.3,50.5,51.9,69.25]
 S[:j]=np.linspace(0,27,j+1)[:-1]
 S[n-k:n+1]=202-S[:k+1][::-1]
 S[k:n-k+1]=np.interp(S[k:n-k+1],[S[k],S[n-k]],[69.25,132.75])
 S[k:n-k+1]=69.25+63.5*edgecoords(ref[k:n-k+1])[:n-2*k+1]/edgecoords(ref[k:n-k+1])[n-2*k]
 Y=A([s[0] for s in rows])
 def U(y):return y+73.85+np.interp(y,[-73.85,-52.5,270,277,293],[0,11,20,31,35])
 def skip(i,q):
  if -49<=Y[i]<265 and q in [k-1,n-k]:return True
  if 145<=Y[i]<265 and q in [j,n-j-1]:return True
  return False
 p.strip('wrap',rr,U(Y),S,d=8.15,mask=skip)
 for sign in [-1,1]:
  def flank(a,b,i,details):
   ii=np.where((Y>=a)&(Y<=b))[0]
   first,last=(i,i+1) if sign<0 else (n-i,n-i-1)
   path=A([rr[t][first] for t in ii]+[rr[t][last] for t in ii[::-1]])
   def uv(t):
    return np.c_[U(t[:,1]),np.interp(t[:,2],path[[0,-1],2],S[[first,last]])]
   panelcuts(p,'wrap',[path],0,sign,uv,details)
  vents=[(roundbox(y,62.2,7.2,21.8,3.49,angle=.55),lip(2.15,-6.4)) for y in range(169,245,15)]
  vents+=[pin(154,59,3.55,.63),pin(256,64,4.25,.83)]
  flank(145,265,j,vents)
  upper=[pin(-36,84,5.1,1.1),pin(47,84,3.45,.7)]
  if sign<0:
   guide=roundbox(155,86.95,199,15.4,5.4,n=detail(2,5,11))
   profile=detail([(1,1.45),(2,1.45),(3,-4.8)],[(.67,1.41),(1.2,1.72),(2.25,1.72),(2.92,1.1),(3.29,-3.98),(3.65,-4.6)],[(.25,.32),(.48,1.13),(.71,1.55),(1.11,1.77),(2.13,1.77),(2.53,1.66),(2.9,1.2),(3.16,.36),(3.26,-3.7),(3.41,-4.32),(3.65,-4.6)])
   upper.append((guide,profile))
  else:
   opening=roundbox(90.5,86.5,59.3,16.4,2.1)
   upper.append((roundbox(192,86.4,108,10.2,4.7),lip(1.73,-1.3)))
   # angular edged port with a returning wall for bolt travel
   t=lift(opening,0,22)
   rings=[t,lift(inset(opening,.83),0,20.8),lift(inset(opening,1),0,19.5)]
   for x in [19.25,14]:
    v=opening.copy();v[v[:,0]<90,0]-=49;v[:,1]=86.5+(v[:,1]-86.5)*.996
    rings.append(lift(v,0,x))
   p.strip('port',rings,[0,1.45,2.8,9,14],S=np.linspace(0,148,len(t)+1),d=4.25)
   # preserve proper arc-length UV at long edges
   s=edgecoords(opening)
   for idx,(f,l,tuv) in enumerate(p.faces[-4*len(t):]):tuv[:,1]=s[[idx%len(t),idx%len(t)+1,idx%len(t)+1,idx%len(t)]]
   p.tiles['port']=(14,s[-1],4.25)
   p.plane('portfloor',[rings[-1]],(1,2),3.2)
   # leave the hole open in the outside wall
   upper.append((opening,None))
  flank(-49,265,k-1,upper)
 for label,q,d in [('cap',0,7.9),('nose',-1,5.2)]:
  p.plane(label,[rr[q]],(0,2),d)
 # Taper into the inside of the supporting glove without moving the keyed wrist.
 def cradle(x,y,z):
  a=min(1.,max(0.,(y-145)/34),max(0.,(270-y)/28))*min(1.,max(0.,(77-z)/5))
  e=min(1.,max(0.,(62-z)/12))
  return (x*(1-a*(.055+.058*e)),y,z+a*e*1.75)
 p.verts=[cradle(*v) for v in p.verts]
 plate('bolt',roundbox(90.5,86.5,55,12.7,1.7),width=1.8,b=.77,joint='slide',center=16.34,sideD=6.5,cuts=lambda s:[pin(97,86,3.4,.55)] if s and lod else [])

def frame():
 outline=[(-53,59.84),(131,59.84),(131,48),(128.8,44),(128.8,23),(130.6,21),(130.6,17),(128,15),(77,15),(72,17),(65,9),(60,7),(51,6.4),(26,6.4),(21,7),(16,4),(16,-3),(12,-11),(10,-22),(6,-33),(2,-49),(4,-56),(2,-62),(-39,-69),(-46,-67),(-49,-62),(-47,-53),(-39,-23),(-27,7),(-24,17),(-25,26),(-29,32),(-36,37),(-41,43),(-48,54)]
 hole=[(18,19),(18,33),(21,39),(27,41),(64,41),(69,38),(70,31),(67,21),(61,14),(55,13),(24,13)]
 def width(x,y,z):
  guard=min(max((y-16)/8,0),max((73-y)/9,0),max((32-z)/13,0),1.)
  swell=min(1,max(0,(27-z)/11))*min(1,max(0,(20-y)/10))
  return (x*(16.5-8.5*guard+swell*(1.1*sin(.065*z+2.3)-1.55))/16.5,y-swell*min(1,max(0,(y+7)/9))*1.32,z)
 def detailcuts(side):
  pads=[]
  for h in [30,40]:
   pads.append((roundbox(102,h,41,6.7,3.12),lip(2.16,2.1)))
  if lod:
   pads.extend([pin(57,48.4,4.45,.9),pin(-29,47,5.3),pin(119,49.6,3.73,.6)])
   pads.append((disk(-.5,44.8,7.56,detail(10,24,64)),lip(1.6,2.85)))
   a=roundbox(11.6,41.2,9.2,6.6,2.65,-.311)
   pads.append((a,lip(1.8,3.8)))
   pads.append(pin(-26,-46.6,4.38,.87))
   for h in [-31,-19,-7,5]:
    pads.append((roundbox(-10+h*.345,h,26.2,6.2,2.83,.333),lip(2.32,-2.1)))
  else:
   for h in [-31,-19,-7,5]:pads.append((roundbox(-10+h*.345,h,26.2,6.2,2.83,.333),lip(2.32,-2.1)))
  return pads
 plate('frame',outline,hole,16.5,2.25,6.65,5.85,cuts=detailcuts,warp=width)
 tr=[(37.6,40.7),(46,40.7),(43,36),(41,31),(41,26),(43,21),(48,17),(47,15),(42,16),(37,20),(34,27),(35,33)]
 plate('trigger',tr,width=4,b=1.11,sideD=6.45,edgeD=5.75,joint='trigger')

def stock():
 edge=[(-74,84),(-86,84),(-94,78),(-103,75.6),(-113,73),(-120,75),(-131,76),(-141,77),(-150,77),(-160,75),(-218,80),(-245,82),(-258,82),(-263,80),(-265,78),(-267,70),(-263,33),(-257,-22),(-255,-27),(-253,-30),(-245,-33),(-232,-30),(-139,11.5),(-130,15.5),(-113,23),(-106,24),(-96,29),(-91,41),(-79,46),(-74,51)]
 hole=[(-133,42),(-136,49),(-146,53),(-161,54.28),(-228,60),(-235,58),(-238,52),(-233,1),(-230,-5),(-224,-7),(-141,32)]
 def width(x,y,z):
  pad=min(1,max(0,(-y-223)/17))
  cloth=min(1,max(0,(y+162)/10),max(0,(y+155+(z-48)*.92)/14))
  w=10.35+2.35*pad+3.32*cloth
  w+=1.25*min(1,max(0,(y+104)/8))
  return (x*w/12.5,y,z)
 def stamps(side):
  elements=[(roundbox(-195,67.5,75,8.6,4.2,-.083),lip(2.54,-2.3)),
   (roundbox(-188,-1.46,111,7.84,3.79,.418),lip(2.31,-2.34))]
  if lod:
   elements.append((disk(-86.4,65.7,8.68,detail(12,26,72)),[(.72,-.62),(1.39,-.62),(1.93,1.85),(2.55,2.44),(2.98,2.57),(4.8,2.57),(5.42,.93)]))
   # Bias tape folds, differing widths, tucked ends
   for u,v,h in [(-109,50,38),(-121,48,40),(-132.6,62,15),(-145.8,65,11)]:
    elements.append((roundbox(u,v,9.05,h,3.05,.125),lip(2.57,1.4)))
  else:elements.append((disk(-86.4,65.7,8.68,8),[(2.98,2.57)]))
  return elements
 plate('stock',edge,hole,12.5,3.08,6.15,6.68,'part2',cuts=stamps,warp=width)

def magazine():
 p=Panel('magazine','mag')
 # Variable-section deep drawing with radiused flute ends and a rolled foot.
 stations=[(0,12,20,0),(3,12,20,0),(5.5,13.5,21.5,0),(12,13.5,21.5,0),(14,13.5,21.5,.36),(16,13.5,21.5,.93)]
 stations +=[(s,13.5,21.5,1) for s in np.linspace(18,126,detail(6,14,45))]
 stations.extend([(128,13.5,21.5,.83),(130.5,13.5,21.5,.22),(132,13.5,21.5,0),(136,13.5,21.5,0),(137,13,21,0),(138,14.45,22.5,0),(139,14.8,23,0),(144,14.8,23,0),(146,13,21,0)])
 if lod==0:stations=stations[:1]+stations[2:4]+stations[6:-9]+stations[-7:-5]+stations[-3:]
 def section(w,h,e):
  pts=[]
  for mid,offset in [(-12,-2.67),(0,1.55),(12,-2.67)]:
   for d,a in detail([(-4.4,0),(-2,1),(2,1),(4.4,0)],[(-4.6,0),(-3.7,.13),(-2.82,.84),(-2.23,1),(2.23,1),(2.82,.84),(3.7,.13),(4.6,0)],[(t,.5+.5*cos(pi*max(0,(abs(t)-1.77))/2.83)) for t in np.linspace(-4.60,4.60,19)]):
    pts.append((w+offset*e*a,mid+d*(.78+.22*e)))
  for a in np.linspace(0,pi/2,detail(2,5,14)+1)[1:]:pts.append((w-4+4*cos(a),h-4+4*sin(a)))
  for a in np.linspace(0,pi/2,detail(2,5,14)+1)[:-1]:pts.append((-w+4-4*sin(a),h-4+4*cos(a)))
  return A(pts+[(-x,-z) for x,z in pts])
 rings=[]
 for s,w,h,e in stations:
  a=max(0,s-5)/299
  cy=102+299*(1-cos(a)); cz=14.85-min(s,5)-299*sin(a)
  rings.append([(x,cy+d*cos(a),cz+d*sin(a)) for x,d in section(w,h,e)])
 S=edgecoords(section(13.5,21.5,1));S*=156/S[-1]
 L=A([s for s,w,h,e in stations])
 p.strip('side',rings,L,S,7.05)
 for i,tag in [(0,'lip'),(-1,'base')]:
  if i==0 and lod:
   # Rolled feed lips and the exposed top of the stack. The relief
   # stays within the original magazine envelope during the exchange.
   lo=A(rings[i])[:,:2].min(0)
   p.chart(tag,24,40,6.5)
   edge=roundbox(0,102,18.6,35.5,7.35)
   h=[(.58,-.38),(.97,-2.77),(2,-2.88),(2.97,-2.63),(4.04,-1.46),(6,-.76),(7,-.6)]
   panelcuts(p,tag,[A(rings[i])],2,1,lambda pt:pt[:,:2]-lo,[(edge,h)])
  else:p.plane(tag,[rings[i]],(0,1),6.5)

def sights():
 pts=[(-6,107.14),(-10,108.45),(-16,109),(-16.4,110.55),(-14.5,111.4),(-16.8,113),(-17,115),(-17,118),(-16.5,119.4),(-15,121),(-12,122),(-11,129),(-10.6,130.4),(-9,132),(-5.3,132),(-4,130.5),(-4,125),(-3,124),(3,124),(4,125),(4,130.5),(5.3,132),(9,132),(10.6,130.4),(11,129),(12,122),(15,121),(16.5,119.4),(17,118),(17,115),(16.8,113),(14.5,111.4),(16.4,110.55),(16,109),(10,108.45),(6,107.14)]
 def taper(x,y,z):
  scale=1+.144*min(1,max(0,(111.4-z)/1.55))-.19*min(1,max(0,(z-121)/3))
  return x,-26+(y+26)*scale,z
 def face(s):
  if s:return [(roundbox(0,116.5,21,7.5,3.18),lip(1.72,-1.7))]
  details=[(roundbox(0,116.5,20.5,8.65,2.25),detail([(1,-1.9)],[(.68,-.44),(1,-1.91),(1.6,-2.14),(2.1,-1.4),(2.64,.3),(3.12,.68)],[(.32,-.14),(.7,-.74),(.95,-1.91),(1.3,-2.08),(1.7,-2.14),(1.97,-1.72)]))]
  if lod:
   details=[(roundbox(0,116.5,20.5,8.65,3.46),[(.68,-.44),(1,-1.91),(1.6,-2.14),(2.1,-1.4),(2.64,.3),(3.12,.68)])]
   for i in [-1,1]:
    details.append(pin(i*13.43,116.5,2.57,1.07))
    details.append((disk(i*7.41,127.47,2.41),[(.33,.51),(.69,.46),(.97,-.29),(1.23,-.34)]))
  return details
 plate('backsight',pts,width=10,b=.69,axis=1,center=-26,sideD=13.2,edgeD=11.85,cuts=face,warp=taper)
 out=[(-6,107.15),(-9.6,109.3),(-9.6,111.5),(-8.6,113),(-8.6,115)]
 out+=[(14*sin(a),127-14*cos(a)) for a in np.linspace(-pi*.23,-pi*1.77,detail(15,45,121))]
 out+=[(8.6,115),(8.6,113),(9.6,111.5),(9.6,109.3),(6,107.15)]
 inner=[(-2.65,116.9)]+[(11*sin(a),127-11*cos(a)) for a in np.linspace(-pi*.15,-pi*1.85,detail(15,45,121))]+[(2.65,116.9),(1.88,118.1),(1.56,127),(-1.56,127),(-1.88,118.1)]
 plate('foresight',out,inner,5,b=.75,axis=1,center=277,sideD=9.5,edgeD=9.15,warp=lambda x,y,z:(x,277+(y-277)*(1+min(.59,max(0,(116.5-z)*.265))),z),cuts=lambda s:[pin(0,111.45,3.11,.92)] if lod else [])
def furniture():
 # Slots in the muzzle jacket pass through to the central bore.
 p=Panel('crown')
 n=detail(4,8,20)
 count=n*6
 def ring(y,r,shift=0):
  verts=[]
  for i in range(count):
   k=i%n-n/2
   s=abs(k)/(n*.25)
   cut=3.42*(1-math.sqrt(max(0,1-s*s))) if s<=1 else 3.42
   t=i*2*pi/count
   verts.append((r*sin(t),y+shift*cut,82-r*cos(t)))
  return verts
 start=detail([(293.18,16),(299,11),(310,11),(312,14),(319,14)],[(293.18,16),(295,16),(296.7,15.6),(298,14),(299,11),(309,11),(310,12),(311,13.4),(312,14),(314.5,14),(315.4,13.1),(317.3,13.1),(318.4,14),(320,14)],[(293.18,16),(295,16),(296,15.94),(296.7,15.6),(298,14),(298.65,12),(299,11.3),(299.6,11),(309,11),(310,12),(311,13.4),(312,13.91),(312.5,14),(314.5,14),(315.4,13.1),(317.3,13.1),(318.4,14),(320,14)])
 end=detail([(354,14),(359,12),(359,8.2),(356,7.6)],[(353,14),(354,13.5),(354.8,13.5),(355.3,14),(357,14),(359,12),(359,9),(358,8.3),(357,7.6)],[(353,14),(354,13.5),(354.8,13.5),(355.3,14),(356.6,14),(357,13.93),(358.91,12),(359,11.66),(359,9),(358,8.3),(357,7.6)])
 stations=start+[(323,14,1),(349,14,-1)]+end+[(349,7.6,-1),(323,7.6,1),(314,7.6)]
 rings=[ring(*s) for s in stations]
 L=np.r_[arclen(start)*32/arclen(start)[-1],35,61,65+arclen(end)*14/arclen(end)[-1],87,113,124]
 def skip(i,j):return i in [len(start),len(stations)-3] and n//4<=j%n<3*n//4
 p.strip('barrel',rings,L,np.linspace(0,88,count+1),d=6.25,mask=skip)
 for q in range(6):
  ids=list(range(n*q+n//4,n*q+3*n//4+1))
  def edge(a,b):return [a[j] for j in ids]+[b[j] for j in ids[::-1]]
  outer=edge(*rings[len(start):len(start)+2])
  inner=edge(rings[-2],rings[-3])
  p.strip('window'+str(q),[outer,inner],[0,6.4],edgecoords(outer),4.8)
 for tag,i in [('start',0),('end',-1)]:p.plane(tag,[rings[i]],(0,2),4.5)
 p=Panel('handle','lever')
 cnt=detail(14,33,120)
 stations=[(-18.8,3.7),(-24.2,3.7),(-25,5.6),(-26,6.2),(-28.2,6.2),(-29.7,8),(-31.2,8),(-32,7.5),(-34,7.5),(-35.8,9.7),(-36.7,10),(-46.85,10),(-47.9,9.66),(-50,8.3),(-50.63,7.75),(-51,6.4),(-51,5.3),(-49.6,4.55)]
 if not lod:stations=[stations[i] for i in (0,1,3,6,8,10,11,15,17)]
 rings=[[(u,156+r*sin(a),((86.95 if u>=-24.2 else 89)-r*cos(a))) for a in np.arange(cnt)*2*pi/cnt] for u,r in stations]
 p.strip('barrel',rings,[0,5.4,8.4,14.1,17,21,31,37,40] if not lod else [0,5.4,7.5,8.4,10.8,12.5,14.1,15,17,20,21,31,32,34.5,35.6,37,38.3,40],np.linspace(0,63,cnt+1),d=11.65)
 for tag,i in [('start',0),('end',-1)]:p.plane(tag,[rings[i]],(1,2),11.35)
def model(level):
 global pieces,lod
 pieces=[];lod=level
 receiver();frame();magazine();stock();furniture();sights()
 return pieces

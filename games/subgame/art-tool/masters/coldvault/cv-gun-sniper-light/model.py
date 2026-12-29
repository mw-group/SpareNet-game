# Control cage units in mm, +Y runs from heel toward crown.
import bmesh, pickle
from mathutils.geometry import tessellate_polygon
def choose(h,v,w):return (h,v,w)[lod]
def pt(a):return Vector(a)
X,Y,Z=map(Vector,[(1,0,0),(0,1,0),(0,0,1)])
def start(group,bone='gun'):
 global name,joint
 name=group;joint=bone
def part(mat):
 global obj
 obj=Part(mat)
 return obj
class Part:
 def __init__(s,mat):
  s.mat=mat;s.n=len(parts);s.name=name;s.joint=joint;s.v=[];s.f=[];s.uv=[];s.tag=[];s.chart=[];parts.append(s)
 def add(s,v):
  s.v.append(tuple(v));return len(s.v)-1
 def face(s,F,U,tag=0):
  s.f.append(F);s.uv.append(U);s.tag.append(tag);s.chart.append((s.n,tag))
 def strip(s,A,B,ax,bx,off,tag=0):
  for i in range(len(A)):
   j=(i+1)%len(A)
   s.face([A[i],A[j],B[j],B[i]],[(ax,off[i]),(ax,off[i+1]),(bx,off[i+1]),(bx,off[i])],tag)
def lengths(seq):
 a=[0.]
 for p,q in zip(seq,seq[1:]):a.append(a[-1]+(pt(p)-pt(q)).length)
 return a
def fillet(poly):
 # Tangent arcs. Positive winding encloses the solid on the left.
 data=[]
 for i,t in enumerate(poly):
  a,b,c=map(lambda q:pt(q[:2]),(poly[i-1],t,poly[(i+1)%len(poly)]))
  u,v=(b-a).normalized(),(c-b).normalized()
  th=atan2(u.cross(v),u.dot(v));r=t[2] if len(t)>2 else 4
  D=min(abs(tan(th*.5)*r),(a-b).length*.46,(c-b).length*.46)
  R=D/max(1e-7,abs(tan(th*.5)))
  N=max(1,ceil(abs(th)*choose(10,2.9,.8)))
  for k in range(N+1):
   w=th*k/N;side=pt((-u.y*cos(w)-u.x*sin(w),u.x*cos(w)-u.y*sin(w)))
   P=b-D*u+(pt((-u.y,u.x))-side)*copysign(R,th)
   data.append((P,side,R if th>0 else 999))
 return data
def profile(poly,holes,depth,bev,mat,offset=0,orient=lambda x,y,z:(x,y,z)):
 p=part(mat)
 caps=[[],[]];verts=[[],[]]
 for i,outline in enumerate([poly]+holes):
  if (sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(outline,outline[1:]+outline[:1]))>0)!=(i==0):outline=outline[::-1]
  d=fillet(outline)
  sides=[]
  nb=choose(8,3,1)
  for sign in (-1,1):
   for k in range(nb+1):
    theta=pi/2*(k if sign<0 else nb-k)/nb
    row=[];uv=[]
    for pos,normal,rad in d:
     y,z=pos+normal*(1-sin(theta))*min(bev,.90*rad)
     thick=depth(y,z) if callable(depth) else depth
     row.append(p.add(orient(offset+sign*(thick-bev*(1-cos(theta))),y,z)));uv.append(Vector((y,z)))
    if (k==0 and sign<0) or (k==nb and sign>0):
     caps[(sign+1)//2].append(uv);verts[(sign+1)//2].extend(row)
    sides.append(row)
  s=lengths([q[0] for q in d+[d[0]]])
  # split long edge strips into chart runs
  D=lengths([p.v[a[0]] for a in sides])
  j=0;seg=0
  for a in range(len(d)):
   if s[a+1]-s[j]>370 and a>j:j=a;seg+=1
   b=(a+1)%len(d); u,v=s[a]-s[j],s[a+1]-s[j]
   for k,(A,B) in enumerate(zip(sides,sides[1:])):
    p.face([A[a],A[b],B[b],B[a]],[(u,D[k]),(v,D[k]),(v,D[k+1]),(u,D[k+1])],10+i*10+seg)
 for side,cap in enumerate(caps):
  flat=sum(cap,[])
  edges=[];idx=0
  for row in cap:
   edges.extend((idx+j,idx+(j+1)%len(row)) for j in range(len(row)));idx+=len(row)
  V,E,F,orig,_,_=mathutils.geometry.delaunay_2d_cdt(flat,edges,[],1,.00001)
  if len(V)!=len(flat):print('cdt',mat,len(V),len(flat),[tuple(v) for v,o in zip(V,orig) if not o or len(o)>1][:10])
  for f in F:
   x,y=sum((V[j] for j in f),Vector((0,0)))/3
   if not sum((flat[i].y>y)!=(flat[j].y>y) and x<(flat[j].x-flat[i].x)*(y-flat[i].y)/(flat[j].y-flat[i].y)+flat[i].x for i,j in edges)%2:continue
   f=[orig[j][0] for j in f]
   p.face([verts[side][j] for j in f],[tuple(flat[j]) for j in f],side+1)
 return p
def sweep(seq,mat,n,center=(0,0,0),axis=(0,1,0),closed=False,form=None,phase=0,span=None):
 # Revolved meridian with arbitrary section and optional returning bore
 p=part(mat)
 axis=pt(axis).normalized();u=(X if abs(axis.x)<.95 else Y);u=(u-u.dot(axis)*axis).normalized();v=axis.cross(u)
 rings=[];radii=[];n=choose(*n) if isinstance(n,tuple) else n
 if lod==2 and mat=='pin':n=6
 if lod==2 and mat in ("scope","cup","focus"):n=16
 if mat in ('focus','hood','dial'):
  teeth={'focus':32,'hood':24,'dial':22}[mat]
  n=choose(teeth*12,teeth*3,n)
 for k,(l,r,*ext) in enumerate(seq):
  row=[]
  for j in range(n):
   ang=phase+2*pi*j/n
   a,b=r*cos(ang),r*sin(ang)
   if mat in ('focus','hood','dial') and lod<2:
    # axial fluting
    if (mat=='dial' and k in (5,6)) or (mat!='dial' and k in (5,6)):
     depth=.72 if mat!='hood' else .48
     factor=1-depth/r*(.5+.5*cos(ang*teeth))
     a*=factor;b*=factor
   if form:a,b=form(k,ang,l,r,*ext)
   row.append(p.add(pt(center)+l*axis+u*a+v*b))
  rings.append(row);radii.append(r)
 if closed:rings.append(rings[0]);seq=seq+[seq[0]]
 L=lengths([item[:2] for item in seq])
 S=[2*pi*(span or max(radii))*j/n for j in range(n+1)]
 if mat=='scope':
  L=[min(x,L[20])+max(0,x-L[20])*.19 for x in L]
 if mat=='carrier':
  L=[min(x,L[15])+max(0,x-L[15])*.72 for x in L]
 if form==boxy:
  W=max(seq,key=lambda t:t[1]+t[2])
  L=lengths([t[:4] for t in seq])
  S=lengths([form(0,j*2*pi/n,*W) for j in range(n+1)])
 keep=list(range(len(rings)))
 if lod==2:
  if mat=='pin':keep=[0,2,3,4,6]
  if closed and len(seq)==9:keep=[0,2,5,6,8]
  if mat=='scope':keep=[0,2,7,10,11,12,13,15,17,19,21,23,24,25,26,27]
  if mat=='dial':keep=[0,1,4,5,7,9,10]
  if mat=='carrier':keep=[0,1,3,4,6,7,10,12,13,15,16,17]
 for k,h in zip(keep,keep[1:]):
  p.strip(rings[k],rings[h],L[k],L[h],S)
 if not closed:
  for idx,tag in [(0,1),(-1,2)]:
   pts=[(pt(p.v[j])-pt(center)) for j in rings[idx]]
   uv=[(q.dot(u),q.dot(v)) for q in pts]
   centre=sum(pts,Vector((0,0,0)))/len(pts)
   capuv=(centre.dot(u),centre.dot(v))
   c=p.add(pt(center)+centre)
   for j in range(n):
    h=(j+1)%n
    p.face([rings[idx][j],rings[idx][h],c],[uv[j],uv[h],capuv],tag)
 return p
def lat(seq,mat,n=32,z=90,**kw):
 return sweep(seq,mat,(max(n*3,80),n,max(8,n//3)),(0,0,z),**kw)
def boxy(k,a,l,r,h,c,e=.5):
 def power(x):return copysign(abs(x)**e,x)
 return r*power(cos(a)),h*power(sin(a))+c
def band(y,w,r,t,mat,z=139,n=36):
 b=min(.7,w*.21,t*.38)
 return lat([(y,r+b),(y+b,r),(y+w-b,r),(y+w,r+b),(y+w,r+t-b),(y+w-b,r+t),(y+b,r+t),(y,r+t-b)],mat,n,z,closed=True)
def slot(y,z,w,h):
 a=h/2
 return [(y-w/2,z-a,a),(y+w/2,z-a,a),(y+w/2,z+a,a),(y-w/2,z+a,a)]
def screw(loc,d,r=4.4,mat='pin'):
 # Recessed socket with round machined shoulder
 seq=[(-1,r*.86),(0,r),(.8,r),(1.6,r*.82),(1.6,r*.52),(1.25,r*.43),(-.05,r*.43)]
 sweep(seq,mat,choose(64,14,6),loc,d)
def make():
 start('chassis')
 # One pierced aluminium casting from butt to nose.
 outline=[(-276,84,6),(-175,87,22),(-131,84,22),(-74,69,52),(-38,73,24),(155,73,6),(170,76,6),(353,76,3),(347,61,8),(338,56,10),(199,55,16),(176,51,20),(153,23,10),(148,21,4),(76,21,4),(69,26,6),(66,45,5),(18,45,6),(13,24,5),(-23,24,6),(-44,46,18),(-60,48,18),(-95,37,26),(-224,-21,60),(-257,-40,9),(-267,-39,5)]
 hole=[(-252,52,10),(-92,53,7),(-244,-9,9)]
 slots=[slot(206,66,50,7),slot(266,66,54,7),slot(316,66,32,7)]
 def taper(y,z):
  return float(np.interp(y,[-280,-244,-120,-61,0,70,155,190,336,355],[18,16,14,14.8,18,20.7,20.7,19.5,18,16]))
 chassis=profile(outline,[hole]+slots,taper,2.4,'sage')
 # Return the floor edge up inside the well, preserving one manifold casting.
 for j,F in enumerate(chassis.f):
  if len(F)!=4:continue
  a=np.array([chassis.v[i] for i in F])
  if np.all(abs(a[:,2]-21)<.05) and np.ptp(a[:,1])>64 and np.ptp(a[:,0])>35:break
 else:raise ValueError('well')
 for buf in [chassis.f,chassis.uv,chassis.tag,chassis.chart]:buf.pop(j)
 row=F
 for tag,(width,length,z) in enumerate([(17,33.8,21),(16.3,33.1,23),(16.3,33.1,48),(14,31,50)]):
  new=[chassis.add((copysign(width,x),112+copysign(length,y-112),z)) for x,y,_ in a]
  for c in range(4):
   q=(c+1)%4
   chassis.face([row[c],row[q],new[q],new[c]],[(0,[0,1.5,3.8,28.8,31.8][tag]),((69 if c in (0,2) else 36),[0,1.5,3.8,28.8,31.8][tag]),((69 if c in (0,2) else 36),[1.5,3.8,28.8,31.8][tag]),(0,[1.5,3.8,28.8,31.8][tag])],70+c)
  row=new
 chassis.face(row,[chassis.v[i][:2] for i in row],74)
 start('pad')
 profile([(-299,81,7),(-294,86,4),(-276,84,3),(-267,-39,3),(-280,-38,5),(-289,-29,8)],[],19,4,'pad')
 # stitched, crowned saddle
 sweep([(-268,16,8,-83),(-264,20,14,-83),(-258,22,18,-83),(-238,22,18.8,-83),(-182,21,18.8,-83),(-169,20,18,-83),(-153,18,14,-81),(-148,15,9,-79)],'hide',(96,28,12),form=boxy)
 start('grip')
 sweep([(-67,16,19,-16),(-65,19,23,-16),(-59,19,23,-16),(-55,18,20,-15),(-43,17,19,-12),(-25,17,19,-7),(-4,16,18,-2),(6,15.6,18,0),(13,15.2,18,-1),(22,17,20,-3),(26,16,18,-4)],'grip',(96,24,10),axis=Z,form=boxy)
 profile([(11,26,3),(15,16,6),(26,11,7),(59,11,7),(72,17,6),(76,26,4),(69,27,2),(65,20,3),(58,17,5),(27,17,6),(21,20,4),(18,29,4)],[],7.5,1.4,'blue')
 start('trigger','trigger')
 profile([(29,47,2),(41,47,2),(38,37,9),(39,31,5),(45,25,3),(43,23,2),(34,27,5),(31,33,6)],[],4,1.1,'steel')
 start('magazine','mag')
 sweep([(-39,14,34,115),(-37,17,37,115),(-31,17,37,115),(-30,16,36,115),(-30,15,34,114),(-28,15.5,35,114),(-16,15.5,35,112),(10,15.5,33.5,112),(19,14.8,31.8,112),(39,13,30,112),(42,11,29,112)],'mag',(100,28,12),axis=Z,form=boxy)
 start('receiver')
 # Split bridge with an open section on the ejection side.
 receiver()
 start('bolt','slide')
 lat([(-59,3.2),(-58,4.4),(-57,5.8),(-56,8),(-52,8),(-52,9),(-50,12),(-45,12),(-44,10.5),(-40,10.5),(-39,12),(-38,12),(-37,15),(-25,15),(-24,12),(-20,11.7),(133,11.7),(136,10.5)],'carrier',32)
 # bent bolt tang 
 sweep([(0,7.8),(7,7.4),(12,5.6),(31,4.4),(40,5.8),(44,6.3)],'steel',(64,16,8),(10,-31,85),(.83,-.23,-.51))
 sweep([(-15,6),(-13,8),(-9,10),(-3,11),(5,11.5),(10,10.4),(14,7),(15,3.8)],'knob',(96,24,9),(50,-42,60),(.72,-.23,-.65))
 start('barrel')
 lat([(168,14.8),(174,15.5),(178,15.5),(180,14.4),(203,13.6),(237,12.4),(344,11.4),(577,9.2),(613,9.2),(615,10),(619,10)],'barrel',28)
 muzzle()
 start('optics')
 optics()
 start('hardware')
 for side in [-1,1]:
  for y,z,r in [(-262,35,5.5),(-62,59,4.2),(12,58,5),(135,42,5),(164,61,3.5),(342,69,3)]:
   screw((side*taper(y,z),y,z),(side,0,0),r)
def muzzle():
 p=part('crown')
 # wall grid around the paired radial vents
 n=choose(120,32,12);m=n//4
 seq=[(619,11.7,5),(621,13,5),(625,13,5),(627,12.0,5),(629,13,5),(632,13,6),(640,13,6),(644,13,6),(652,13,6),(656,13,6),(664,13,6),(668,13,6),(671,12,7),(672,11,8)]
 rows=[]
 for k,(y,r,s) in enumerate(seq):
  row=[]
  for j in range(n):
   th=(j-m//2)*2*pi/n
   row.append([p.add((rr*cos(th),y,90-rr*sin(th))) for rr in (r,s)])
  rows.append(row)
 H=n//2
 for k,(A,B) in enumerate(zip(rows,rows[1:])):
  a,b=seq[k][0],seq[k+1][0]
  for j in range(n):
   h=(j+1)%n;u=82*j/n;v=82*(j+1)/n
   if k in (5,7,9) and j%H<m:continue
   for side in [0,1]:p.face([A[j][side],A[h][side],B[h][side],B[j][side]],[(a,u),(a,v),(b,v),(b,u)],side)
  if k in (5,7,9):
   for q,j in enumerate([0,m,H,H+m]):p.face(A[j]+B[j][::-1],[(a,0),(a,7),(b,7),(b,0)],4+q+k*10)
 for k in [0,5,6,7,8,9,10,13]:
  for j in range(n):
   if k not in (0,13) and j%H>=m:continue
   h=(j+1)%n;row=rows[k]
   p.face(row[j]+row[h][::-1],[(82*j/n,0),(82*j/n,7),(82*(j+1)/n,7),(82*(j+1)/n,0)],200+k)
def receiver():
 p=part('blue')
 # closed annular extrusion with rounded window corners in the cylindrical wall
 n=choose(120,36,12);m=n//3
 layers=[(-23,0),(27,0),(33,4),(124,4),(130,0),(166,0),(169,0)]
 rows=[]
 for k,(y,d) in enumerate(layers):
  row=[]
  for j in range(n):
   theta=((j-m*.5)*2*pi/n-.44)
   if j==0:theta+=.18 if k in (1,4) else 0
   if j==m:theta-=.18 if k in (1,4) else 0
   r=16 if k in (0,6) else 17.8
   row.append([p.add((R*cos(theta),y,90-R*sin(theta))) for R in [r,12.4]])
  rows.append(row)
 for k,(A,B) in enumerate(zip(rows,rows[1:])):
  a,b=layers[k][0],layers[k+1][0]
  for j in range(n):
   h=(j+1)%n;u=110*j/n;v=110*(j+1)/n
   if k in (1,2,3) and j<m:continue
   for side in [0,1]:
    p.face([A[j][side],A[h][side],B[h][side],B[j][side]],[(a,u),(a,v),(b,v),(b,u)],side)
  if k in (1,2,3):
   for j in [0,m]:p.face(A[j]+B[j][::-1],[(a,0),(a,6),(b,6),(b,0)],4+(j==0))
 for k in [0,1,4,6]:
  for j in range(m if k in (1,4) else n):
   h=(j+1)%n;row=rows[k]
   p.face(row[j]+row[h][::-1],[(110*j/n,0),(110*j/n,6),(110*(j+1)/n,6),(110*(j+1)/n,0)],10+k)
 # remove unused window vertices
def optics():
 z=139
 # Continuous optical housing, flared objective and recessed ocular seat
 lat([(-111,18),(-111,20.6),(-109,21.8),(-103,21.8),(-102,20.7),(-99,20.7),(-98,21.4),(-66,21.4),(-61,21),(-56,19.4),(-38,15),(-33,14),(124,14),(133,15),(161,22),(168,23.8),(175,24.2),(203,24.2),(205,23),(205,21),(203,20),(180,20),(170,19),(131,11),(-35,11),(-66,17),(-109,17)],'scope',choose(56,44,36),z,closed=True)
 # annular eye cup and diopter ring
 band(-119,8,17.6,5,'cup',n=48)
 band(-97,19,21.4,2.9,'focus',n=40)
 band(-75,3.2,21.4,1.7,'gold',n=36)
 band(180,3.5,24.2,1.8,'gold',n=36)
 band(185,16,24.2,2.2,'hood',n=40)
 for y in [-10,102]:
  band(y,17,14,4,'mount',n=32)
  profile([(y-6,105,2),(y+23,105,2),(y+23,112,1.8),(y+17,116,2),(y+17,130,1),(y,130,1),(y,116,2),(y-6,112,2)],[],11,1.7,'blue')
  for sign in (-1,1):
   screw((sign*11,y+8.5,111),X*sign,3.6)
 band(33,33,14,3.5,'blue',n=32)
 for axis in [Z,-X,X]:
  h=1 if axis!=X else .85
  sweep([(13,12),(16,15),(19,15),(20,13),(22,13),(23,15),(30*h,15),(32*h,14),(33*h,11),(33*h,9),(32*h,8)],'dial',(128,36,10),(0,49,z),axis)
 start('lens')
 lat([(-107,15.8),(-106,17.5),(-103,17.5),(-102,15.8)],'glass',44,z)
 lat([(191,19.8),(193,20.5),(195,20.5),(196,19.8)],'glass',40,z)
def clean(p):
 # Blender bmesh orientation pass, remove unused vertices and split sharp normals
 bm=bmesh.new();v=[bm.verts.new(a) for a in p.v]
 for idx,f in enumerate(p.f):
  fc=bm.faces.new([v[j] for j in f]);fc.index=idx
 bm.verts.index_update()
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if not all(e.is_manifold for e in bm.edges):print([(len(e.link_faces),[tuple(q.co) for q in e.verts]) for e in bm.edges if not e.is_manifold][:15])
 assert all(e.is_manifold for e in bm.edges),p.name
 for f in bm.faces:
  f.smooth=True
  idx=f.index;lut=dict(zip(p.f[idx],p.uv[idx]));p.f[idx]=[a.index for a in f.verts];p.uv[idx]=[lut[a] for a in p.f[idx]]
 for e in bm.edges:e.smooth=e.calc_face_angle()<radians(49 if lod!=2 else 54)
 bm.normal_update()
 mesh=bpy.data.meshes.new(p.name);bm.to_mesh(mesh);bm.free()
 mesh.update();mesh.calc_loop_triangles()
 nrm=[tuple(a.vector) for a in mesh.corner_normals]
 normals=[];tri=[];charts=[];uv=[]
 for t in mesh.loop_triangles:
  idx=t.polygon_index
  lut=dict(zip(p.f[idx],p.uv[idx]))
  tri.append([tuple(mesh.vertices[j].co) for j in t.vertices])
  normals.append([nrm[j] for j in t.loops])
  charts.append(p.chart[idx]);uv.append([lut[a] for a in t.vertices])
 bpy.data.meshes.remove(mesh)
 return dict(pos=np.float32(tri),nor=np.float32(normals),chart=charts,uv=np.float32(uv),name=p.name,joint=p.joint,mat=p.mat,num=p.n)
def pack(data):
 global placement
 charts=defaultdict(list)
 for i,p in enumerate(data):
  for j,c in enumerate(p['chart']):charts[c].append((i,j))
 if lod==1:
  rect=[]
  for c,idx in charts.items():
   p=data[c[0]];U=p['uv'][[j for i,j in idx]].reshape(-1,2)
   a=U.min(0);b=U.max(0)
   factor=1
   if p['name'] in ['barrel','pad','magazine','grip']:factor=.83
   if p['mat']=='scope':factor=1.09
   if p['mat']=='sage':factor=.65 if c[1]>2 else 1.08
   if p['mat']=='sage' and c[1]>=70:factor=.38
   if p['name']=='receiver':factor=1.08 if c[1]==0 else .63
   if p['mat'] in ('carrier','pin','knob','steel'):factor=1.08
   if p['mat'] in ('focus','cup','dial','mount','hide','glass'):factor=1.08
   if p['mat'] in ('mag','grip','pad','barrel','crown') or (p['name']=='magazine'):factor=.64 if c[1]==0 else .5
   if p['mat']=='sage' and c[1]==2:factor=.72
   if p['name']=='receiver' and c[1]==1:factor=.54
   rect.append((c,a,(b-a)*factor,factor))
  def layout(d):
   placed={};free=[(0,0,4096,4096)]
   for c,origin,dim,factor in sorted(rect,key=lambda v:-max(v[2])):
    w,h=np.ceil(dim*d).astype(int)+19
    opt=[(min(W-a,H-b),max(W-a,H-b),x,y,a,b,r) for x,y,W,H in free for a,b,r in [(w,h,False),(h,w,True)] if a<=W and b<=H]
    if not opt:return None
    _,_,x,y,w,h,r=min(opt)
    placed[c]=(origin,d*factor,x+9.5,y+9.5,r)
    F=[]
    for X0,Y0,W,H in free:
     if X0>=x+w or X0+W<=x or Y0>=y+h or Y0+H<=y:F.append((X0,Y0,W,H));continue
     if x>X0:F.append((X0,Y0,x-X0,H))
     if y>Y0:F.append((X0,Y0,W,y-Y0))
     if x+w<X0+W:F.append((x+w,Y0,X0+W-x-w,H))
     if y+h<Y0+H:F.append((X0,y+h,W,Y0+H-y-h))
    free=[]
    for t in sorted(F,key=lambda t:-t[2]*t[3]):
     X0,Y0,W,H=t
     if W>17 and H>17 and not any(a<=X0 and b<=Y0 and a+c>=X0+W and b+e>=Y0+H for a,b,c,e in free):free.append(t)
   return placed
  for d in np.arange(7.7,3.8,-.08):
   placement=layout(d)
   if placement:break
  print('texels/mm',d,'islands',len(charts),flush=True)
  assert placement
 for c,idx in charts.items():
  p=data[c[0]];origin,d,x,y,r=placement[c];inds=[j for i,j in idx]
  U=(p['uv'][inds]-origin)*d
  if r:U=U[:,:,::-1]
  p['uv'][inds]=(U+np.array([x,y]))/4096
bpy.ops.wm.read_factory_settings(use_empty=True)
for lod,filename in enumerate(['high','vm','w']):
 parts=[];make()
 data=[clean(p) for p in parts]
 if lod:pack(data)
 counts=defaultdict(int)
 for p in data:counts[p['name']]+=len(p['pos'])
 print(filename,dict(counts),sum(counts.values()),len(parts),flush=True)
 pickle.dump(data,open('tmp/'+filename+'.pkl','wb'))
 if lod==0:
  with open('tmp/high.bin','wb') as file:
   for p in data:
    np.concatenate([p['pos'].reshape(-1,9),p['nor'].reshape(-1,9),np.full((len(p['pos']),1),p['num'])],1).astype('f').tofile(file)
 if lod==1:
  with open('tmp/low.bin','wb') as file:
   for p in data:np.concatenate([p['pos'].reshape(-1,9),p['nor'].reshape(-1,9),p['uv'].reshape(-1,6)*4096,np.full((len(p['pos']),1),p['num'])],1).astype('f').tofile(file)

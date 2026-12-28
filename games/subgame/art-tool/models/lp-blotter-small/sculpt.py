"""Procedural low-poly cage construction in Blender, dimensions in metres, Z up."""
import bpy,bmesh,numpy as np
from math import *
from mathutils import Vector as P,Matrix,geometry
from layout import rect,chips,faces
from check import read
import json,struct
from pathlib import Path
X,Y,Z=P((1,0,0)),P((0,1,0)),P((0,0,1))
O=P((0,0,0))
def unit(v):return v.normalized()
def circle(i,n,phase=-pi/2):
 b=i*tau/n+phase
 return cos(b),sin(b)
def radial(n,r,phase=-pi/2,m=1):
 return [(.5+.5*m*r*cos(i*tau/n+phase),.5+.5*r*sin(i*tau/n+phase)) for i in range(n)]
class Mesh:
 def __init__(self):
  self.verts=[];self.polys=[];self.uv=[];self.fixed={}
 def point(self,p):
  self.verts.append(P(p));return len(self.verts)-1
 def face(self,idx,k,uv,rev=False):
  idx=list(idx);uv=list(uv)
  assert len(idx)==len(uv)
  x,y,w,h=rect[k]
  assert all(-.001<=i<=1.001 and -.001<=j<=1.001 for i,j in uv),(k,uv)
  if rev:idx.reverse();uv.reverse()
  self.polys.append(idx)
  self.uv += [((x+w*i)/1024,1-(y+h*(1-j))/1024) for i,j in uv]
 def band(self,A,B,key,v,w,skip=(),swap=False):
  n=len(A)
  for i in range(n):
   if i in skip:continue
   j=(i+1)%n
   uv=[(i/n,v),((i+1)/n,v),((i+1)/n,w),(i/n,w)]
   if swap:uv=[(y,x) for x,y in uv]
   self.face([A[i],A[j],B[j],B[i]],key,uv)
 def edge(self,A,B,key,ua,ub):
  n=len(A)
  for i in range(n):
   j=(i+1)%n
   self.face([A[i],A[j],B[j],B[i]],key,[ua[i],ua[j],ub[j],ub[i]])
 def disc(self,A,key,uv,rev=False):
  self.face(A,key,uv,rev)
 def ring(self,n,r,p,ex=X,ey=Y,phase=-pi/2):
  return [self.point(p+r*(x*ex+y*ey)) for x,y in [circle(i,n,phase) for i in range(n)]]
 def lathe(self,n,profile,key,p=O,ex=X,ey=Y,phase=pi/2):
  ax=ex.cross(ey)
  rings=[self.ring(n,r,p+ax*z,ex,ey,phase) for r,z,v in profile]
  for i,(A,B) in enumerate(zip(rings,rings[1:])):
   if profile[i][2]!=None and profile[i+1][2]!=None:
    self.band(A,B,key,profile[i][2],profile[i+1][2])
  return rings
 def radial(self,A,B,k,r0,r1,phase=pi/2,m=1):
  self.edge(A,B,k,radial(len(A),r0,phase,m),radial(len(A),r1,phase,m))
 def cap(self,A,k,r=1,rev=False,phase=pi/2,m=1):
  self.disc(A,k,radial(len(A),r,phase,m),rev)
 def blender(self,ref):
  name,meshname,mat=ref['info']
  v=np.array(self.verts,dtype=float)
  a,b=ref['v'].min(0),ref['v'].max(0)
  v=(v-v.min(0))/np.ptp(v,axis=0)*(b-a)+a
  for i,co in self.fixed.items():v[i]=co
  v[np.abs(v)<1.e-9]=0
  me=bpy.data.meshes.new(meshname)
  me.from_pydata(v.tolist(),[],self.polys)
  layer=me.uv_layers.new(name='Atlas')
  layer.data.foreach_set('uv',np.array(self.uv,'f').ravel())
  bm=bmesh.new()
  bm.from_mesh(me)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS")
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
  bad=sum(1 for e in bm.edges if not e.is_manifold)
  print(name,len(bm.faces),'tris',bad,'boundary edges',sum(v.is_wire for v in bm.verts),'unused',min(e.calc_length() for e in bm.edges),'min edge')
  bm.to_mesh(me)
  bm.free()
  me.update()
  assert not me.validate(verbose=True)
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
  ob=bpy.data.objects.new(name,me)
  bpy.context.collection.objects.link(ob)
  return ob
def saveglb(name,models,limit):
 # Serialize Blender's triangulated loops, keeping the original JPEG stream verbatim.
 original,refs,_=read('refs/'+name+'.glb')
 assert len(refs)==len(models)
 meshes=[];nodes=[];materials=[];access=[];views=[];data=bytearray()
 def view(b):
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
  data.extend(b);data.extend(bytes(-len(data)%4))
  return len(views)-1
 def acc(a,k):
  b=np.array(a,'<u2' if k==1 else '<f4')
  attr=dict(bufferView=view(b.tobytes()),componentType=5123 if k==1 else 5126,count=len(b),type=['','SCALAR','VEC2','VEC3'][k])
  if k==3:attr.update(min=b.min(0).tolist(),max=b.max(0).tolist())
  access.append(attr)
  return len(access)-1
 def up(v):return v.x,v.z,-v.y
 tris=0
 for i,(model,ref) in enumerate(zip(models,refs)):
  node,mesh,mat=ref['info']
  ob=model.blender(ref);me=ob.data
  pos=[];nrm=[];tex=[];idx=[];keys={}
  for l in me.loops:
   vi=l.vertex_index
   uv=tuple(me.uv_layers.active.data[l.index].uv)
   key=vi,uv
   if key not in keys:
    keys[key]=len(pos)
    pos.append(up(me.vertices[vi].co))
    nrm.append(up(me.vertices[vi].normal.normalized()))
    tex.append((uv[0],1-uv[1]))
   idx.append(keys[key])
  tris+=len(idx)//3
  attrs=dict(POSITION=acc(pos,3),NORMAL=acc(nrm,3),TEXCOORD_0=acc(tex,2))
  meshes.append(dict(name=mesh,primitives=[dict(attributes=attrs,indices=acc(idx,1),material=i)]))
  nodes.append(dict(name=node,mesh=i))
  materials.append(dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}}))
 # Keep even the cookie's unassigned solid slot. No additional draw call.
 for slot in original['materials'][len(materials):]:
  materials.append(dict(materials[0],name=slot['name']))
 assert tris<=limit,(name,tris)
 jpg=view(Path('paint.jpg').read_bytes())
 gltf=dict(asset=dict(version="2.0",generator="Blender "+bpy.app.version_string+" / Blotter"),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=materials,accessors=access,bufferViews=views,buffers=[dict(byteLength=len(data))],images=[dict(mimeType="image/jpeg",bufferView=jpg,name="Desk")],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
 doc=json.dumps(gltf,separators=(',',':')).encode()
 doc+=b' '*(-len(doc)%4)
 Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(doc)+len(data)+28,len(doc),b'JSON')+doc+struct.pack('<I4s',len(data),b'BIN\0')+data)
def dice(red=False):
 m=Mesh();pmap={}
 coords=[-1,-.915,-.82,-.727,.727,.82,.915,1]
 for i,(ex,ey,ez) in enumerate(faces):
  key='die'+str(i+6*int(red))
  grid=[]
  for y in coords:
   row=[]
   for x in coords:
    p=P(ex)*x+P(ey)*y+P(ez)
    c=P([max(-.727,min(.727,e)) for e in p])
    if tuple(p) not in pmap:pmap[tuple(p)]=m.point(c+.273*unit(p-c))
    row.append(pmap[tuple(p)])
   grid.append(row)
  for k in range(7):
   for j in range(7):
    corners=[(k,j),(k+1,j),(k+1,j+1),(k,j+1)]
    m.face([grid[y][x] for x,y in corners],key,[(coords[x]*.5+.5,coords[y]*.5+.5) for x,y in corners])
 return [m]
def marble(blue=False):
 m=Mesh();k='glass2' if blue else 'glass'
 # Reduce the number of meridians near the poles to keep face sizes even.
 R=[m.ring(n,sin(pi*j/8),-Z*cos(pi*j/8),phase=pi/2) for j,n in enumerate((7,12,16,18,16,12,7),1)]
 for i,(A,B) in enumerate(zip(R,R[1:])):
  a=b=0;n=len(A);o=len(B)
  while a<n or b<o:
   face=[A[a%n],B[b%o]]
   uv=[(a/n,(i+1)/8),(b/o,(i+2)/8)]
   if (a+1)/n<=(b+1)/o:
    a+=1;face.append(A[a%n]);uv.append((a/n,(i+1)/8))
   else:
    b+=1;face.append(B[b%o]);uv.append((b/o,(i+2)/8))
   m.face(face,k,uv,True)
 for j in [0,1]:
  center=m.point(Z*(2*j-1));A=R[-j]
  for i in range(7):
   w=(j*6+1)/8
   m.face([A[i],A[(i+1)%7],center],k,[(i/7,w),((i+1)/7,w),((i+.5)/7,j)],rev=not j)
 return [m]
def pin():
 m=Mesh()
 n=10
 axis=unit(P((-.184,-.248,1)))
 a=unit(Y.cross(axis));b=axis.cross(a)
 R=m.lathe(n,[(.108,.62,None),(.135,2.39,None),(.941,2.39,0),(1.067,2.51,.087),(1.055,2.83,.158),(.557,3.097,.297),(.45,3.37,.407),(.499,4.293,.692),(.873,4.42,.787),(.932,4.793,.87),(.81,4.947,1)],'pin',O,a,b)
 # Simplify just the tip
 R.insert(0,m.point(O))
 for i in range(n):m.face([R[1][(i+1)%n],R[1][i],R[0]],'steel',[((i+1)/n,.241),(i/n,.241),((i+.5)/n,0)])
 m.band(R[1],R[2],'steel',.241,.91)

 m.radial(R[2],R[3],'candy',.11,.95)
 m.cap(R[-1],'candy')
 return [m]
def clip():
 m=Mesh()
 # The single oval wire runs from its outside cut end through three graduated bends.
 path=[(-1.125,1.93,.70),(-1.125,1.84,1)]
 def arc(cx,cy,r,phase):
  for i in range(6):
   a=phase+pi*i/5
   path.append((cx+r*cos(a),cy+r*sin(a),1))
 arc(0,-2.65,1.125,pi)
 arc(.272,2.98,.853,0)
 arc(.012,-1.891,.593,pi)
 path.extend([(.605,1.76,1),(.605,1.85,.72)])
 pts=[P((x,y,0)) for x,y,r in path]
 R=[]
 for i,p in enumerate(pts):
  D=unit(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)])
  R.append(m.ring(6,.226*path[i][2],p,-Z,D.cross(-Z),0))
 L=[.0]+[(p-q).length for p,q in zip(pts,pts[1:])]
 L=np.cumsum(L);L=.046+.908*L/L[-1];L[0]=0;L[-1]=1
 for i in range(len(R)-1):m.band(R[i],R[i+1],'wire',L[i],L[i+1],swap=True)
 m.cap(R[0],'wire',.059,True);m.cap(R[-1],'wire',.059)
 return [m]
def coins():
 m=Mesh()
 stacks=[('gold',1.80,[(.12,.28),(.32,.34),(.14,.4),(.055,.34),(.24,.29)]),('silver',1.623,[(3.078,-2.14),(3.0,-1.90)]),('copper',1.82,[(-1.73,-2.98)])]
 for key,r,offsets in stacks:
  # The coins share a narrow contact loop at each level. Their hidden faces are omitted.
  n=18
  rot=pi/2+.28*sin(37+2.43*offsets[-1][0])
  last=None
  for i,(x,y) in enumerate(offsets):
   h=.516*i
   R=m.lathe(n,[(r*.912,.053,.05),(r,.124,.24),(r,.386,.78),(r*.926,.463,.957)],key+'rim',P((x,y,h)),phase=rot)
   if last is None:m.cap(R[0],key,.96,True,rot)
   else:
    xx,yy=offsets[i-1]
    mid=m.ring(n,.788*r,P(((x+xx)/2,(y+yy)/2,h)),phase=rot)
    m.band(last,mid,key+'rim',.957,1)
    m.band(mid,R[0],key+'rim',0,.05)
   last=R[-1]
  inset=m.ring(n,r*.759,P((x,y,h+.427)),phase=rot)
  m.radial(last,inset,key,.97,.76,rot)
  m.cap(inset,key,.76,phase=rot)
 return [m]
def button():
 m=Mesh()
 rings=[m.ring(16,r,Z*z,phase=0) for r,z in [(.643,.724),(.857,.9),(1,.503),(.923,0)]]
 m.radial(rings[0],rings[1],'pearl',.654,.837,0)
 m.radial(rings[1],rings[2],'pearl',.837,1,0)
 m.radial(rings[2],rings[3],'pink',1,.82,0)
 centers=[m.point(.724*Z),m.point(O)]
 for q in range(4):
  rot=Matrix.Rotation(q*pi/2,3,'Z')
  holes=[]
  for j in range(2):
   z=[.724,0][j]
   H=[m.point(rot@P((.215+.116*cos(radians(a)),.215+.116*sin(radians(a)),z))) for a in [-135,-69,-9,45,99,159]]
   holes.append(H)
   outer=[centers[j]]+[rings[-j][(4*q+i)%16] for i in range(5)]
   def uv(A):
    return [(.5+m.verts[i].x*.5*(1.017 if j==0 else .889),.5+m.verts[i].y*.5*(1.017 if j==0 else .889)) for i in A]
   if not j:m.edge(outer,H,'pearl',uv(outer),uv(H))
   else:m.edge(H,outer,'pink',uv(H),uv(outer))
  m.band(holes[0],holes[1],'eye',0,1)
 return [m]
def cookie():
 m=Mesh()
 rng=np.random.default_rng(17)
 N=34
 v=[];z=[];ee=[]
 def sample(x,y,h=0):
  v.append(P((x,y)))
  z.append(1.928-.58*(x*x+y*y)+rng.uniform(-.055,.055)+.051*sin(14*x+4*y)+.056*cos(10*y)+h)
 def dotring(x,y,r,n,h,p):
  s=len(v)
  for i in range(n):
   a=p+tau*i/n
   radius=r*(1+(.21 if n==N else 1)*(.05*sin(i*71)+.022*cos(a*5)))
   sample(x+radius*cos(a),y+radius*sin(a),h)
   ee.append((s+i,s+(i+1)%n))
 dotring(0,0,.856,N,0,0)
 for i,(x,y,r) in enumerate(chips[:11]):
  dotring(x,y,r,8,-.028,i)
  dotring(x,y,r*.719,8,.132,i+.097)
  sample(x-r*.135,y+r*.14,.203)
 for x,y in rng.uniform(-.87,.87,(475,2)):
  if hypot(x,y)>.767 or min(hypot(x-X,y-Y) for X,Y in v)<.077:continue
  if any(hypot(x-i,y-j)<q*1.22 for i,j,q in chips):continue
  sample(x,y)
  if len(v)>=326:break
 vv,ed,ff,orig,_,_=geometry.delaunay_2d_cdt(v,ee,[list(range(N))],1,.00001)
 assert len(vv)==len(v),(len(vv),len(v))
 ids={a[0]:m.point((x,y,z[a[0]])) for (x,y),a in zip(vv,orig)}
 for f in ff:
  m.face([ids[orig[i][0]] for i in f],'biscuit',[(vv[i].x*.5+.5,vv[i].y*.5+.5) for i in f])
 last=[ids[i] for i in range(N)]
 lu=[(.5+.5*x,.5+.5*y) for x,y in v[:N]]
 for ri,(r,h,r_uv) in enumerate([(.957,1.015,.92),(1,.491,1),(.92,-.13,.88)]):
  B=[]
  for i in range(N):
   a=i*tau/N
   R=r*(1+.018*cos(7*a)+.018*sin(11*a)+.014*sin(4*a)+rng.uniform(-.012,.012))
   B.append(m.point((R*cos(a),R*sin(a),h+rng.uniform(-.092,.092))))
  ru=radial(N,r_uv,0)
  if ri<2:m.edge(B,last,'biscuit',ru,lu)
  else:m.radial(B,last,'crust',r_uv,1,0)
  last,lu=B,ru
 m.cap(last,'crust',.88,True,0)
 return [m]
def mug():
 m=Mesh()
 n=20
 profile=[(4.72,0,0),(5.38,.58,.071),(5.483,2.16,.186),(5.531,3.36,.267),(5.555,4.57,.354),(5.6,8.18,.648),(5.64,9.41,.745),(5.687,10.61,.843),(5.7,11.98,.939),(5.484,12.4,1),(5.167,12.267,None),(4.982,10.71,None)]
 R=[m.ring(n,r,z*Z,phase=pi/2) for r,z,_ in profile]
 for i in range(9):
  m.band(R[i],R[i+1],'cup',profile[i][2],profile[i+1][2],(14,15) if i in (2,3,5,6) else ())
 m.cap(R[0],'basecup',1,True)
 m.radial(R[9],R[10],'brew',.974,.88)
 m.radial(R[10],R[11],'brew',.88,.717)
 m.cap(R[-1],'brew',.717)
 def mouth(k,s):
  out=[]
  for j in range(8):
   a=tau*j/8
   idx=R[k+s*round(sin(a))][15+round(cos(a))]
   p=m.verts[idx]
   p.y*=.68 if j%2 else .895
   if j%2:p.z-=s*.084*copysign(1,sin(a))
   p.x=sqrt(profile[k][0]**2-p.y**2)
   out.append(idx)
  return out
 G=[mouth(3,1)]
 for x,z,q,deg in [(5.99,3.373,1.005,0),(7.225,3.512,.93,18),(8.098,4.51,.952,62),(8.399,6.362,.98,90),(8.096,8.245,.979,117),(7.28,9.171,.949,155),(6.057,9.415,1.056,180)]:
  t=radians(deg)
  G.append(m.ring(8,q,P((x,0,z)),Y,cos(t)*Z-sin(t)*X,0))
 G.append(mouth(6,-1))
 for i in range(8):m.band(G[i],G[i+1],'grip',i/8,(i+1)/8)
 return [m]
def soil_surface(m,rim,holes,scale):
 loop=[*rim]+[i for h in holes for i in h]
 index={p:i for i,p in enumerate(loop)}
 vs=[m.verts[i].xy for i in loop]
 edges=[(index[i],index[j]) for h in [rim]+holes for i,j in zip(h,h[1:]+h[:1])]
 vv,_,ff,orig,_,_=geometry.delaunay_2d_cdt(vs,edges,[],0,.00001)
 assert len(vv)==len(vs)
 for f in ff:
  ids=[loop[orig[j][0]] for j in f]
  if any(set(ids)<=set(h) for h in holes):continue
  m.face(ids,'soil',[(.5+vv[j].x*scale,.5+vv[j].y*scale) for j in f])
def plant():
 m=Mesh()
 R=m.lathe(16,[(3.96,0,0),(4.38,.38,.078),(5.386,6.52,.667),(5.995,6.7,.725),(6.195,8.25,.96),(5.931,8.57,1),(5.39,8.56,None),(5.13,7.715,None)],'pot')
 m.cap(R[0],'clay',.98,True)
 m.radial(R[5],R[6],'soil',.98,.851)
 m.radial(R[6],R[7],'soil',.851,.727)
 # Fleshy, keeled leaves. Each grows from an individual opening in the soil.
 openings=[]
 settings=[(-123,2.127,14.26,7.48,16.28,2.04,1.84,-.21),(-57,1.91,16.41,7.487,19.2,2.17,1.8,.13),(4,2.379,14.38,8.05,16.29,2.16,1.84,-.34),(63,2.02,17.41,9.454,21.17,2.24,1.39,.27),(122,2.59,15.56,8.06,18.29,2.18,1.74,.29),(178,1.892,15.957,9.824,20.866,2.39,1.881,-.38),(103,.628,17.86,3.534,24.33,2.115,1.45,-.72)]
 for i,(deg,rb,zb,rt,zt,width,curve,roll) in enumerate(settings):
  e=P((cos(radians(deg)),sin(radians(deg)),0))
  f=Z.cross(e)
  root=1.093 if i<6 else 0
  k='leaf2' if i in [0,3,5,6] else 'leaf'
  foot=m.ring(4,.396,root*e+7.715*Z,e,f,0)
  openings.append(foot)
  bend=m.ring(4,.338,(root+(rb-root)*.35)*e+(zb*.66+7.715*.34)*Z,e,f,0)
  m.band(foot,bend,'stem',0,.622)
  foot2=m.ring(4,.357,rb*e+Z*zb,.928*e-.36*Z,f,0)
  m.band(bend,foot2,'stem',.622,1)
  def leaf(u):
   return e*(rb+(rt-rb)*u)+Z*(zb+(zt-zb)*u+4*u*(1-u)*curve)+f*(roll*sin(pi*u))
  loft=[]
  sections=[(.071,.282),(.31,.883),(.539,1),(.806,.663)]
  if i in (1,3,5,6):sections=[(.071,.282),(.249,.774),(.476,1),(.693,.912),(.869,.569)]
  for u,w in sections:
   axis=unit(leaf(u+.015)-leaf(u-.015))
   cross=unit(axis.cross(f))
   l=unit(f+cross*roll)
   up=unit(axis.cross(l)); p=leaf(u)
   A=[m.point(p+l*(s*width*w*1.126)+up*(h*(.4+.6*w))) for s,h in [(-1,-.021),(0,.48),(1,-.021),(.997,-.195),(0,.15),(-.997,-.195)]]
   loft.append((A,u))
  A=loft[0][0]
  # transitions from round petioles to blade
  # A[0] = -f, A[1] = -e, A[2] = f, A[4] = e. Loop A runs backwards.
  path=[(0,4),(1,3),(1,2),(2,1),(3,0),(3,5),(4,4)]
  for (j,h),(j2,h2) in zip(path,path[1:]):
   ids=[foot2[j%4],foot2[j2%4],A[h2],A[h]]
   uv=[(j/4,.68),(j2/4,.68),(j2/4 if j!=j2 else (j+.42)/4,1),(j/4,1)]
   if j==j2:del ids[1];del uv[1]
   m.face(ids,'stem',uv)
  tip=m.point(leaf(1))
  for j,key in enumerate([k,k,'under','under','under','under']):
   l=(j+1)%6
   us=[.0,.5,1,.938,.5,.062];x0,x1=us[j],us[l]
   for (A,v0),(B,v1) in zip(loft,loft[1:]):
    m.face([A[j],A[l],B[l],B[j]],key,[(x0,v0),(x1,v0),(x1,v1),(x0,v1)])
   m.face([B[j],B[l],tip],key,[(x0,v1),(x1,v1),((x0+x1)*.5,1)])
 soil_surface(m,R[-1],openings,.727/(2*5.13))
 return [m]
def clock():
 m=Mesh()
 n=24;p=Z*7.60;step=tau/n;phase=step*.5
 # The cylindrical housing includes six apertures for its cast hardware
 profile=[(5.55,2.287),(6.234,1.94),(6.4,1.499),(6.4,-1.56),(6.126,-2.263),(5.664,-2.318),(5.31,-1.963)]
 R=[m.ring(n,r,p+y*Y,X,Z,phase) for r,y in profile]
 m.cap(R[0],'rear',.876,True,phase,-1)
 m.radial(R[0],R[1],'rear',.876,.966,phase,-1)
 m.radial(R[1],R[2],'rear',.966,1,phase,-1)
 m.radial(R[3],R[4],'dial',1,.959,phase)
 m.radial(R[4],R[5],'dial',.959,.888,phase)
 m.radial(R[5],R[6],'dial',.888,.837,phase)
 m.cap(R[6],'dial',.837,False,phase)
 def bearing(j):return radians({3:55,7:125}.get(j,(j+1)*15))
 for j in (3,7):
  for h in [j,j+1]:
   for row in [2,3]:
    th=bearing(j)+(h-j-.5)*step
    m.verts[R[row][h]]=p+6.4*(cos(th)*X+sin(th)*Z)+profile[row][1]*Y
 m.band(R[2],R[3],'shell',0,1,[3,4,6,7,15,19])
 def port(j,n,r):
  b=bearing(j)
  e=cos(b)*X+sin(b)*Z;f=-sin(b)*X+cos(b)*Z
  C=p+e*(6.4*cos(phase))
  A=m.ring(n,r,C,f,-Y,-pi*.75)
  B=[R[2][j],R[2][j+1],R[3][j+1],R[3][j]]
  def uv(v):
   v=m.verts[v]-C
   return ((j+.5+.5*v.dot(f)/(6.4*sin(phase)))/24,(1.499-v.y)/3.059)
  for h in range(4):
   a=round(h*n/4);w=round((h+1)*n/4)
   ids=[B[h],B[(h+1)%4]]+[A[i%n] for i in range(w,a-1,-1)]
   m.face(ids,'shell',map(uv,ids))
  return e,f,A
 for j in [15,19]:
  e,f,A=port(j,8,.76)
  L=m.lathe(8,[(.81,6.637,.859),(.598,8.788,.173),(.451,8.998,0)],'foot',p,f,-Y,-pi*.75)
  m.band(A,L[0],'foot',1,.859)
  m.cap(L[-1],'foot',.36)
 for j in [3,7]:
  e,f,A=port(j,6,.512)
  B=m.ring(6,.533,p+e*6.776,f,-Y,-pi*.75)
  m.band(A,B,'steel',.1,.89)
  L=m.lathe(11,[(2.344,6.945,.026),(2.291,7.36,.187),(1.923,8.409,.565),(1.202,9.061,.832)],'bell',p,f,-Y,-pi*.75)
  # Annular underside from the mounting post to the lip
  for i in range(6):
   a=round(i*11/6);w=round((i+1)*11/6)
   ids=[B[i],B[(i+1)%6]]+[L[0][l%11] for l in range(w,a-1,-1)]
   uv=[(i/6,.0),((i+1)/6,.0)]+[(l/11,.141) for l in range(w,a-1,-1)]
   m.face(ids,'foot',uv)
  m.cap(L[-1],'fastener')
 # Single bent grab bar, riveted into the two shoulders
 left=port(6,6,.368)[2]
 right=port(4,6,.368)[2]
 T=[left]
 for x,z,deg in [(-1.564,14.91,78),(-1.566,16.015,113),(-1.112,16.519,160),(1.112,16.519,200),(1.566,16.015,247),(1.564,14.91,282)]:
  # Tangents run up, right, then down
  u=radians(180-deg)
  T.append(m.ring(6,.303,P((x,0,z)),-sin(u)*X+cos(u)*Z,-Y,-pi*.75))
 T.append([right[(round(1.5)-i)%6] for i in range(6)])
 for i in range(7):m.band(T[i],T[i+1],'steel',i/7,(i+1)/7)
 return [m]
def bind(m,A,B):
 # Align circular edge loops when the support frame changes direction.
 assert len(A)==len(B)
 return min(([B[(offset+sign*i)%len(B)] for i in range(len(B))] for offset in range(len(B)) for sign in (-1,1)),key=lambda L:sum((m.verts[i]-m.verts[j]).length_squared for i,j in zip(A,L)))
def flare(m,A,B,key,v,w):
 n=len(A);k=len(B)
 for i in range(n):
  a=round(i*k/n);b=round((i+1)*k/n)
  ix=[A[i],A[(i+1)%n]]+[B[j%k] for j in range(b,a-1,-1)]
  m.face(ix,key,[(i/n,v),((i+1)/n,v)]+[(j/k,w) for j in range(b,a-1,-1)])
def lamp():
 m=Mesh();bulb=Mesh()
 R=m.lathe(16,[(8.136,0,0),(8.7,.471,.135),(8.558,1.984,.511),(8.101,2.407,.663),(2.127,2.816,.996)],'base')
 m.cap(R[0],'rubber',.985,True)
 foot=m.ring(6,1.269,Z*3.581,phase=pi/2)
 flare(m,foot,R[-1],'base',.82,1)
 # Two genuine openings in the axle's barrel for the linked brass arms
 c=7.258*Y+20*Z
 J=[m.ring(12,r,c+x*X,Y,Z,0) for r,x in [(1.497,-1.357),(1.784,-.936),(1.784,.936),(1.497,1.357)]]
 for j in [0,2]:m.radial(J[j],J[j+1],'joint',*[.83,.99][::1 if j==0 else -1],phase=0)
 m.cap(J[0],'joint',.83,True,0)
 m.cap(J[3],'joint',.83,False,0)
 m.band(J[1],J[2],'base',.184,.52,(3,4,7,8))
 def opening(j):
  return [J[1][j-1],J[1][j],J[1][j+1],J[2][j+1],J[2][j],J[2][j-1]]
 def profile(p,dr):
  return m.ring(6,1.017,p,X*.879,unit(dr).cross(X),pi/2)
 L=profile(Z*4.261+.367*Y,c-3.581*Z)
 m.band(foot,bind(m,foot,L),'collar',1,0)
 m.band(L,bind(m,L,opening(8)),'brass',0,1)
 # Rolled lampshade, underpaint and reflector
 e=unit(P((0,.38,.925)));f=e.cross(X);o=-8.4*Y+31.07*Z
 shape=[(7.267,.394,None),(7.903,0,0),(7.82,.604,.106),(6.386,3.262,.322),(4.94,5.289,.516),(3.087,6.821,.679),(2.693,7.966,.841),(1.781,8.556,.993)]
 S=[m.ring(16,r,o+h*e,X,f,pi/2) for r,h,v in shape]
 m.radial(S[0],S[1],'light',.912,.99)
 for i in range(1,7):m.band(S[i],S[i+1],'shade',shape[i][2],shape[i+1][2],[15,0] if i==3 else ())
 m.cap(S[7],'joint')
 cap=[S[3][15],S[3][0],S[3][1],S[4][1],S[4][0],S[4][15]]
 dest=sum([m.verts[i] for i in cap],P((0,0,0)))/6
 dr=unit(dest-c)
 G=profile(c+dr*2.411,dr);H=profile(dest-dr*1.83+Y*.993+Z*.366,dr)
 m.band(G,bind(m,G,opening(4)),'brass',.074,0)
 m.band(G,H,'brass',.074,.978)
 m.band(H,bind(m,H,cap),'collar',0,1)
 # The removable diffuser shares the reflector opening, with no faces behind it.
 K=bulb.lathe(10,[(.94,.926,.047),(2.189,1.891,.326),(2.287,3.136,.696),(1.465,4.669,1)],'bulb',o,X,f)
 bulb.cap(K[0],'bulb',.419,True)
 def fit(a,ref):
  p=np.asarray(a.verts,dtype=float)
  v=ref['v']
  sc=np.ptp(v,axis=0)/np.ptp(p,axis=0)
  return sc,v.min(0)-sc*p.min(0)
 _,ref,_=read('refs/lamp.glb')
 b,shift=fit(bulb,ref[1]);s,offset=fit(m,ref[0])
 A=[m.point((np.asarray(bulb.verts[i])*b+shift-offset)/s) for i in K[-1]]
 for i,j in zip(A,K[-1]):m.fixed[i]=np.asarray(bulb.verts[j])*b+shift
 for i in range(10):
  a=round(i*1.6);b=round((i+1)*1.6)
  ids=[A[i],A[(i+1)%10]]+[S[0][j%16] for j in range(b,a-1,-1)]
  uv=[radial(10,.246,pi/2)[i],radial(10,.246,pi/2)[(i+1)%10]]+[radial(16,.912,pi/2)[j%16] for j in range(b,a-1,-1)]
  m.face(ids,'light',uv)
 return [m,bulb]

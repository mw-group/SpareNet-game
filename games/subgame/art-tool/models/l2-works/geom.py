import numpy as np, bpy, mathutils, json, struct, os
from math import sin,cos,pi,sqrt,atan2
import paint
tau=2*pi
A=np.array
def unit(v):return A(v)/np.linalg.norm(v)
def rect(x,y,X,Y):return [(x,y),(X,y),(X,Y),(x,Y)]
def ring(cx,cy,z,w,d,c=.2):
 # corner-shaved rectangular section in CCW order, starting with the front
 return A([(cx+x*w*.5,cy+y*d*.5,z) for x,y in [(-1+c,-1),(1-c,-1),(1,-1+c),(1,1-c),(1-c,1),(-1+c,1),(-1,1-c),(-1,-1+c)]])
def ellipse(cx,cy,z,w,d,n=8,ang=0):
 return A([(cx+w*.5*cos(ang+tau*i/n),cy+d*.5*sin(ang+tau*i/n),z) for i in range(n)])
def area(points):
 return np.linalg.norm(np.cross(points[1]-points[0],points[2]-points[0]))*.5
def normxy(p):
 a=np.array(p);return (a-a.min(0))/np.maximum(1e-9,np.ptp(a,axis=0))
def proj(p,axes=(0,2)):
 a=normxy(np.asarray(p)[:,axes])
 a[:,1]=1-a[:,1];return a
def patch(p,k,axes=(0,2),zone=(0,0,1,1)):
 a,b,c,d=zone
 face(p,k,proj(p,axes)*[c-a,d-b]+[a,b])
def face(p,k,st=None,reverse=False):
 p=np.asarray(p,float)
 if st is None:
  normal=np.abs(np.cross(p[1]-p[0],p[2]-p[0]))
  st=proj(p,tuple(sorted(np.argsort(normal)[:2])))
 st=np.asarray(st,float)
 if reverse:p=p[::-1];st=st[::-1]
 mesh.faces.append((p,k,st))
def connect(lo,hi,style):
 n=len(lo)
 for i in range(n):
  j=(i+1)%n
  f=A([lo[i],lo[j],hi[j],hi[i]])
  v=style(i,f) if callable(style) else style
  if v is None:continue
  if isinstance(v,str):face(f,v,rect(0,1,1,0))
  else:face(f,*v)
def cap(r,k,flip=False,axes=(0,1),zone=(0,0,1,1)):
 if k is None:return
 a,b,c,d=zone
 face(r,k,[a,b]+proj(r,axes)*[c-a,d-b],flip)
def band(k,n=1,repeat=1,lo=0,hi=1,off=0,span=1):
 def style(i,f):
  u=(i%repeat)/repeat
  return k,rect(off+span*u,hi,off+span*(u+1/repeat),lo)
 return style
def strip(k,a=0,b=1,v=0,w=1):
 return k,[(a,v),(a,w),(b,w),(b,v)]
def colstyle(k,a=0,b=1,octag=True,invert=False):
 def style(i,f):
  i=i-1 if invert else i
  if octag and i%2:
   z=(i//2)%4
   if k=='oak' or k=='grain':return strip('oak' if z in [2,3] else 'tar',a,b,.06,.26)
   return strip(k,a,b,.04,.35)
  return strip(k,a,b,0,1)
 return style
def path(centers,radii,n=6,axis=(1,0,0),start=0,box=0):
 # parallel cross sections perpendicular to the local tangent
 p=A(centers,float);rings=[]
 for i,(o,w) in enumerate(zip(p,radii)):
  d=unit(p[min(len(p)-1,i+1)]-p[max(0,i-1)])
  v=unit(np.cross(d,axis));u=np.cross(v,d)
  a,b=(w,w) if np.isscalar(w) else w
  R=ring(0,0,0,a,b,box) if box else ellipse(0,0,0,a,b,n,start)
  rings.append(o+R[:,0:1]*u+R[:,1:2]*v)
 return rings
def capauto(r,k,flip=False):
 if k:
  ax=sorted(np.argsort(abs(np.cross(r[1]-r[0],r[2]-r[0])))[:2])
  cap(r,k,flip,tuple(ax))
def lengthmap(rs):
 d=np.cumsum([0]+[np.linalg.norm(r.mean(0)-q.mean(0)) for r,q in zip(rs,rs[1:])])
 return d/d[-1]
def beam(centers,radii,k='oak',n=6,axis=(1,0,0),start=0,box=0,ends=(None,None),span=(0,1),bands={}):
 rs=path(centers,radii,n,axis,start,box)
 t=span[0]+lengthmap(rs)*(span[1]-span[0])
 for j,(r,q) in enumerate(zip(rs,rs[1:])):
  style=bands.get(j,colstyle(k,t[j],t[j+1],bool(box)))
  connect(r,q,style)
 capauto(rs[0],ends[0],True);capauto(rs[-1],ends[1]);return rs
def wheel(x,y,z,r,d,k='wheel',n=12,edge='iron',crop=0):
 l=[ellipse(0,0,h,2*r,2*r,n)[:,[2,0,1]]+[x,y,z] for h in [-d*.5,d*.5]]
 connect(*l,band(edge,repeat=n//2))
 zone=(crop,crop,1-crop,1-crop)
 cap(l[0],k,True,(1,2),zone);cap(l[1],k,False,(1,2),zone)
def tilt(r,angle=0,h=0):
 c=r.mean(0);return (r-c)@A([[cos(angle),sin(angle),h],[-sin(angle),cos(angle),0],[0,0,1]])+c
class Mesh:
 def __init__(self,name,limit):
  global mesh
  self.name=name; self.limit=limit; self.faces=[]; mesh=self
 def count(self):return sum(len(p)-2 for p,k,st in self.faces)
 def build(self,debug=False,trim=True):
  vmap={};tri=[]; tex=[]; keys=[]
  def idx(p):
   key=tuple(np.round(p,6))
   return vmap.setdefault(key,len(vmap))
  for p,k,st in self.faces:
   vids=[idx(s) for s in p]
   uv=paint.uv(k,st)
   if len(p)==3:t=[(0,1,2)]
   elif len(p)==4:
    opts=[[(0,1,2),(2,3,0)],[(1,2,3),(3,0,1)]]
    def qual(pair):
     i,j,l=pair[0]; m=pair[1][1]
     a=np.cross(p[j]-p[i],p[l]-p[i]);b=np.cross(p[m]-p[l],p[i]-p[l])
     return (np.dot(a,b)/max(1e-18,np.linalg.norm(a)*np.linalg.norm(b)),min(area(p[list(v)]) for v in pair)/max(1e-12,np.linalg.norm(p[i]-p[l])**2))
    t=max(opts,key=lambda t:round(qual(t)[0],2)+.1*qual(t)[1])
   else:t=mathutils.geometry.tessellate_polygon([[mathutils.Vector(pos) for pos in p]])
   for ids in t:
    ids=list(ids)
    ar=area(p[ids]);u=uv[ids];b,c=u[1:]-u[0];pix=abs(b[0]*c[1]-b[1]*c[0])*.5
    if ar<1e-9:raise ValueError((self.name,k,p,ids))
    if debug and (pix/ar)**.5*1024<69: print('density',self.name,k,int((pix/ar)**.5*1024),np.round(p[ids].mean(0),2))
    tri.append([vids[i] for i in ids]);tex.extend(u);keys.append(k)
  self.tris=np.asarray(tri);self.xyz=A(list(vmap))
  self.st=A(tex).reshape(-1,3,2);self.keys=keys
  if trim and not self.name.endswith('-far'):
   import check
   hidden=set(check.visibility(self))
   if hidden:
    self.faces=[(self.xyz[f],k,(st*1024-paint.tiles[k][0])/paint.tiles[k][1]) for i,(f,k,st) in enumerate(zip(self.tris,self.keys,self.st)) if i not in hidden]
    return self.build(debug,False)
  m=bpy.data.meshes.new(self.name)
  m.from_pydata(list(vmap),[],tri);m.update()
  uv=m.uv_layers.new(name='UVMap')
  uv.data.foreach_set('uv',((A(tex)-[0,1])*[1,-1]).astype('f').ravel())
  m.shade_smooth();m.set_sharp_from_angle(angle=1.02)
  ob=bpy.data.objects.new(self.name,m);bpy.context.collection.objects.link(ob)
  self.ob=ob
  edges={}; seen=set();ds=list(range(len(vmap)))
  for t in tri:
   for a,b in zip(t,t[1:]+t[:1]):
    if (a,b) in seen:print('winding!',self.name,self.xyz[[a,b]])
    seen.add((a,b)); e=tuple(sorted([a,b]));edges[e]=edges.get(e,0)+1
    if ds[b]!=ds[a]:
     x,y=ds[a],ds[b];ds=[x if d==y else d for d in ds]
  self.shells=len(set(ds));self.open=[k for k,val in edges.items() if val==1]
  self.info=f'{self.name:18s} {len(tri):4d}/{self.limit}t {self.shells} shells {len(self.open)} open edges '+str(self.xyz.min(0).round(3))+' '+str(self.xyz.max(0).round(3))
  print(self.info)
  return ob
 def export(self,image):
  # Serialize Blender's evaluated face corners. Hard edges and UV seams split vertices.
  m=self.ob.data
  normals=np.empty(len(m.loops)*3,'f');m.corner_normals.foreach_get('vector',normals)
  ix=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ix)
  uv=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',uv)
  def yup(a):return a[:,[0,2,1]]*[1,1,-1]
  data,indices=np.unique(np.column_stack((yup(self.xyz[ix]),yup(normals.reshape(-1,3)),abs(uv.reshape(-1,2)-[0,1]))).astype('<f'),axis=0,return_inverse=True)
  blocks=bytearray();views=[];accessors=[]
  def datachunk(b):
   while len(blocks)%4:blocks.append(0)
   views.append(dict(buffer=0,byteOffset=len(blocks),byteLength=len(b)))
   blocks.extend(b);return len(views)-1
  for a,typ in zip([data[:,:3],data[:,3:6],data[:,6:],indices.flatten().astype('<H')],['VEC3','VEC3','VEC2','SCALAR']):
   accessors.append(dict(bufferView=datachunk(a.tobytes()),componentType=5123 if typ=='SCALAR' else 5126,count=len(a),type=typ))
  accessors[0].update(min=data[:,:3].min(0).tolist(),max=data[:,:3].max(0).tolist())
  lamp=self.name=='flame'
  mat=dict(name='lit_shine' if lamp else 'set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})
  prim=dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),material=0,indices=3)
  name='hard-light' if lamp else 'hard'
  j=dict(asset=dict(version='2.0',generator='Blender 5.1 / Slatemoor'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=[prim])],extensionsUsed=['KHR_materials_unlit'],materials=[mat],textures=[dict(source=0)],images=[dict(name='Slatemoor',bufferView=datachunk(image),mimeType='image/jpeg')],accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(blocks))])
  meta=json.dumps(j,separators=(',',':')).encode()
  meta+=b' '*(-len(meta)%4);blocks+=b'\0'*(-len(blocks)%4)
  with open('out/m2-'+self.name+'.glb','wb') as fp:fp.write(struct.pack('<4s4I',b'glTF',2,28+len(meta)+len(blocks),len(meta),0x4e4f534a)+meta+struct.pack('<II',len(blocks),0x004e4942)+blocks)

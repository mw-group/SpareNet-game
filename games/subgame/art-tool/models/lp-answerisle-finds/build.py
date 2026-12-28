from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
tau=2*pi
A=np.array
def norm(v): return A(v)/np.linalg.norm(v)
def lerp(a,b,t):return (1-t)*A(a)+t*A(b)
def circle(n,offset=0):
 return [(cos(tau*(i+offset)/n),sin(tau*(i+offset)/n)) for i in range(n)]
def xy(r,a):return A([r*cos(a),r*sin(a)])
class Atlas:
 def __init__(self):self.maps=[]
 def tile(self,w,h,fn,*vals):
  self.maps.append((w,h,fn,vals))
  return len(self.maps)-1
 def pack(self,scale):
  rects=[(0,0,1024,1024)]
  boxes={};self.boxes=boxes
  for key in sorted(range(len(self.maps)),key=lambda i:-max(self.maps[i][:2])):
   w,h=self.maps[key][:2];w,h=[int(scale*x)+12 for x in (w,h)]
   choices=[]
   for x,y,a,b in rects:
    for i,j,flip in [(w,h,False),(h,w,True)]:
     if i<=a and j<=b:choices.append((min(a-i,b-j),max(a-i,b-j),y,x,i,j,flip))
   if not choices:return False
   _,_,y,x,i,j,flip=min(choices);boxes[key]=(x,y,i,j,flip)
   nexts=[]
   for X,Y,W,H in rects:
    if x+i<=X or x>=X+W or y+j<=Y or y>=Y+H:nexts.append((X,Y,W,H));continue
    if x>X:nexts.append((X,Y,x-X,H))
    if y>Y:nexts.append((X,Y,W,y-Y))
    if x+i<X+W:nexts.append((x+i,Y,X+W-x-i,H))
    if y+j<Y+H:nexts.append((X,y+j,W,Y+H-y-j))
   rects=[r for r in nexts if not any(r!=s and r[0]>=s[0] and r[1]>=s[1] and r[0]+r[2]<=s[0]+s[2] and r[1]+r[3]<=s[1]+s[3] for s in nexts)]
  return True
 def uv(self,k,u,v):
  x,y,w,h,flip=self.boxes[k]
  if flip:u,v=v,u
  return ((x+6+u*(w-12))/1024,(y+6+v*(h-12))/1024)
 def bake(self):
  scale=1.6
  while not self.pack(scale):scale-=.012
  print('chart count, scale, coverage',len(self.maps),scale,sum((w-12)*(h-12) for x,y,w,h,f in self.boxes.values())/1024**2)
  img=np.ones((1024,1024,4),'f')
  img[:,:,:3]=[.28,.19,.12]
  for key,(w,h,fn,values) in enumerate(self.maps):
   x,y,i,j,flip=self.boxes[key]
   Y,X=np.mgrid[:j,:i]
   U,V=(X-5.5)/(i-12),(Y-5.5)/(j-12)
   if flip:U,V=V,U
   # Two by two supersampling and a six texel bleed, also at the chart corners
   out=0
   for du,dv in [(-.25,.25),(.25,.25),(-.25,-.25),(.25,-.25)]:
    u=clamp(U+du/(w*scale));v=clamp(V+dv/(h*scale))
    out=out+fn(u,v,*values)*.25
   out=out+(np.random.default_rng(key+36).normal(size=U.shape)*1.35)[...,None]
   out=clamp(out/255)
   img[y:y+j,x:x+i,:3]=np.where(out<=.04045,out/12.92,((out+.055)/1.055)**2.4)
  relight(img,self)
  im=bpy.data.images.new('Tidepool',width=1024,height=1024,float_buffer=True)
  im.pixels.foreach_set(img.ravel());im.update()
  sc=bpy.context.scene;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
  im.save_render(os.path.abspath('tmp/color.jpg'),scene=sc)
  self.raw=Path('tmp/color.jpg').read_bytes()
atlas=Atlas()
tile=atlas.tile
class Surface:
 def __init__(self,n):
  self.name=n;models[n]=self;self.v=[];self.f=[];self.uv=[]
 def pt(self,p):
  self.v.append(A(p,dtype=float));return len(self.v)-1
 def ring(self,pts):return [self.pt(x) for x in pts]
 def face(self,vs,k,uv):
  if len(vs)==4:
   for ids in ((0,1,2),(0,2,3)):self.face([vs[j] for j in ids],k,[uv[j] for j in ids])
  else:
   assert len(vs)==len(uv)==3
   self.f.append(vs);self.uv.append([(k,*q) for q in uv])
 def bridge(self,a,b,k,lo,hi,skip=(),ua=None,ub=None):
  n=len(a);sockets={}
  for j in range(n):
   l=(j+1)%n; vs=[a[j],a[l],b[l],b[j]]
   if j in skip:sockets[j]=vs;continue
   if ua is None:
    uv=[(j/n,lo),((j+1)/n,lo),((j+1)/n,hi),(j/n,hi)]
   else:uv=[ua[j],ua[l],ub[l],ub[j]]
   self.face(vs,k,uv)
  return sockets
 def fan(self,a,p,k,lo,hi,rev=False,ua=None,center=(.5,.5)):
  n=len(a)
  for j in range(n):
   l=(j+1)%n;vs=[a[j],a[l],p]
   uv=[(j/n,lo),((j+1)/n,lo),((j+.5)/n,hi)] if ua is None else [ua[j],ua[l],center]
   if rev:vs.reverse();uv.reverse()
   self.face(vs,k,uv)
 def lathe(self,rings,vs,k,base=None,top=None,holes={}):
  socks={}
  for i,(a,b) in enumerate(zip(rings,rings[1:])):
   socks[i]=self.bridge(a,b,k,vs[i],vs[i+1],holes.get(i,()))
  if base is not None:self.fan(rings[0],self.pt(base),k,vs[0],0,True)
  if top is not None:self.fan(rings[-1],self.pt(top),k,vs[-1],1)
  return socks
 def fit(self):
  ref=refs[self.name][1]['v'];v=A(self.v)
  self.v=(v-v.min(0))/np.ptp(v,0)*np.ptp(ref,0)+ref.min(0)
 def export(self):
  n=self.name;self.fit()
  print(n,len(self.f),'/',budgets[n])
  assert len(self.f)<=budgets[n]
  uv=np.array([[atlas.uv(*q) for q in tri] for tri in self.uv])
  assert uv.min()>=-1e-6 and uv.max()<=1.00001
  # Blender mesh is the master for the triangle and normal buffers
  o=obj('hard-light' if n=='d-glass' else 'hard',self.v,self.f,solid,uv)
  m=o.data
  m.polygons.foreach_set('use_smooth',np.ones(len(self.f),dtype=bool));m.update()
  # Check adjacency and component orientation, flip a complete shell if needed
  rev=check(self.v,self.f,n)
  norm=np.array([v.normal[:] for v in m.vertices])
  for i in rev:norm[i]*=-1
  vals=[];tris=[];tab={}
  for face,tuv in zip(self.f,uv):
   tri=[]
   for id,(u,v) in zip(face,tuv):
    key=(id,round(u,7),round(v,7))
    if key not in tab:
     tab[key]=len(vals)
     x,y,z=self.v[id];a,b,c=norm[id];vals.append((x,z,-y,a,c,-b,u,1-v))
    tri.append(tab[key])
   if face[0] in rev:tri.reverse()
   tris.append(tri)
  write(n,A(vals,dtype='<f4'),A(tris,dtype='<u2'))
  bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(m)
def check(verts,faces,n):
 ed=collections.Counter();adj=collections.defaultdict(set)
 for i,j,k in faces:
  for a,b in ((i,j),(j,k),(k,i)):
   ed[a,b]+=1;adj[a].add(b);adj[b].add(a)
 for a,b in ed:
  if ed[a,b]!=1 or ed[b,a]!=1:raise ValueError((n,'edge',a,b,ed[a,b],ed[b,a]))
 tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
 hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j])]
 assert not hits,(n,hits[:8])
 flip=set()
 for part in components(faces):
  ff=A([face for face in faces if face[0] in part]);vol=np.sum(np.linalg.det(verts[ff]))
  if vol<0:flip.update(part)
 return flip
def components(faces):
 adj=collections.defaultdict(set)
 for tri in faces:
  for i in tri:adj[i].update(tri)
 seen=set();parts=[]
 for i in adj:
  if i in seen:continue
  part=set();stack=[i]
  while stack:
   v=stack.pop()
   if v not in part:part.add(v);stack.extend(adj[v]-part)
  seen|=part;parts.append(part)
 return parts
def write(name,v,f):
 lit=name=='d-glass'
 node='hard-light' if lit else 'hard'
 P=lambda idx:dict(bufferView=idx)
 data=bytearray();views=[];acc=[]
 for a,typ in [(v[:,:3],'VEC3'),(v[:,3:6],'VEC3'),(v[:,6:],'VEC2'),(f.flatten(),'SCALAR'),(atlas.raw,None)]:
  b=a.tobytes() if typ else a
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
  data+=b;data+=b'\0'*(-len(data)%4)
  if typ:
   acc.append(dict(bufferView=len(acc),componentType=5123 if typ=='SCALAR' else 5126,type=typ,count=len(a)))
 acc[0].update(min=v[:,:3].min(0).tolist(),max=v[:,:3].max(0).tolist())
 g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Tidepool'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],
  nodes=[dict(mesh=0,name=node)],meshes=[dict(name=node,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
  materials=[dict(name='lit_shine' if lit else 'solid',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
  textures=[dict(source=0)],images=[dict(name='Tidepool',mimeType='image/jpeg',bufferView=4)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(data))])
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
models={}
exec(Path('lighting.py').read_text())
exec(Path('paint.py').read_text())
clear()
solid=emission("solid",(.7,.6,.5))
exec(Path("forms.py").read_text())
exec(Path('islands.py').read_text());atlas.bake()
for n,s in models.items():s.export()
assert set(models)==set(names)
exec(Path('validate.py').read_text())
sheet(W=1600,H=2512,samples=24)
exec(Path('review.py').read_text())

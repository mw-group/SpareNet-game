import bpy,bmesh,numpy as np,os,math,json,struct
from mathutils import Vector
from math import sin,cos,pi,sqrt,atan2
from paint import uv,create
from __main__ import keys
import importlib
limits=[2630,2720,1670,1170,1060,880,1140]
tau=pi*2
def lerp(a,b,t):return a+(b-a)*t
def angles(n,o=0):return [tau*(i+o)/n for i in range(n)]
def edges(n):
 for i in range(n):yield i,(i+1)%n
def boxuv(tile,u=0,v=0,s=1,t=1):
 return [uv(tile,x,y) for x,y in [(u,v),(s,v),(s,t),(u,t)]]
class Sculpt:
 def __init__(self,key,mat='hard'):
  self.key=key
  self.verts={};self.fs=[];self.coords=[];self.mats=[];self.part=mat
 def face(self,pts,uvs):
  vs=[self.verts.setdefault((round(x,6),round(-d,6),round(h,6)),len(self.verts)) for x,d,h in pts]
  assert len(set(vs))==len(vs) and len(uvs)==len(vs),(self.key,pts)
  self.fs.append(vs)
  self.coords.append(uvs)
  self.mats.append(self.part)
 def quad(self,a,b,c,d,tile,*uvs):
  self.face([a,b,c,d],boxuv(tile,*uvs))
 def panel(self,pts,tile,fn):
  self.face(pts,[uv(tile,*fn(*p)) for p in pts])
 def cap(self,pts,tile,offset=0,sx=.47,sy=.47):
  self.face(pts,[uv(tile,.5+sx*sin(t),.5-sy*cos(t)) for t in angles(len(pts),offset)])
 def join(self,P,Q,tile,y=1,z=0,rep=1,skip=(),off=0,width=(0,1)):
  n=len(P)
  assert n==len(Q)
  for i,j in edges(n):
   if i in skip:continue
   a=((i+off)*rep/n+1.e-7)%1-1.e-7;b=a+rep/n
   self.quad(P[i],P[j],Q[j],Q[i],tile,lerp(*width,a),y,lerp(*width,b),z)
 def loft(self,rings,pattern,rep=1,cap0=None,cap1=None,off=0):
  if cap0:self.cap(rings[0],cap0,off)
  for i,(P,Q) in enumerate(zip(rings,rings[1:])):
   data=pattern[i]
   if isinstance(data,str):data=(data,1,0)
   tile,y,z,*r=data
   self.join(P,Q,tile,y,z,r[0] if r else rep,off=off)
  if cap1:self.cap(rings[-1],cap1,off)
 def finish(self):
  import verify
  verify.fit(self)
  me=bpy.data.meshes.new(self.key)
  me.from_pydata(list(self.verts),[],self.fs)
  tex=me.uv_layers.new(name='Guild')
  mats=list(dict.fromkeys(self.mats))
  if 'soft' in mats:mats.sort(reverse=True)
  for m in mats:me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
  for p,cs,m in zip(me.polygons,self.coords,self.mats):
   p.material_index=mats.index(m)
   for l,c in zip(p.loop_indices,cs):tex.data[l].uv=c
  bm=bmesh.new()
  bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bad=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
  if bad:print('open',self.key,len(bad),[[tuple(round(x,4) for x in v.co) for v in e.verts] for e in bad[:5]])
  short=[e.calc_length() for e in bm.edges if e.calc_length()<.00999]
  if short:print('small',len(short),min(short), [[tuple(round(x,4) for x in v.co) for v in e.verts] for e in bm.edges if e.calc_length()<.00999][:4])
  bm.to_mesh(me);bm.free();me.update()
  me.calc_loop_triangles()
  from mathutils.bvhtree import BVHTree
  tris=[tuple(t.vertices) for t in me.loop_triangles]
  tree=BVHTree.FromPolygons(list(self.verts),tris,all_triangles=True)
  cross=[(a,b) for a,b in tree.overlap(tree) if a<b and set(tris[a]).isdisjoint(tris[b])]
  if cross:
   print(self.key,len(cross),'crossings')
   for a,b in cross[:3]:print(np.round(np.array([list(self.verts)[v] for t in [a,b] for v in tris[t]]),3).tolist())
  me.set_sharp_from_angle(angle=math.radians(55))
  for p in me.polygons:p.use_smooth=True
  ob=bpy.data.objects.new(self.key,me);bpy.context.scene.collection.objects.link(ob)
  print(self.key,len(me.loop_triangles),'tri',len(me.vertices),'verts',mats,'budget',limits[keys.index(self.key)])
  assert len(me.loop_triangles)<=limits[keys.index(self.key)] and not (bad or short or cross)
  export(me,self.key,mats)
  bpy.data.objects.remove(ob,do_unlink=True)
  bpy.data.meshes.remove(me)
def export(me,key,mats):
 # Keep identical JPEG payload, material assignments and mesh names across the seven containers.
 buf=bytearray()
 doc={'asset':{'version':'2.0','generator':'Blender 5.1 / Tallow'},'scene':0,'scenes':[{'nodes':list(range(len(mats)))}],'nodes':[],'meshes':[],'materials':[],'textures':[{'source':0}],'bufferViews':[],'accessors':[]}
 def blob(a):
  while len(buf)%4:buf.append(0)
  doc['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(a)})
  buf.extend(a)
  return len(doc['bufferViews'])-1
 def acc(x,n):
  a=np.array(x,dtype='<f4' if n>1 else '<u2')
  d={'bufferView':blob(a.tobytes()),'count':len(a),'type':('','SCALAR','VEC2','VEC3')[n],'componentType':5126 if n>1 else 5123}
  if n>1:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  doc['accessors'].append(d)
  return len(doc['accessors'])-1
 def yup(x):return x[0],x[2],-x[1]
 tex=me.uv_layers.active.data
 for i,m in enumerate(mats):
  name={'hard':'solid','hard-light':'lit_shine','soft':'wax'}[m]
  doc['nodes'].append({'name':m,'mesh':i})
  doc['materials'].append({'name':name,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.75,'baseColorTexture':{'index':0}}})
  inds=[];unique={}
  for f in me.loop_triangles:
   if f.material_index!=i:continue
   for l in f.loops:
    p=yup(me.vertices[me.loops[l].vertex_index].co)
    n=yup(me.corner_normals[l].vector)
    t=(tex[l].uv.x,1-tex[l].uv.y)
    inds.append(unique.setdefault((p,n,t),len(unique)))
  p,n,t=zip(*unique)
  doc['meshes'].append({'name':('hard.001' if m.endswith('-light') else m),'primitives':[{'attributes':{'POSITION':acc(p,3),'NORMAL':acc(n,3),'TEXCOORD_0':acc(t,2)},'indices':acc(inds,1),'material':i}]})
 doc['images']=[{'bufferView':blob(open('guild.jpg','rb').read()),'mimeType':'image/jpeg','name':'Guild'}]
 doc['buffers']=[{'byteLength':len(buf)}]
 js=json.dumps(doc,separators=(',',':')).encode()
 js+=b' '*(-len(js)%4);buf+=b'\0'*(-len(buf)%4)
 with open('out/p-'+key+'.glb','wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<2I',len(buf),0x004e4942)+buf)
def run(args):
 if not args or not os.path.exists('guild.jpg'):create()
 for k in keys:
  if args and k not in args and 'all' not in args:continue
  s=Sculpt(k)
  mod={'door-iron':'doors','door-wood':'doors','door-wax':'honey','door-gate':'gate','seal':'stone','pillar':'stone','valve':'valve'}[k]
  importlib.import_module(mod).model(s)
  s.finish()
 if not args or 'check' in args:
  import verify
  verify.run()
 if not args or 'sheet' in args:
  import gallery
  gallery.render()

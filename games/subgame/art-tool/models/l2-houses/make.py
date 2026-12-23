"""Slatemoor. Run python3 make.py to build all, or node blender.mjs make.py -- near / far / review."""
import sys,os,math,json,struct,subprocess
from pathlib import Path
from math import pi,cos,sin,sqrt,atan2
import numpy as np
home=Path(__file__).resolve().parent
os.chdir(home)
for folder in ["tmp","out"]:Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(home))
from trims import *
if 'bpy' not in sys.modules:
 try: import bpy
 except ImportError:
  for command in [['python3','atlas.py'],['node','blender.mjs','make.py','--','near'],['python3','preview.py','bake'],['node','blender.mjs','make.py','--','far'],['python3','preview.py','sheet']]:
   subprocess.run(command,check=True)
  sys.exit()
import bpy, bmesh
from mathutils import Vector
from collections import Counter,defaultdict
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--'] or ['all']
def helper(*a):
 subprocess.run(['python3',*a],check=True,cwd=home)
if args[0]=='all':
 helper('atlas.py')
 args=['near','all']
def V(a):return Vector(a)
def mix(a,b,t):return a+(b-a)*t
def lin(n):return [i/n for i in range(n+1)]
def edges(a):return zip(a,a[1:])
def cycle(a):return zip(a,a[1:]+a[:1])
def inv(a):return list(reversed(a))
def init():
 global pts,faces,st,ids,mats
 pts=[];faces=[];st=[];ids={};mats=[]
def add(p):
 a=tuple(round(float(x),5) for x in p)
 if a not in ids:ids[a]=len(pts);pts.append(a)
 return ids[a]
def face(k,p,uv):
 ids1=[add(x) for x in p]
 use=[i for i,t in enumerate(ids1) if t not in ids1[:i]]
 if len(use)<3:return
 faces.append([ids1[i] for i in use])
 if isinstance(k,tuple):
  key,u,v,s,t=k;uv=[(mix(u,s,x),mix(v,t,y)) for x,y in uv];k=key
 st.append([pixel(k,*uv[i]) for i in use]);mats.append(k)
def quad(k,a,b,c,d,u=0,v=0,s=1,t=1):
 face(k,[a,b,c,d],[(u,v),(s,v),(s,t),(u,t)])
def planar(k,p,ix=0,iy=1):
 x=[a[ix] for a in p];y=[a[iy] for a in p]
 face(k,p,[((s-min(x))/max(.0001,max(x)-min(x)),(max(y)-t)/max(.0001,max(y)-min(y))) for s,t in zip(x,y)])
def strip(k,a,b,us=None,v=0,t=1):
 if us==None:us=lin(len(a)-1)
 for i,(u,s) in enumerate(edges(us)):quad(k,a[i],a[i+1],b[i+1],b[i],u,v,s,t)
def tie(k,a,b,n=1,v=0,t=1,phase=0):
 # rings in top to bottom order, divide at material repeats
 m=len(a)
 for i in range(m):
  j=(i+1)%m;l=(i-phase)%m;g=l*n//m
  ia=math.ceil(g*m/n);ib=math.ceil((g+1)*m/n)
  quad(k,a[i],a[j],b[j],b[i],(l-ia)/(ib-ia),v,(l+1-ia)/(ib-ia),t)
def roundrect(w,d,z,b=.15,x=0,y=0):
 return [(x+u,y+v,z) for u,v in [(-w+b,-d),(w-b,-d),(w,-d+b),(w,d-b),(w-b,d),(-w+b,d),(-w,d-b),(-w,-d+b)]]
def ring(n,x,y,z,w,d=None,offset=0):
 return [(x+w*cos(2*pi*i/n+offset),y+(w if d==None else d)*sin(2*pi*i/n+offset),z) for i in range(n)]
def course(k,a,b,v=0,t=1): # rectangular bevel courses
 for i,(x,y) in enumerate(cycle(a)):
  j=(i+1)%8;quad(k,x,y,b[j],b[i],0,v,1 if i%2==0 else .19,t)
def axisline(a,b):
 w=(V(b)-V(a)).normalized();u=w.cross(V((0,0,1)) if abs(w.z)<.97 else V((0,1,0))).normalized()
 return u,w.cross(u),w
def rod(path,rs,n,ks,cap=None,start=None,angle=0,dirs=None,div=1):
 # continuously loft a cambred beam or a turned fitting along a centreline
 u,v,w=axisline(path[0],path[-1])
 if dirs:u=V(dirs);v=w.cross(u).normalized()
 loops=[]
 for i,p in enumerate(path):
  w=(V(path[min(len(path)-1,i+1)])-V(path[max(0,i-1)])).normalized()
  v=w.cross(u).normalized();u=v.cross(w)
  r=rs[i];x,y=r if isinstance(r,tuple) else (r,r)
  L=[V(p)+u*(x*cos(angle+2*pi*j/n))+v*(y*sin(angle+2*pi*j/n)) for j in range(n)]
  loops.append(L)
 for i,(a,b) in enumerate(edges(loops)):
  k=ks if type(ks)!=list else ks[i]
  if type(k)==str and k in ['tar','oak','rope','post','iron','deep','brass','slate','rock','farbeam']:
   for j,(x,y) in enumerate(cycle(a)):
    s=0 if j%2==0 else 1
    quad(k,x,b[j],b[(j+1)%n],y,0,s,1,1-s)
  else:tie(k,b,a,div)
 for k,L in [(cap,loops[-1]),(start,loops[0])]:
  if k:face(k,L,[(.5+.5*cos(angle+2*pi*i/n),.5-.5*sin(angle+2*pi*i/n)) for i in range(n)])
 return loops
def part(k,p,axes=(0,1)):planar(k,p,*axes)
def export(name,limit):
 global obj
 me=bpy.data.meshes.new('hard')
 me.from_pydata(pts,[],faces);me.update()
 uv=me.uv_layers.new(name='Paint')
 for poly,tex in zip(me.polygons,st):
  for i,(x,y) in zip(poly.loop_indices,tex):
   uv.data[i].uv=(x/1024,1-y/1024)
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 # Orient each shell by volume. All ground openings are below zero.
 fs=set(bm.faces);count=0
 while fs:
  f=fs.pop();group=[f];count+=1
  for g in group:
   for e in g.edges:
    for h in e.link_faces:
     if h in fs:fs.remove(h);group.append(h)
  if sum(f.calc_area()*f.normal.dot(f.calc_center_median()) for f in group)<0:bmesh.ops.reverse_faces(bm,faces=group)
 bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
 me.materials.append(mat)
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
 tr=me.loop_triangles;tri=len(tr)
 debuggeo(obj,me,faces,mats)
 print(name,tri,'/',limit,'shells',count,'bounds',np.round([np.min(pts,0),np.max(pts,0)],3))
 seen=Counter();tiny=0;low=[]
 for f in tr:
  if f.area<1e-6:tiny+=1
  for e in f.edge_keys:seen[e]+=1
  x,y,z=[V(me.uv_layers[0].data[i].uv)*1024 for i in f.loops]
  d=sqrt(abs((y-x).cross(z-x))/max(2e-12,2*f.area))
  if d<69 and f.center.z>0:low.append((mats[f.polygon_index],round(d),round(f.area,2)))
 print('boundary',sum(1 for e in seen if seen[e]==1),'nonmanifold',sum(1 for e in seen if seen[e]>2),'tiny',tiny,'density adjustments before UV fit',len(low),Counter(k for k,d,a in low).most_common(10))
 # Write the final triangulation, using Blender's computed loop normals.
 verts={};data=[];idx=[]
 for f in tr:
  uv0=[(me.uv_layers[0].data[l].uv[0]*1024,(1-me.uv_layers[0].data[l].uv[1])*1024) for l in f.loops]
  if not name.endswith('far') and f.center.z>-.03:uv0=resolve(mats[f.polygon_index],uv0,f)
  for l,(tx,ty) in zip(f.loops,uv0):
   i=me.loops[l].vertex_index
   x,y,z=me.vertices[i].co;u,v=me.uv_layers[0].data[l].uv
   a,b,c=me.corner_normals[l].vector
   rec=(x,z,-y,a,c,-b,float(tx/1024),float(ty/1024))
   if rec not in verts:verts[rec]=len(data);data.append(rec)
   idx.append(verts[rec])
 raw=bytearray();views=[];acc=[]
 def append(s,**kw):
  while len(raw)%4:raw.extend(b'\0')
  views.append(dict(buffer=0,byteOffset=len(raw),byteLength=len(s),**kw));raw.extend(s);return len(views)-1
 def attr(tab,fmt,kind,ct):
  arr=np.array(tab,dtype=fmt);a=dict(bufferView=append(arr.tobytes(),target=34963 if ct==5123 else 34962),componentType=ct,count=len(arr),type=kind)
  if len(acc)==0:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  acc.append(a);return len(acc)-1
 D=np.array(data);A=dict(POSITION=attr(D[:,:3],'<f4','VEC3',5126),NORMAL=attr(D[:,3:6],'<f4','VEC3',5126),TEXCOORD_0=attr(D[:,6:],'<f4','VEC2',5126))
 ix=attr(idx,'<u2','SCALAR',5123)
 image=append(Path('tmp/set.jpg').read_bytes())
 doc=dict(asset=dict(version='2.0',generator='Slatemoor / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[dict(attributes=A,indices=ix,material=0)])],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],textures=[dict(source=0)],images=[dict(name='set',mimeType='image/jpeg',bufferView=image)],buffers=[dict(byteLength=len(raw))],bufferViews=views,accessors=acc)
 head=json.dumps(doc,separators=(',',':')).encode()
 head+=b' '*(-len(head)%4);raw+=b'\0'*(-len(raw)%4)
 out=struct.pack('<4s4I',b'glTF',2,28+len(head)+len(raw),len(head),0x4e4f534a)+head+struct.pack('<II',len(raw),0x004e4942)+raw
 Path('out/m2-'+name+'.glb').write_bytes(out)
 Path('tmp/'+name+'.txt').write_text(str((tri,count,tiny,limit))+'\n'+'\n'.join(map(str,low)))
 me.name='built-'+name
def loadfiles(*names):
 for p in names:
  if os.path.exists(p+'.py'):exec(compile(Path(p+'.py').read_text(),p+'.py','exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('set');mat.use_nodes=True
nodes=mat.node_tree.nodes;nodes.clear()
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(home/'tmp/set.jpg'))
em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
mat.node_tree.links.new(tex.outputs['Color'],em.inputs['Color']);mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
loadfiles('density','houses','tower','engines','distant','review')
if args[0]=='far':
 distant()
else:
 for key,fn in [('a','house(False)'),('b','house(True)'),('winder','tower()'),('wheel','wheel()'),('pump','pump()'),('beam','beam()')]:
  if args[0] in ('near','review',key) and fn.split('(')[0] in globals():eval(fn)
 if 'review' in args:review()
 if 'all' in args:
  helper('preview.py','bake')
  distant()
  helper('preview.py','sheet')
if args[0]=='validate':
 files=sorted(Path('out').glob('m2-*.glb'))
 assert len(files)==11
 for f in files:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  status=bpy.ops.import_scene.gltf(filepath=str(f.resolve()))
  assert 'FINISHED' in status
  o,=bpy.context.scene.objects
  assert o.type=='MESH' and o.data.name=='hard'
  assert len(o.data.uv_layers)==1 and len(o.data.color_attributes)==0
  assert len(o.data.materials)==1 and o.data.materials[0].name=='set'
  assert len(o.data.polygons)==int(Path('tmp/'+f.stem[3:]+'.txt').read_text().split(',')[0][1:])
  assert np.allclose(np.array(o.matrix_world),np.eye(4))
  print('Reimported',f.name,len(o.data.polygons))

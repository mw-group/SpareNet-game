"""Rebuild with node blender.mjs make.py
Optional arguments: model names, --preview, --reuse, --sheet, --build-only, --validate.
No add-ons. The reference armature is evaluated directly from glTF for frame zero."""
import os,sys,json,struct,subprocess
import bpy,bmesh,numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root);sys.path.insert(0,root)
from models import makers
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
subset=[k for k in makers if k in args] or list(makers)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
def py(*args):subprocess.run(['python3',*args],check=True)
def fname(k):return 'tmp/'+k+('.png' if k=='casement' else '.jpg')
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def encode(g,buf):
 while len(buf)%4:buf+=bytes(1)
 g['buffers']=[{'byteLength':len(buf)}];s=json.dumps(g,separators=(',',':')).encode()
 s+=b' '*(-len(s)%4)
 return struct.pack('<4sIII4s',b'glTF',2,len(s)+len(buf)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf
def build(key):
 clear()
 g=dict(asset={'version':'2.0','generator':'Blender 5.1 / Field arms'},scene=0,scenes=[dict(nodes=[])],extensionsUsed=['KHR_materials_unlit'],nodes=[],meshes=[],bufferViews=[],accessors=[],materials=[],textures=[{'source':0}])
 buf=bytearray()
 def view(data):
  buf.extend(bytes(-len(buf)%4));v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)));buf.extend(data);return v
 def acc(data,dim,f=True):
  a=np.asarray(data,dtype='<f4' if f else '<u2')
  b=dict(bufferView=view(a.tobytes()),componentType=5126 if f else 5123,count=len(a),type=dim)
  if f:b.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  g['accessors'].append(b);return len(g['accessors'])-1
 g['images']=[dict(bufferView=view(open(fname(key),'rb').read()),mimeType='image/png' if key=='casement' else 'image/jpeg',name=key)]
 for name in (['Washi','Mist'] if key=='casement' else ['Washi']):
  mat=dict(name=name,extensions={'KHR_materials_unlit':{}},doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))
  if name=='Mist':mat.update(alphaMode='MASK',alphaCutoff=.5)
  g['materials'].append(mat)
 stats=[];counts=0
 for j,m in enumerate(makers[key]()):
  # Build the artist mesh in Blender, keep the authored seams on the face corners
  mesh=bpy.data.meshes.new(m.name)
  mesh.from_pydata([(x,-z,y) for x,y,z in m.verts],[],m.faces);mesh.update()
  layer=mesh.uv_layers.new(name='Wash')
  for f,uv in zip(mesh.polygons,m.uv):
   for i,(u,v) in zip(f.loop_indices,uv):layer.data[i].uv=(u/512,1-v/512)
  bm=bmesh.new();bm.from_mesh(mesh)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.faces.ensure_lookup_table();bm.faces.index_update()
  todo=set(bm.verts);shells=[]
  while todo:
   shell=set();stack=[todo.pop()]
   while stack:
    v=stack.pop();shell.add(v)
    for e in v.link_edges:
     w=e.other_vert(v)
     if w in todo:todo.remove(w);stack.append(w)
   shells.append(len(shell))
  bvh=BVHTree.FromBMesh(bm)
  overlaps=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
  print('CHECK',m.name,len(bm.faces),'triangles, islands',sorted(shells),'self intersections',len(overlaps),overlaps[:10],flush=True)
  bm.to_mesh(mesh);bm.free();mesh.update()
  ob=bpy.data.objects.new(m.name,mesh);bpy.context.collection.objects.link(ob)
  assert not mesh.validate(verbose=True)
  # serialize Blender's geometry with the UV splits required for glTF
  values=[];ids=[];mapping={}
  for f in mesh.polygons:
   for i in f.loop_indices:
    k=mesh.loops[i].vertex_index;vert=mesh.vertices[k]
    u,v=mesh.uv_layers.active.data[i].uv;key0=(k,round(u,7),round(v,7))
    if key0 not in mapping:
     mapping[key0]=len(values)
     x,y,z=vert.co;nx,ny,nz=vert.normal
     if vert.normal.length<.98:nx,ny,nz=f.normal
     values.append([x,z,-y,nx,nz,-ny,u,1-v])
    ids.append(mapping[key0])
  V=np.array(values)
  attr=dict(POSITION=acc(V[:,:3],'VEC3'),NORMAL=acc(V[:,3:6],'VEC3'),TEXCOORD_0=acc(V[:,6:],'VEC2'))
  g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attr,indices=acc(ids,'SCALAR',False),material=int(m.name=='glass'))]))
  g['nodes'].append(dict(name=m.name,mesh=j));g['scenes'][0]['nodes'].append(j)
  stats.append([m.name,len(ids)//3,len(shells)]);counts+=len(ids)//3
 assert counts<=dict(pendulum=600,coatstand=700,umbrella=650,casement=450,pillow=160)[key]
 # Each state is directly viewable in standard glTF software.
 if key=='umbrella':g['scenes']=[dict(name='closed',nodes=[0]),dict(name='open',nodes=[1])]
 if key=='casement':g['scenes']=[dict(name='intact',nodes=[0,1]),dict(name='broken',nodes=[0,2])]
 open('out/sw-'+key+'.glb','wb').write(encode(g,buf))
 json.dump(stats,open('tmp/'+key+'.json','w'))

def read(path):
 b=open(path,'rb').read();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n])
 def view(i):
  v=g['bufferViews'][i];offset=28+n+v.get('byteOffset',0);return b[offset:offset+v['byteLength']]
 def attr(k):
  a=g['accessors'][k];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],a['count']*d,a.get('byteOffset',0)).reshape(a['count'],d)
 return g,attr,view
def mat(img,mask):
 material=bpy.data.materials.new('Unlit');material.use_nodes=True
 nd=material.node_tree.nodes;link=material.node_tree.links.new;nd.clear()
 tex=nd.new('ShaderNodeTexImage');tex.image=img
 em=nd.new('ShaderNodeEmission');link(tex.outputs[0],em.inputs[0])
 out=nd.new('ShaderNodeOutputMaterial')
 if mask:
  test=nd.new('ShaderNodeMath');test.operation='GREATER_THAN';test.inputs[1].default_value=.499;link(tex.outputs['Alpha'],test.inputs[0])
  tp=nd.new('ShaderNodeBsdfTransparent');mix=nd.new('ShaderNodeMixShader');link(test.outputs[0],mix.inputs[0]);link(tp.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2])
  link(mix.outputs[0],out.inputs[0])
 else:link(em.outputs[0],out.inputs[0])
 return material
def create(name,V,F,Q,material):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,-z,y) for x,y,z in V],[],F.tolist());mesh.update()
 layer=mesh.uv_layers.new(name='Wash')
 coords=Q[F.ravel()].copy();coords[:,1]=1-coords[:,1]
 layer.data.foreach_set('uv',coords.astype('f').ravel())
 mesh.materials.append(material)
 return mesh
library={};poses={}
def source(key):
 if key in library:return library[key]
 file=('refs/' if key in ['sword','hero'] else 'out/')+'sw-'+key+'.glb'
 g,attr,view=read(file);materials=[]
 for mi,ma in enumerate(g['materials']):
  im=g['images'][g['textures'][ma['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
  path=f'tmp/proof-{key}-{mi}.'+im['mimeType'].split('/')[-1]
  open(path,'wb').write(view(im['bufferView']))
  materials.append(mat(bpy.data.images.load(os.path.abspath(path)),ma.get('alphaMode')=='MASK'))
 library[key]=(g,attr,materials);return library[key]
def asset(key,part='',pose=''):
 idx=(key,part,pose)
 if idx in poses:return poses[idx]
 g,attr,materials=source(key);meshes=[]
 if pose:
  a=next(a for a in g['animations'] if a['name']==pose)
  nodes={i:n.copy() for i,n in enumerate(g['nodes'])}
  for c in a['channels']:
   s=a['samplers'][c['sampler']];nodes[c['target']['node']][c['target']['path']]=attr(s['output'])[0]
  worlds={}
  def world(i):
   if i in worlds:return worlds[i]
   n=nodes[i];x,y,z,w=n.get('rotation',[0,0,0,1])
   from mathutils import Quaternion
   R=np.array(Quaternion((w,x,y,z)).to_matrix());M=np.eye(4)
   M[:3,:3]=R*n.get('scale',[1,1,1]);M[:3,3]=n.get('translation',[0,0,0])
   for k,p in nodes.items():
    if i in p.get('children',[]):M=world(k)@M;break
   worlds[i]=M;return M
  grips={n['name']:world(i) for i,n in nodes.items() if n.get('name') in ['gripL','gripR']}
  skin=g['skins'][0];W=np.stack([world(i) for i in skin['joints']])@attr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 else:grips={}
 for m in g['meshes']:
  name=m['name']
  if key=='hero' and name=='sword':continue
  if key=='umbrella' and name!=part:continue
  if key=='casement' and name not in ['frame',part]:continue
  for p in m['primitives']:
   a=p['attributes'];V=attr(a['POSITION']);F=attr(p['indices']).reshape(-1,3);Q=attr(a['TEXCOORD_0'])
   if pose:
    B=W[attr(a['JOINTS_0'])];weights=attr(a['WEIGHTS_0'])
    M=np.einsum('ijkl,ij->ikl',B,weights)
    V=np.einsum('ijk,ik->ij',M,np.c_[V,np.ones(len(V))])[:,:3]
   meshes.append(create(name,V,F,Q,materials[p.get('material',0)]))
 poses[idx]=meshes,grips;return poses[idx]
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def inst(key,part='',pose='',transform=None):
 meshes,grips=asset(key,part,pose);obs=[]
 for mesh in meshes:
  ob=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(ob)
  if transform is not None:ob.matrix_world=C@Matrix(transform)@C.inverted()
  obs.append(ob)
 return obs,grips
def rot(az,el=0,roll=0):
 return Matrix.Rotation(radians(roll),4,'Y')@Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
def bounds(obs):
 V=np.array([tuple(o.matrix_world@v.co) for o in obs for v in o.data.vertices])
 return V.min(0),V.max(0)
def place(obs,x,z,angle,scale=1):
 for o in obs:o.matrix_world=angle@o.matrix_world
 a,b=bounds(obs);c=(a+b)*.5
 transform=Matrix.Translation((x,0,z))@Matrix.Scale(scale,4)@Matrix.Translation(Vector(-c))
 for o in obs:o.matrix_world=transform@o.matrix_world
 return b-a
def render(name,w,h,wide,samples=3):
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.cycles.use_denoising=False
 sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=8
 sc.render.film_transparent=True;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
 sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
 cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.ortho_scale=wide*max(1,h/w)
 ob=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(ob);sc.camera=ob
 ob.location=(0,-12,0);ob.rotation_euler=(radians(90),0,0)
 bpy.ops.render.render(write_still=True)
def preview(key,part):
 clear()
 if key in ['pendulum','coatstand']:
  w,h,wide=1350,1450,2.32
  specs=[(0,0),(90,0),(180,0),(-47,23)]
 elif key=='pillow':
  w,h,wide=1400,960,1.32;specs=[(0,84),(0,-85),(35,29),(0,0)]
 else:w,h,wide=1450,1260,2.64;specs=[(0,0),(180,0),(88,6),(-42,19)]
 for i,(az,el) in enumerate(specs):
  obs,_=inst(key,part)
  if key in ['pendulum','coatstand']:x,z=(i-1.5)*wide/4,0
  else:x,z=(i%2-.5)*wide/2,(.5-i//2)*wide*h/(2*w)
  place(obs,x,z,rot(az,el))
 render(key+part+'-review',w,h,wide)
 py('-c',f"from PIL import Image;i=Image.open('tmp/{key}{part}-review.png');b=Image.new('RGB',i.size,(131,129,127));b.paste(i,mask=i.getchannel('A'));b.save('tmp/{key}{part}-check.png')")
if '--validate' in args:
 exec(open('importcheck.py').read())
elif '--sheet' not in args:
 if '--reuse' not in args:py('paint.py',*subset)
 for k in subset:build(k)
 if '--build-only' not in args:
  for k in subset:
   for part in {'casement':['glass','shards'],'umbrella':['open','closed']}.get(k,['']):preview(k,part)
if '--sheet' in args or (len(subset)==5 and not set(args).intersection(['--preview','--build-only','--validate'])):
 exec(open('sheet.py').read())

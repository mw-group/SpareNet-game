"""Rebuild the drowned coast. Run node blender.mjs make.py
Options: -- check (additional views), -- quick (previews only)"""
import os,sys,json,math,struct,subprocess, pathlib
import bpy, numpy as np
from mathutils import Vector, Matrix
root=pathlib.Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
for folder in ('out','tmp'):(root/folder).mkdir(exist_ok=True)
import shapes as sh
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def external(py,*args):
 env={k:v for k,v in os.environ.items() if not k.startswith('PYTHON')}
 subprocess.run(['/opt/homebrew/bin/python3',py,*args],cwd=root,check=True,env=env)
external('paint.py')
atlas=json.load(open('tmp/map.json')); jpeg=open('tmp/coast.jpg','rb').read()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
img=bpy.data.images.load(str(root/'tmp/mip.png'))
mat=bpy.data.materials.new('set');mat.use_nodes=True
N=mat.node_tree.nodes;L=mat.node_tree.links
N.clear();out=N.new('ShaderNodeOutputMaterial');emit=N.new('ShaderNodeEmission')
paint=N.new('ShaderNodeTexImage');paint.image=img
L.new(paint.outputs[0],emit.inputs[0]);L.new(emit.outputs[0],out.inputs[0]);N.active=paint
limits={'jetty':420,'rowboat':480,'oar':60,'wreck':1100,'net':380,'roll':180,'buoy':260,'trap':180,'stake':70,'tidepost':420,'jetty-far':50,'wreck-far':90}
def uvpoint(c):
 k,u,v=c;x,y,w,h=atlas[k]
 assert -.00001<=u<=1.00001 and -.00001<=v<=1.00001,c
 return ((x+w*u)/1024,1-(y+h*(1-v))/1024)
def build(name,fn):
 sh.start();fn()
 assert len(sh.tris)<=limits[name]
 mesh=bpy.data.meshes.new('hard')
 mesh.from_pydata([(x,-z,y) for x,y,z in sh.verts],[],[f for f,uv in sh.tris]);mesh.update()
 layer=mesh.uv_layers.new(name='UVMap')
 for p,(_,uv) in zip(mesh.polygons,sh.tris):
  for i,co in zip(p.loop_indices,uv):layer.data[i].uv=uvpoint(co)
 mesh.materials.append(mat);mesh.update()
 print(name,len(mesh.polygons),'/',limits[name], 'triangles',flush=True)
 return mesh
def write(name,mesh):
 # Directly serialize Blender's evaluated triangles, split only at UV seams / hard edges.
 buf=bytearray();views=[];accessors=[]
 def push(b):
  buf.extend(b'\0'*(-len(buf)%4));views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)));buf.extend(b);return len(views)-1
 def acc(a,typ,t=5126):
  v=np.array(a,'<f4' if t==5126 else '<u2');d=dict(bufferView=push(v.tobytes()),componentType=t,count=len(a),type=typ)
  if len(accessors)==0:d.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  accessors.append(d);return len(accessors)-1
 xyz=[];norm=[];uv=[];ix=[];lut={}
 for f in mesh.polygons:
  for l in f.loop_indices:
   index=mesh.loops[l].vertex_index;x,y,z=mesh.vertices[index].co
   nx,ny,nz=mesh.corner_normals[l].vector;u,v=mesh.uv_layers.active.data[l].uv
   key=(index,nx,ny,nz,u,v)
   if key not in lut:
    lut[key]=len(xyz);xyz.append((x,z,-y));norm.append((nx,nz,-ny));uv.append((u,1-v))
   ix.append(lut[key])
 attrs=dict(POSITION=acc(xyz,'VEC3'),NORMAL=acc(norm,'VEC3'),TEXCOORD_0=acc(uv,'VEC2'))
 prim=dict(attributes=attrs,indices=acc(ix,'SCALAR',5123),material=0)
 material=dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}})
 im=dict(bufferView=push(jpeg),mimeType='image/jpeg',name='coast')
 gl=dict(asset=dict(version='2.0',generator='Drowned Coast / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[prim])],extensionsUsed=['KHR_materials_unlit'],materials=[material],textures=[dict(source=0)],images=[im],accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(buf))])
 J=json.dumps(gl,separators=(',',':')).encode();J+=b' '*(-len(J)%4);buf.extend(b'\0'*(-len(buf)%4))
 with open('out/m3-'+name+'.glb','wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,len(J)+len(buf)+28,len(J),b'JSON')+J+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
meshes={}
for name in limits:
 fn=getattr(sh,{'rowboat':'boat'}.get(name,name.replace('-','_')),None)
 if fn:
  meshes[name]=build(name,fn)
  if 'quick' not in args:write(name,meshes[name])
def camera():
 cam=bpy.data.cameras.new('proof');cam.type='ORTHO';cam.clip_end=2000
 ob=bpy.data.objects.new('proof',cam);scene.collection.objects.link(ob);scene.camera=ob
 ob.location=(0,0,500)
 scene.render.engine='BLENDER_WORKBENCH'
 scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE';scene.display.shading.show_specular_highlight=False
 scene.display.shading.show_object_outline=False;scene.display.shading.show_cavity=False;scene.display.shading.show_shadows=False
 scene.display.render_aa='8';scene.display.shading.show_backface_culling=True
 scene.render.film_transparent=True;scene.render.resolution_percentage=100;scene.render.image_settings.color_mode='RGBA'
 scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
 if 'cpu' in args:
  scene.render.engine='CYCLES';scene.cycles.samples=2;scene.cycles.use_denoising=False
 return cam
cam=camera()
def render(slots,W,H,file,ss=1):
 cam.ortho_scale=max(W,H)*.1;scene.render.resolution_x=W*ss;scene.render.resolution_y=H*ss
 obs=[]
 for name,x,y,w,h,az,el,*opts in slots:
  me=meshes[name];o=bpy.data.objects.new(name,me);scene.collection.objects.link(o);obs.append(o)
  R=Matrix.Rotation(math.radians(el-90),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
  if opts and opts[0]=='cross':R=Matrix.Rotation(math.radians(90),4,'Z')@R
  pts=np.array([list(R@v.co) for v in me.vertices]);lo=pts.min(0);hi=pts.max(0)
  sc= min(w/(hi-lo)[0],h/(hi-lo)[1]) if not opts or opts[0]=='cross' else opts[0]
  move=V3(x+w/2-W/2,H/2-y-h/2,0)-sc*(lo+hi)*.5
  o.matrix_world=Matrix.Translation(Vector(move*.1))@Matrix.Scale(sc*.1,4)@R
 scene.render.filepath=str(root/'tmp'/(file+'.png'));bpy.ops.render.render(write_still=True)
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
V3=lambda x,y,z:np.array((x,y,z))
if 'check' in args or len(meshes)<12:
 for page in range(0,len(meshes),5):
  items=list(meshes)[page:page+5];slots=[]
  for j,name in enumerate(items):
   for i,(az,el) in enumerate([(0,6),(90,5),(180,9),(-90,4),(51,31),(-123,22)]):
    slots.append((name,i*300+10,j*270+10,280,250,az,el))
  render(slots,1800,270*len(items),'proof'+str(page))
if len(meshes)==12:
 exec(open('layout.py').read())
if 'large' in args:
 render([(m,a*770+18,b*430+10,735,408,az,el) for b,m in enumerate(['wreck','rowboat','jetty']) for a,(az,el) in enumerate([(33,21),(-117,36)])],1540,1290,'large')

if 'quick' not in args:external('validate.py')
if 'roundtrip' in args and 'quick' not in args:
 # Exercise the independent importer and compare the full triangle soup in Blender space.
 def triangles(m):
  return np.array([[m.vertices[i].co[:] for i in p.vertices] for p in m.polygons])
 def texcoords(m):
  return np.array([l.uv[:] for l in m.uv_layers.active.data])
 for name,source in meshes.items():
  result=bpy.ops.import_scene.gltf(filepath=str(root/'out'/('m3-'+name+'.glb')))
  assert 'FINISHED' in result,name
  obj=next(o for o in scene.objects if o.type=='MESH')
  loaded=obj.data
  assert np.allclose(np.array(obj.matrix_world),np.eye(4),atol=1e-5)
  assert np.allclose(triangles(loaded),triangles(source),atol=1e-6)
  assert np.allclose(texcoords(loaded),texcoords(source),atol=1e-6)
  assert any(t.type=='TEX_IMAGE' and tuple(t.image.size)==(1024,1024) for t in loaded.materials[0].node_tree.nodes)
  bpy.data.objects.remove(obj,do_unlink=True)
  print('Read back',name,'OK')

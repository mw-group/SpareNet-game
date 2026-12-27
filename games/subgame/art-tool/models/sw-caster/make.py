"""node blender.mjs make.py [audit] [render]"""
import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
import bpy
from stress import *
from paint import atlas
from copy import deepcopy
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
# Blender's native glTF importer provides an animatable rest rig for the studio.
def readrgb(path):
 im=bpy.data.images.load(str(Path(path).resolve()))
 a=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(a)
 return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
def bake(ms):
 Path('tmp/hero.jpg').write_bytes(hero.block(hero.g['images'][0]['bufferView']))
 tex=atlas(ms,readrgb('tmp/hero.jpg'),readrgb('concept.png'))
 im=bpy.data.images.new('Cinder',width=768,height=768,alpha=False)
 a=np.ones((768,768,4),'f');a[:,:,:3]=tex[::-1]/255
 im.pixels.foreach_set(a.ravel());im.update()
 im.filepath_raw=str(Path('tmp/lead.jpg').resolve());im.file_format='JPEG'
 bpy.context.scene.render.image_settings.quality=97
 im.save(quality=97)
 mat=bpy.data.materials.new('Oilskin');mat.use_nodes=True;nt=mat.node_tree
 nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
 n=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(tex.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],out.inputs[0]);nt.nodes.active=tex
 return mat
def build(m,material):
 mesh=bpy.data.meshes.new(m.name)
 mesh.from_pydata((m.p@BL*.001).tolist(),[],m.f.tolist());mesh.update(calc_edges=True)
 assert not mesh.validate()
 tex=mesh.uv_layers.new(name='Oilskin')
 tex.data.foreach_set('uv',np.float32(m.map/[768,-768]+[0,1]).ravel())
 mesh.materials.append(material)
 ob=bpy.data.objects.new(m.name,mesh);bpy.context.collection.objects.link(ob)
 for b in bones:ob.vertex_groups.new(name=b)
 for i,w in enumerate(m.w):
  for b,a in w.items():ob.vertex_groups[b].add([i],a,'REPLACE')
 m.obj=ob
 m.N=np.array([v.normal[:] for v in mesh.vertices])@BL
 m.p=np.array([v.co[:] for v in mesh.vertices])@BL*1000.
 assert np.allclose(np.linalg.norm(m.N,axis=1),1,atol=.001)
def export(ms):
 ref=hero.g;idx={i:j for j,i in enumerate(i for i,n in enumerate(hero.nodes) if 'mesh' not in n)}
 nodes=[]
 for i in idx:
  node=deepcopy(hero.nodes[i]);nodes.append(node)
  if 'children' in node:node['children']=[idx[j] for j in node['children'] if j in idx]
  if node['name']=='sw-human':root=idx[i]
 sk=deepcopy(hero.skin);sk['joints']=[idx[i] for i in sk['joints']]
 g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Caster'),scenes=[dict(nodes=[root])],scene=0,nodes=nodes,skins=[sk],images=[],textures=[dict(source=0)],materials=deepcopy(ref['materials']),meshes=[],accessors=[],bufferViews=[],extensionsUsed=['KHR_materials_unlit'])
 g['materials'][0]['name']='Oilskin';buf=bytearray()
 def chunk(b):
  g['bufferViews'].append(dict(buffer=0,byteLength=len(b),byteOffset=len(buf)))
  buf.extend(b);buf.extend(bytes(-len(buf)%4))
  return len(g['bufferViews'])-1
 def acc(x,bounds=False):
  x=np.ascontiguousarray(x);a=dict(bufferView=chunk(x.tobytes()),componentType={'f':5126,'B':5121,'H':5123}[x.dtype.char],type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[x.shape[1]],count=len(x))
  if bounds:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  g['accessors'].append(a);return len(g['accessors'])-1
 sk['inverseBindMatrices']=acc(hero.fetch(hero.skin['inverseBindMatrices']))
 g['images']=[dict(name='Cinder',mimeType='image/jpeg',bufferView=chunk(Path('tmp/lead.jpg').read_bytes()))]
 for m,cap in zip(ms,[1214,2923,884,1164]):
  assert len(m.f)<=cap
  nodes[root]['children'].append(len(nodes));nodes.append(dict(name=m.name,mesh=len(g['meshes']),skin=0))
  a,f=np.unique(np.c_[m.f.ravel(),m.map.reshape(-1,2).round(6)],axis=0,return_inverse=True)
  i=a[:,0].astype(int)
  J=np.zeros((len(m.p),4),'u1');W=np.zeros_like(J,'f')
  for j,w in enumerate(m.w):
   for k,(b,x) in enumerate(w.items()):J[j,k]=bones.index(b);W[j,k]=x
  att=dict(POSITION=acc(np.float32(m.p[i]@GL*.001),True),NORMAL=acc(np.float32(m.N[i]@GL)),TEXCOORD_0=acc(np.float32(a[:,1:]/768)),WEIGHTS_0=acc(W[i]),JOINTS_0=acc(J[i]))
  g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=att,material=0,indices=acc(f.reshape(-1,1).astype('<u2')))]))
 g['buffers']=[dict(byteLength=len(buf))]
 js=json.dumps(g,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 Path('out/sw-caster.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 test=File('out/sw-caster.glb')
 assert np.array_equal(hero.ibm,test.ibm) and hero.joints==test.joints
 for i,m in enumerate(ms):assert np.allclose(test.geo(i)['p'][test.geo(i)['f']],m.p[m.f],atol=.001)
def import_result():
 options=bpy.ops.import_scene.gltf.get_rna_type().properties.keys()
 kw={'disable_bone_shape':True} if 'disable_bone_shape' in options else {}
 bpy.ops.import_scene.gltf(filepath=str(Path('out/sw-caster.glb').resolve()),**kw)
models=model()
if 'reimport' not in args:
 mat=bake(models)
 for m in models:build(m,mat)
 export(models)
 if 'audit' in args or 'rest' in args:
  from checks import check
  check(models,args)
 if 'render' in args:
  import_result()
  for m in models:bpy.data.objects.remove(m.obj,do_unlink=True)
  scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
  sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_object_outline=False;sh.show_cavity=False;sh.show_shadows=False
  scene.world=bpy.data.worlds.new('Studio');scene.world.color=(.43,.41,.39)
  scene.view_settings.view_transform='Standard'
  scene.render.resolution_x=1200;scene.render.resolution_y=1350;scene.render.resolution_percentage=100
  bpy.ops.object.camera_add(location=(0,-4,.92),rotation=(pi/2,0,0))
  scene.camera=bpy.context.object;scene.camera.data.type='ORTHO';scene.camera.data.ortho_scale=1.96
  scene.render.filepath=str(Path('tmp/blender.png').resolve())
  bpy.ops.render.render(write_still=True)
 if 'detail' in args:
  from detail import detail
  detail(models)
 if 'locate' in args:
  from checks import locate
  locate(models)
if 'render' not in args:
 # Check the actual interchange file again in a clean Blender scene.
 bpy.ops.wm.read_factory_settings(use_empty=True)
 import_result()
 live=list(bpy.context.scene.objects)
 rig,=[o for o in live if o.type=='ARMATURE']
 assert rig.name=='sw-human' and set(rig.data.bones.keys())==set(bones)
 assert not bpy.data.actions and not bpy.data.cameras and not bpy.data.lights
 # Blender may generate a bone display Icosphere during glTF import.
 objects=[o for o in live if o.type=='MESH' and o.find_armature()==rig]
 print('After Blender import',[(o.name,o.type,o.data.name if o.data else None) for o in live])
 assert sorted(o.name for o in objects)==sorted(m.name for m in models)
 assert len([n for n in File('out/sw-caster.glb').nodes if 'mesh' in n])==4
 actual=File('out/sw-caster.glb')
 assert [o['name'] for o in actual.g['meshes']]==[m.name for m in models]
 for m in models:
  obj,=[o for o in objects if len(o.data.polygons)==len(m.f)]
  assert obj.find_armature()==rig
  assert np.allclose(np.array(obj.matrix_world),np.eye(4))
  assert len(obj.data.polygons)==len(m.f) and len(obj.data.uv_layers)==1
  assert not obj.data.color_attributes and not obj.data.shape_keys
  assert all(1<=len(v.groups)<=4 for v in obj.data.vertices)
 print('Blender reimport passed')

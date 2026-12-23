import bpy, sys, os, time
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for sub in ('tmp','out'):(root/sub).mkdir(exist_ok=True)
sys.path.insert(0, str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('build directory',root, args, bpy.app.version_string, flush=True)
import json, struct, itertools
import numpy as np
import mathutils as mu
import model, paint
from math import radians, sin, cos
start=time.monotonic()
def load_png(f):
 im=bpy.data.images.load(str(root/f));im.colorspace_settings.name='Non-Color'
 w,h=im.size
 a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 return np.rint(a.reshape(h,w,4)[::-1,:,:3]*255)
def image_from(pixels,name):
 h,w=pixels.shape[:2]
 im=bpy.data.images.new(name,width=w,height=h,alpha=False)
 data=np.ones((h,w,4),'f');data[:,:,:3]=pixels[::-1]/255
 im.pixels.foreach_set(data.ravel());im.update()
 return im
def save_jpeg(pixels):
 im=image_from(pixels,'post-office')
 im.filepath_raw=str(root/'tmp/last.jpg')
 im.file_format='JPEG'
 im.save(quality=97)
 bpy.data.images.remove(im)
 return (root/'tmp/last.jpg').read_bytes()
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_percentage=100
scene.display.render_aa='8'
shade=scene.display.shading
shade.light='FLAT';shade.color_type='TEXTURE';shade.show_object_outline=False
shade.show_shadows=False;shade.show_cavity=False;shade.show_specular_highlight=False;shade.show_backface_culling=True
material=bpy.data.materials.new('set');material.use_nodes=True
node=material.node_tree.nodes.new('ShaderNodeTexImage');material.node_tree.nodes.active=node
material.node_tree.links.new(node.outputs[0],material.node_tree.nodes.get('Principled BSDF').inputs[0])
camera=bpy.data.cameras.new('Inspection');camera.type='ORTHO';camera.clip_end=600
cam=bpy.data.objects.new('Inspection',camera);scene.collection.objects.link(cam);scene.camera=cam
objects={}
def construct(m):
 m.stats()
 me=bpy.data.meshes.new('hard')
 me.from_pydata([(x,-y,z) for x,y,z in m.v],[],m.f)
 me.update()
 assert not me.validate(verbose=True),m.name
 layer=me.uv_layers.new(name='Trims')
 layer.data.foreach_set('uv',np.array(list(itertools.chain(*m.t)),dtype='f').ravel())
 me.calc_loop_triangles()
 obj=bpy.data.objects.new(m.name,me)
 scene.collection.objects.link(obj)
 me.materials.append(material);obj.hide_render=True
 # Match the engine's coordinate system. Get the actual Blender tessellation, including cut stone.
 indices=np.array([t.vertices[:] for t in me.loop_triangles])
 if m.attachments:
  import seating
  seating.place(m,me,indices)
  indices=np.array([t.vertices[:] for t in me.loop_triangles])
 pos=np.array(m.v,dtype='f')[:,[0,2,1]]
 loops=np.array([t.loops[:] for t in me.loop_triangles])
 uvs=np.array(list(itertools.chain(*m.t)),dtype='f')[loops]
 m.points=pos[indices];m.tex=uvs
 if "review" in args:
  import collision
  collision.review(m)
 objects[m.name]=(obj,m)
 return m
def view(name,angle,elev,wh,out,framing=1.13):
 obj,m=objects[name]
 obj.hide_render=False
 a=radians(angle);el=radians(elev)
 vec=mu.Vector((sin(a)*cos(el),-cos(a)*cos(el),sin(el)))
 rot=(-vec).to_track_quat('-Z','Y')
 cam.rotation_euler=rot.to_euler()
 local=np.array([rot.inverted()@v.co for v in obj.data.vertices])
 c=mu.Vector((local.min(0)+local.max(0))*.5)
 cam.location=rot@c+vec*45
 w,h=wh
 camera.ortho_scale=max(np.ptp(local[:,0])/w,np.ptp(local[:,1])/h)*max(w,h)*framing
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.filepath=str(root/'tmp'/(out+'.png'))
 bpy.ops.render.render(write_still=True)
 obj.hide_render=True
def main():
 atlas=paint.palette(load_png)
 print('palette',time.monotonic()-start)
 near=[model.wall(s) for s in ('long','high','low','end')]+[model.floor(),model.stairs(),model.pillar(),model.gallery(),model.hand()]
 near.append(model.gate(False))
 near.append(model.front())
 for m in near:construct(m)
 finish(near,atlas)
 jpg=save_jpeg(atlas)
 node.image=bpy.data.images.load(str(root/'tmp/last.jpg'))
 for obj,m in objects.values():export(m,jpg)
 if 'dist' in args:compare()
 if not args or 'sheet' in args:presentation()
 for task in args:
  if task.startswith('see='):
   for n in task[4:].split(','):
    view(n,26,17,(880,760),'v-'+n)
  if task.startswith('look='):
   n=task[5:]
   for i,(a,e) in enumerate([(0,0),(180,5),(90,4),(-40,23),(-90,0),(24,6)]):
    view(n,a,e,(1160,960) if i<5 else (320,240),'look'+str(i))
 if 'fit' in args:fit_test()
 print('seconds',time.monotonic()-start)

def finish(near,atlas):
 import distance
 for m in near:
  if m.name in distance.bounds:
   distance.bake(m,atlas)
   construct(distance.build(m.name))
def export(m,jpeg):
 # Serialize the evaluated tessellation directly to keep identical JPEG bytes in every GLB.
 blob=bytearray()
 views=[];access=[]
 def view(buf,target=None):
  while len(blob)%4:blob.append(0)
  v=dict(buffer=0,byteLength=len(buf),byteOffset=len(blob))
  if target:v['target']=target
  views.append(v);blob.extend(buf)
  return len(views)-1
 def accessor(a,kind):
  fl=kind!='SCALAR'
  a=np.ascontiguousarray(a,dtype='<f4' if fl else '<u2')
  acc=dict(bufferView=view(a.tobytes(),34962 if fl else 34963),componentType=5126 if fl else 5123,count=len(a),type=kind)
  if not access:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  access.append(acc);return len(access)-1
 pos=m.points;uv=m.tex.copy();uv[:,:,1]=1-uv[:,:,1]
 normals=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
 sizes=np.linalg.norm(normals,axis=1)
 assert np.min(sizes)>1e-7,m.name
 normals=normals/np.maximum(sizes[:,None],1e-10)
 components=np.concatenate([pos,np.repeat(normals[:,None,:],3,axis=1),uv],axis=2)
 verts,idx=np.unique(components.reshape(-1,8),axis=0,return_inverse=True)
 prim=dict(attributes=dict(POSITION=accessor(verts[:,:3],'VEC3'),NORMAL=accessor(verts[:,3:6],'VEC3'),TEXCOORD_0=accessor(verts[:,6:],'VEC2')),indices=accessor(idx.ravel(),'SCALAR'),material=0)
 jpeg_view=view(jpeg)
 gltf=dict(asset=dict(version="2.0",generator="Blender 5.1 / Dead Letter Office"),scene=0,scenes=[dict(nodes=[0])],
  nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[prim])],extensionsUsed=['KHR_materials_unlit'],
  materials=[dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0.,roughnessFactor=1.))],
  textures=[dict(source=0)],images=[dict(name='Letters',mimeType='image/jpeg',bufferView=jpeg_view)],
  accessors=access,bufferViews=views,buffers=[dict(byteLength=len(blob))])
 data=json.dumps(gltf,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4);blob+=bytes(-len(blob)%4)
 content=struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(blob),b'BIN\0')+blob
 (root/'out'/('m5-'+m.name+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,len(content)+12)+content)
def presentation():
 import subprocess
 stats={n:[len(m.points),m.shells] for n,(obj,m) in objects.items()}
 (root/'tmp/info.json').write_text(json.dumps(stats))
 for name in objects:
  category=name.replace('-far','')
  pair={'front':[(12,7),(-147,16)],'arch':[(-23,10),(145,17)],'gallery':[(21,23),(-151,-19)],'floor':[(-23,41),(142,23)],'hand':[(14,8),(144,15)],'stairs':[(-29,24),(142,22)],'pillar':[(9,9),(-131,21)]}.get(category,[(22,12),(-147,19)])
  dims=(1320,1100) if name=='front' else (896,772)
  for i,(a,e) in enumerate(pair):view(name,a,e,dims,'s-'+name+'-'+str(i),1.06)
 subprocess.run(['python3','sheet.py'],cwd=root,check=True)
 order=['front','front-far','wall-high','wall-high-far','wall-long','wall-long-far','wall-end','wall-end-far','arch','arch-far','wall-low','floor','stairs','gallery','pillar','hand']
 notes=['# The Great Post Office','', 'Each file embeds the same 1024 × 1024 JPEG. All use one opaque material `set`, one mesh `hard` and no vertex colours. Shell counts use connected mesh edges before UV and normal splits.','', '| Model | Triangles | Shells |','|---|---:|---:|']
 for n in order:notes.append('| m5-'+n+' | '+str(stats[n][0])+' | '+str(stats[n][1])+' |')
 notes+=['','The quill is a separate part and the dial is bare for the game to drive. The dial is centred at (0, 9.60, 2.348) in glTF. The fit test places the quill pivot at (0, 9.60, 2.42). Walkable wall heights are 1.51, 3.41, 4.61 and 7.10 m. The gallery deck and final tread meet at 3.40 m. Buried bases are open.','','## Reservations','','The far bakes soften the bramble and the small arch seal. At a steep angle the simpler roof edges are easier to spot. The masonry repeat shows most along a long run of wall. The broken wall caps keep their level walking surfaces, so their damage is mostly at the edges.','','Rebuild in the project folder with `node blender.mjs make.py`. The sheet uses the installed Python 3 and Pillow.']
 (root/'out/notes.md').write_text('\n'.join(notes)+'\n')
def compare():
 # Fixed scale, 60 m camera, approximately 58 degrees horizontal field of view
 for name in ['front','wall-high','arch','wall-long','wall-end']:
  for key in [name,name+'-far']:
   obj,m=objects[key]
   obj.hide_render=False
   a=radians(-25);vec=mu.Vector((sin(a),-cos(a),.066)).normalized()
   cam.location=mu.Vector((0,0,1.72))+vec*60
   cam.location.z=1.72
   cam.rotation_euler=(mu.Vector((0,0,float(m.points[:,:,1].max())*.47))-cam.location).to_track_quat('-Z','Y').to_euler()
   camera.type='PERSP';camera.lens=32;camera.sensor_width=36
   scene.render.resolution_x=1024;scene.render.resolution_y=520
   scene.render.filepath=str(root/'tmp'/('dist-'+key+'.png'))
   bpy.ops.render.render(write_still=True)
   obj.hide_render=True
 camera.type='ORTHO'

def fit_test():
 # Round-trip the actual GLBs. No test geometry is written to the files.
 imported={}
 for name,(source,m) in objects.items():
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=str(root/'out'/('m5-'+name+'.glb')))
  obj=bpy.context.selected_objects[0]
  assert obj.type=='MESH' and len(obj.data.polygons)==len(m.points)
  assert np.allclose(source.dimensions,obj.dimensions,atol=1.e-4),name
  mat=obj.active_material
  mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
  imported[name]=obj;obj.hide_render=True
 def place(name,x=0,y=0,z=0,rotation=(0,0,0)):
  ob=imported[name].copy();scene.collection.objects.link(ob)
  ob.hide_render=False
  ob.location=(x,y,z);ob.rotation_mode='XYZ';ob.rotation_euler=rotation
  return ob
 def still(eye,target,filename,lens):
  cam.location=eye;cam.rotation_euler=(mu.Vector(target)-mu.Vector(eye)).to_track_quat('-Z','Y').to_euler()
  camera.type='PERSP';camera.lens=lens
  scene.render.resolution_x=1200;scene.render.resolution_y=852
  scene.render.filepath=str(root/'tmp'/(filename+'.png'))
  bpy.ops.render.render(write_still=True)
  for ob in scene.objects:
   if ob.type=='MESH':ob.hide_render=True
 place('front')
 place('hand',0,-2.42,9.6,(0,radians(-50),0))
 for x in [-6,0,6]:
  place('floor',x,-7,-.13)
 still((5.3,-23,4.45),(0,0,5.78),'on-site',32)
 for x in [-6,0,6]:
  place('wall-high',x)
  place('gallery',x,-.65)
  for y in [-3.7,-9.7]:place('floor',x,y)
 place('stairs',-4.5,-4.85)
 still((3.5,-14,6.4),(-1,-2,2.86),'hall-test',28)
 print('Reimported and checked all',len(imported),'meshes')

if __name__=='__main__':main()

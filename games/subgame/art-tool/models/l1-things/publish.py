from forms import *
from pathlib import Path
import json,struct
import atlas,folio
def export(name,meshes):
 # Direct packing keeps the original JPEG stream, even across material changes.
 bin=bytearray(); views=[];access=[];nodes=[];geometry=[];mats=[]
 def buffer(data,**kw):
  while len(bin)%4:bin.append(0)
  views.append(dict(buffer=0,byteOffset=len(bin),byteLength=len(data),**kw))
  bin.extend(data);return len(views)-1
 def acc(array,n,k):
  a=np.array(array,dtype='<u2' if k==5123 else '<f4')
  kw={'min':a.min(0).tolist(),'max':a.max(0).tolist()} if n==3 else {}
  access.append(dict(bufferView=buffer(a.tobytes(),target=34963 if n==1 else 34962),componentType=k,count=len(a),type={1:'SCALAR',3:'VEC3',2:'VEC2'}[n],**kw))
  return len(access)-1
 for index,me in enumerate(meshes):
  verts=[];ids=[];lookup={}
  for tr in me.loop_triangles:
   for l in tr.loops:
    p=me.vertices[me.loops[l].vertex_index].co;n=me.corner_normals[l].vector
    u,v=me.uv_layers.active.data[l].uv
    point=(p.x,p.z,-p.y,n.x,n.z,-n.y,u,1-v)
    if point not in lookup:lookup[point]=len(verts);verts.append(point)
    ids.append(lookup[point])
  a=np.array(verts)
  attr=dict(POSITION=acc(a[:,:3],3,5126),NORMAL=acc(a[:,3:6],3,5126),TEXCOORD_0=acc(a[:,6:],2,5126))
  label=['hard','hard-light'][index]
  nodes.append(dict(name=label,mesh=index))
  geometry.append(dict(name=label,primitives=[dict(attributes=attr,indices=acc(ids,1,5123),material=index)]))
  mats.append(dict(name=['set','lit_shine'][index],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0)))
 image=buffer(Path('atlas.jpg').read_bytes())
 while len(bin)%4:bin.append(0)
 doc=dict(asset=dict(version='2.0',generator='Blender 5.1 / Waypost'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=geometry,materials=mats,textures=[dict(source=0)],images=[dict(bufferView=image,mimeType='image/jpeg')],bufferViews=views,buffers=[dict(byteLength=len(bin))],accessors=access)
 h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*((-len(h))%4)
 path=Path('out')/(name+'.glb')
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(h)+len(bin)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(bin),b'BIN\0')+bin)
def emission(im):
 mat=bpy.data.materials.new('set');mat.use_nodes=True
 tree=mat.node_tree;tree.nodes.clear()
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
 e=tree.nodes.new('ShaderNodeEmission')
 tree.links.new(tex.outputs[0],e.inputs[0]);o=tree.nodes.new('ShaderNodeOutputMaterial');tree.links.new(e.outputs[0],o.inputs[0]);return mat
def render(models,path='proof',sheet=False,distant=False):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2;s.cycles.use_denoising=False
 s.cycles.max_bounces=0;s.render.film_transparent=False
 s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG'
 s.render.resolution_percentage=100
 bg=atlas.linear(np.array([.992,.956,.885]))
 s.world=bpy.data.worlds.new('Ivory');s.world.use_nodes=True
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
 im=atlas.load('atlas.jpg');im.scale(512,512)
 mat=emission(im)
 cam=bpy.data.cameras.new('proof');s.camera=bpy.data.objects.new('proof',cam);s.collection.objects.link(s.camera)
 cam.type='ORTHO';cam.clip_end=20000
 if sheet:
  W=1600;H=409*((len(models)+1)//2)+105
  s.cycles.samples=12;page=folio.Page(W,H)
 else:
  W=1680;H=430*len(models)
  if distant:W=720;H=106;s.cycles.samples=8
 s.render.resolution_x=W;s.render.resolution_y=H;cam.ortho_scale=max(W,H)
 s.camera.location=(W/2,-H/2,5000)
 for idx,(name,meshes) in enumerate(models.items()):
  if name not in ('kite','bell-cup','horn'):
   import bmesh
   meshes=[me.copy() for me in meshes]
   for me in meshes:
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,-.00001),plane_no=(0,0,1),clear_inner=True)
    bm.to_mesh(me);bm.free()
  for me in meshes:me.materials.clear();me.materials.append(mat)
  p=[v.co.copy() for me in meshes for v in me.vertices]
  if name not in ('kite','bell-cup','horn'):
   p=[x for x in p if x.z>=-.03]
  views=[(-.51,.245), (pi-.72,.33)] if sheet else [(0,.04),(.64,.33),(pi/2,.06),(pi+.42,.23),(-pi/2,.06),(-.33,.15)]
  if name=='kite':views=[(.17,1.06),(pi+.18,-.93)] if sheet else [(0,1.41),(.77,.49),(pi,-1.17),(pi+.65,-.66),(pi/2,.02),(0,.65)]
  if name=='horn':views=[(.46,.18),(pi-.35,-.3)] if sheet else [(0,0),(.61,.31),(pi/2,.06),(pi-.35,-.23),(-pi/2,.06),(.4,.1)]
  if distant:views=[(.15,.03),(1.13,.05)]
  if sheet:views=folio.angles(name);page.label(idx,name)
  for j,(az,el) in enumerate(views):
   r=Matrix.Rotation(el-pi/2,4,'X')@Matrix.Rotation(-az,4,'Z')
   pts=np.array([r@v for v in p]);lo=pts.min(0);hi=pts.max(0)
   if sheet:x=400+(idx%2)*800+(j-.5)*373;y=-263-409*(idx//2);w,h=351,302
   else:x=158+j*306;y=-208-430*idx;w,h=288,373
   if j==5:x=1595;w=h=48
   scale=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))
   if distant:x=idx*60+30;y=-26-52*j;scale=1080/(120*tan(pi/6))
   loc=Vector((x,y,0))-Vector((hi+lo)/2)*scale
   if sheet:page.contact(name,loc,scale,r,p)
   for me in meshes:
    ob=bpy.data.objects.new('proof',me);s.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation(loc)@r@Matrix.Scale(scale,4)
 if sheet:page.mount(emission)
 s.render.filepath=str(Path(path+'.png').resolve())
 bpy.ops.render.render(write_still=True)

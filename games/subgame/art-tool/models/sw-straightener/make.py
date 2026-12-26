"""Run with node blender.mjs make.py in this directory. No addons or Python packages required."""
import os,sys,json,struct,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from sheet import *
from ink import Paint
from collections import Counter
start=time.time()
def log(*s):print('%6.2f'%(time.time()-start),*s,flush=True)
def photo(path):
 im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
 im.colorspace_settings.name='Non-Color'
 w,h=im.size
 pix=np.empty(w*h*4,np.float32)
 im.pixels.foreach_get(pix)
 return pix.reshape(h,w,4)[::-1,:,:3].copy()*255.
def material():
 pic=np.dot(photo('portrait.png'),[.299,.587,.114])
 tex=Paint().paint(pic)
 img=bpy.data.images.new('Pigment',width=1024,height=1024,alpha=False)
 img.pixels.foreach_set(np.concatenate([tex[::-1]/255.,np.ones((1024,1024,1))],axis=2).astype('f').ravel())
 img.file_format='JPEG';img.filepath_raw=os.path.abspath('tmp/ink.jpg');img.save(quality=98)
 mat=bpy.data.materials.new('Ferrogallic');mat.use_nodes=True
 nodes=mat.node_tree.nodes
 samp=nodes.new('ShaderNodeTexImage');samp.image=img
 mat.node_tree.links.new(samp.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
 nodes.active=samp
 return mat,photo('tmp/ink.jpg')
def geometry(m,name,mat):
 me=bpy.data.meshes.new(name)
 me.from_pydata(m.P.tolist(),[],m.F.tolist());me.update()
 uv=me.uv_layers.new(name='Paint')
 uv.data.foreach_set('uv',(m.U/1024*[1,-1]+[0,1]).astype('f').reshape(-1))
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update()
 # The edge tests exclude faces in a vertex's one ring.
 tree=BVHTree.FromBMesh(bm)
 near=[]
 for a in bm.verts:
  for _,n,i,d in tree.find_nearest_range(a.co,.006):
   face=bm.faces[i]
   if a in face.verts or n.dot(a.normal)<.65:continue
   if any(e.other_vert(a) in face.verts for e in a.link_edges):continue
   near.append((a.index,i,round(d,5)))
 hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
 log(name,len(bm.faces),'faces. manifold exceptions',sum(not e.is_manifold for e in bm.edges),'rest crosses',len(hits),hits[:6],'close',len(near),near[:10])
 bm.to_mesh(me);bm.free();me.update();me.materials.append(mat)
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for k in Bones:ob.vertex_groups.new(name=k)
 for i,w in enumerate(m.W):
  for n,value in w.items():ob.vertex_groups[n].add([i],value,'REPLACE')
 for p in me.polygons:p.use_smooth=True
 return ob
def armature(objects):
 name='sw-straightener'
 a=bpy.data.objects.new(name,bpy.data.armatures.new(name))
 bpy.context.collection.objects.link(a)
 bpy.context.view_layer.objects.active=a
 a.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for n,(p,head,tail) in Bones.items():
  b=a.data.edit_bones.new(n)
  b.head=head;b.tail=tail
  b.align_roll(Vector(Y if abs(unit(tail-head)@Y)<.95 else Z))
  if p:b.parent=a.data.edit_bones[p]
 bpy.ops.object.mode_set(mode='OBJECT')
 for obj in objects:
  obj.parent=a
  obj.modifiers.new('Deformation','ARMATURE').object=a
 bpy.context.view_layer.update()
 return a
def glbget(path):
 with open(path,'rb') as f:
  f.seek(12);l,t=struct.unpack('<I4s',f.read(8));doc=json.loads(f.read(l));f.read(8)
  return doc,bytearray(f.read())
def glbwrite(path,doc,buf):
 doc['buffers'][0]['byteLength']=len(buf)
 a=json.dumps(doc,separators=(',',':')).encode()
 a+=b' '*(-len(a)%4);buf+=b'\0'*(-len(buf)%4)
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,len(a)+len(buf)+28,len(a),b'JSON')+a+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def crossings(models,name,poses):
 m,r=models
 faces=m.F.tolist();other=r.F.tolist()
 collisions=Counter();rule=Counter()
 for index,f in enumerate(poses):
  p=m.pose(f);a=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
  b=BVHTree.FromPolygons(r.pose(f).tolist(),other,all_triangles=True)
  overlaps=Counter(tuple(sorted([m.tags[i],m.tags[j]])) for i,j in a.overlap(a) if i<j and not set(faces[i])&set(faces[j]))
  if index<120 and overlaps and name!="test":log(name,index,overlaps)
  collisions.update(overlaps.keys())
  contacts=set(m.tags[i] for i,j in a.overlap(b))
  rule.update(contacts)
  if contacts and name!="test":log("rule contact",name,index,contacts)
  if overlaps and name=='test':log(hard[index],overlaps,'min z',p[:,2].min())
 log(name,'frames with self contact',collisions,'prop',rule)
def publish(arm,models):
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/source.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_normals=True,export_texcoords=True,export_attributes=False,export_all_influences=False,export_rest_position_armature=True)
 g,buf=glbget('tmp/source.glb')
 ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
 log('skin',ids)
 assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
 # explicitly unlit in standards-compliant viewers as well as in the game
 g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
 for mat in g['materials']:
  mat.setdefault('extensions',{})['KHR_materials_unlit']={}
  mat['doubleSided']=False
  mat['pbrMetallicRoughness']['metallicFactor']=0
  mat['pbrMetallicRoughness']['roughnessFactor']=1
 g['animations']=[]
 def add(a,typ):
  a=np.asarray(a,dtype='<f4')
  buf.extend(b'\0'*(-len(buf)%4))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
  buf.extend(a.tobytes())
  spec=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(a),componentType=5126)
  if typ=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
  g['accessors'].append(spec)
  return len(g['accessors'])-1
 rest={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
 arm.animation_data_create()
 for name,l in clips.items():
  action=bpy.data.actions.new(name);action.use_fake_user=True;arm.animation_data.action=action
  times=np.arange(l+1,dtype=float)
  poses=[frame(name,t) for t in times]
  checked=[Pose() for _ in range(l+1)]
  log('bake',name,'IK target error',max(err for p in poses for _,err in p.err))
  anim={'name':name,'samplers':[],'channels':[]};g['animations'].append(anim)
  inp=add(times/30,'SCALAR')
  def channel(n,path,keys):
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
   anim['samplers'].append(dict(input=inp,output=add(keys,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
  for n,(parent,origin,end) in Bones.items():
   pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
   obj=g['nodes'][ids[n]];x,y,z,w=obj.get('rotation',[0,0,0,1])
   base=Quaternion((w,x,y,z));loc0=Vector(obj.get('translation',[0,0,0]))
   rots=[];locs=[];last=None
   for t,pose in zip(times,poses):
    r=pose.r.get(parent,I);p=pose.p.get(parent,O);pr=B(parent) if parent else O
    q=Matrix(rest[n].T@r.T@pose.r[n]@rest[n]).to_quaternion()
    if t in (1,l-1):
     # Both central differences at the cut share the same angular tangent.
     def at(f):
      return Matrix(rest[n].T@f.r.get(parent,I).T@f.r[n]@rest[n]).to_quaternion()
     first=at(poses[0])
     tangent=first.rotation_difference(at(poses[1])).slerp(at(poses[-2]).rotation_difference(first),.5)
     q=first@(tangent if t==1 else tangent.inverted())
    if last is not None and q.dot(last)<0:q.negate()
    last=q
    loc=Vector(rest[n].T@(r.T@(pose.p[n]-p)-(origin-pr)))
    if t in (1,l-1) and n in ('hips','staff','ruler'):
     def local(f):
      return Vector(rest[n].T@(f.r[parent].T@(f.p[n]-f.p[parent])-(origin-pr)))
     loc=local(poses[0])+(local(poses[1])-local(poses[-2]))*(.5 if t==1 else -.5)
    # Recreate the final deformations, including keys at either side of the seam.
    result=checked[int(t)]
    prr=result.r.get(parent,I)
    result.r[n]=prr@rest[n]@np.array(q.to_matrix())@rest[n].T
    result.p[n]=result.p.get(parent,O)+prr@(origin-pr+rest[n]@np.array(loc))
    pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
    nodeq=base@q
    rots.append([nodeq.x,nodeq.y,nodeq.z,nodeq.w])
    if n in ('hips','ruler','staff','root'):
     pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
     locs.append(tuple(loc0+base@loc))
   channel(n,'rotation',rots)
   if locs:channel(n,'translation',locs)
  crossings(models,name,checked[:-1])
  for layer in action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
  arm.animation_data.action=None
 glbwrite('out/sw-straightener.glb',g,buf)
 arm.animation_data.action=bpy.data.actions['idle']
 bpy.context.scene.frame_set(0)
 if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/straightener.blend'))
def proof(models,tex):
 save('tmp/angles.png',preview(models,tex))
 for n in ['walk','walk2']:
  save('tmp/'+n+'.png',np.hstack([draw(models,frame(n,t),tex,240,540,66,-2,5.35,[.18,-.10,2.48],ss=2) for t in np.linspace(0,clips[n],8,endpoint=False)]))
 save('tmp/low.png',np.hstack([draw(models,frame('idle',21),tex,470,800,a,-12,5.08,[.15,0,2.38],ss=2,persp=5) for a in [-29,0,45]]))
 sheet(models,tex)
def workbench(arm,objects):
 # One flat-textured Workbench turntable proof, camera and duplicates never exported.
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_percentage=100;sc.render.resolution_x=1700;sc.render.resolution_y=984
 sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
 camera=bpy.data.cameras.new('Study');camera.type='ORTHO';camera.ortho_scale=11.86
 cam=bpy.data.objects.new('Study',camera);bpy.context.collection.objects.link(cam)
 cam.location=(0,-18,3.22);cam.rotation_euler=(pi/2,0,0);sc.camera=cam
 deps=bpy.context.evaluated_depsgraph_get()
 for ob in objects:
  tmp=bpy.data.meshes.new_from_object(ob.evaluated_get(deps),depsgraph=deps)
  for j,ang in enumerate([0,45,90,135,180]):
   du=bpy.data.objects.new('Flat',tmp);bpy.context.collection.objects.link(du)
   du.location=(2.34*(j-2)-.13,0,0);du.rotation_euler.z=radians(-ang)
  ob.hide_render=True
 sc.render.filepath=os.path.abspath('tmp/workbench.png')
 bpy.ops.render.render(write_still=True)
def notes(models):
 body,rule=map(lambda m:len(m.F),models)
 with open('out/notes.md','w',encoding='utf8') as fp:
  fp.write(f"""# The Straightener

{body+rule:,} triangles in total. `body` uses {body:,} and `ruler` uses {rule}.

One unlit 1024 × 1024 JPEG atlas, embedded as Base Color. The four closed shells are the continuous figure, the notched stone staff, the cord with its weight, and the Long Rule.

Four 30 fps loops on 36 bones. The standing rest pose is upright. The sheet also shows seven deformation tests.

I would still refine the coat lining in the kneel. It folds into a stiff wedge behind the knee. The closed eye and the smallest scale marks also lose definition at distance.
""")
def main():
 os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=120
 models=build()
 mat,tex=material();log('paint',tex.mean())
 objs=[geometry(m,n,mat) for m,n in zip(models,['body','ruler'])]
 arm=armature(objs)
 crossings(models,"test",[testpose(k) for k in hard])
 publish(arm,models);log('exported')
 proof(models,tex);notes(models);log('flat sheets ready')
 workbench(arm,objs);log('done')
main()

"""Rebuild from this folder. No add-ons, downloads or external materials.
    python3 make.py prepare          # atlas, IK bake and diagnostics
    node blender.mjs make.py         # Blender 5.1, rig, actions, GLB and flat proof
    python3 make.py sheet            # read back the GLB and typeset the full sheet
Run python3 make.py to do all three. The texture painter uses NumPy, Pillow
and the local C++ compiler. -- is not needed by the Blender queue.
"""
import sys,os,struct,json,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from control import *
def prepare():
 from pixels import crosses
 r=bind();m=build_body(r);b=build_bundle(r)
 print('Body and bundle',len(m.f),len(b.f),'shells',m.shells,b.shells,flush=True)
 assert not crosses(m,b,details=True)
 assert len(m.f)<=5600 and len(b.f)<=600
 data={}
 for tag,frames in duration.items():
  data[tag]=np.array([transforms(solve(r,tag,i),r) for i in range(frames+1)])
  D=data[tag]
  # Symmetric control tangents at the seam. the engine accumulates the drum's quarter-turn.
  print(tag,'peak step',np.abs(np.diff(D,axis=0)).max(),flush=True)
  for i in range(0,frames+1,6):
   h=crosses(m,b,deform(m,D[i]),deform(b,D[i]))
   if h:print(tag,i,h,flush=True)
 data.update({name:transforms(solve(r,name,0),r) for name in hard})
 np.savez('tmp/keys.npz',**data)

def main():
 if len(sys.argv)==1 or 'prepare' in sys.argv:
  subprocess.run([sys.executable,'paint.py'],check=True)
 if len(sys.argv)==1 or 'prepare' in sys.argv or 'keys' in sys.argv:prepare()
 if len(sys.argv)==1:subprocess.run(['node','blender.mjs','make.py'],check=True)
 if len(sys.argv)==1 or 'sheet' in sys.argv:subprocess.run([sys.executable,'sheet.py'],check=True)

if 'bpy' not in sys.modules:
 if __name__=='__main__':main()
 sys.exit(0)
import bpy,bmesh
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
path=os.path.abspath
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
scene.unit_settings.system='METRIC'
r=bind()
m=build_body(r);b=build_bundle(r)
data=np.load('tmp/keys.npz')
tex=bpy.data.images.load(path('tmp/wash.jpg'))
mat=bpy.data.materials.new('India ink')
mat.use_nodes=True
nt=mat.node_tree
node=nt.nodes.new('ShaderNodeTexImage');node.image=tex;node.location=(-610,300)
nt.links.new(node.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def new(name,d):
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);return o
def mesh(name,g):
 me=bpy.data.meshes.new(name)
 me.from_pydata(g.p.tolist(),[],g.f.tolist());me.update()
 assert not me.validate()
 ob=new(name,me)
 me.materials.append(mat)
 uv=me.uv_layers.new(name='Pigment')
 coords=g.uv.copy();coords[:,:,1]=1-coords[:,:,1]
 uv.data.foreach_set('uv',coords.astype('f').ravel())
 for p in me.polygons:p.use_smooth=True
 for j,n in enumerate(bones):
  group=ob.vertex_groups.new(name=n)
  for i in np.where(g.wt[:,j]>1e-7)[0]:group.add([int(i)],float(g.wt[i,j]),'REPLACE')
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
 tree=BVHTree.FromBMesh(bm)
 hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
 tight=[]
 for p in bm.verts:
  for co,n,i,d in tree.find_nearest_range(p.co,.006):
   if p not in bm.faces[i].verts and p.normal.dot(n)>.65 and not any(e.other_vert(p) in bm.faces[i].verts for e in p.link_edges):tight.append((p.index,i,round(d,5)))
 print(name,len(me.polygons),'triangles, crossings',len(hits),hits[:5],'near',len(tight),tight[:10],'shells',g.shells,flush=True)
 bm.free()
 return ob
objects=[mesh('body',m),mesh('bundle',b)]
arm=new('sw-gatherer',bpy.data.armatures.new('sw-gatherer'))
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(parent,a,t) in bones.items():
 e=arm.data.edit_bones.new(n);e.head=r.t[n][0];e.tail=r.point(n,t)
 if parent:e.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for o in objects:
 o.parent=arm;o.modifiers.new('sw-gatherer','ARMATURE').object=arm
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=path('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
raw=open('tmp/bind.glb','rb').read()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size]);buf=bytearray(raw[28+size:])
# Keep Blender's bind matrices, UV splits and skin. Retain constant root and grip channels.
ids={o['name']:i for i,o in enumerate(g['nodes'])}
print('skin',ids,flush=True)
assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
assert len(g['meshes'])==2 and all(n in ids for n in bones)
g['extensionsUsed']=list(set(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
g['materials'][0]['doubleSided']=True
def access(values,kind):
 a=np.array(values,dtype='<f4')
 buf.extend(b'\0'*(-len(buf)%4))
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
 buf.extend(a.tobytes())
 spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
 if kind=='SCALAR':spec.update(min=[0],max=[float(a.max())])
 g['accessors'].append(spec)
 return len(g['accessors'])-1
def bind_matrix(n):
 node=g['nodes'][ids[n]]
 x,y,z,w=node.get('rotation',[0,0,0,1])
 return Matrix.LocRotScale(Vector(node.get('translation',[0,0,0])),Quaternion((w,x,y,z)),Vector(node.get('scale',[1,1,1])))
gl_rest={n:bind_matrix(n) for n in bones}
B={n:arm.data.bones[n].matrix_local.copy() for n in bones}
g['animations']=[]
arm.animation_data_create()
for name in duration:
 states=data[name]
 times=np.arange(len(states))/30.
 anim=dict(name=name,channels=[],samplers=[])
 g['animations'].append(anim)
 source=access(times,'SCALAR')
 action=bpy.data.actions.new(name);action.use_fake_user=True
 arm.animation_data.action=action
 for j,(n,(parent,_,_)) in enumerate(bones.items()):
  loc=[];quat=[];scale=[];prev=None
  pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
  for frame,D in enumerate(states):
   delta=Matrix(D[j]).to_4x4()
   if parent:delta=Matrix(D[list(bones).index(parent)]).to_4x4().inverted()@delta
   delta=B[n].inverted()@delta@B[n]
   if not parent:delta=Matrix.Identity(4)
   l,q,s=delta.decompose()
   if prev and prev.dot(q)<0:q.negate()
   prev=q
   pb.location=l;pb.rotation_quaternion=q;pb.scale=s
   for prop in ['rotation_quaternion','location','scale']:pb.keyframe_insert(prop,frame=frame,group=n)
   a,Q,b1=(gl_rest[n]@delta).decompose()
   if quat and Q.dot(Quaternion((quat[-1][-1],*quat[-1][:3])))<0:Q.negate()
   loc.append(a[:]);quat.append([Q.x,Q.y,Q.z,Q.w]);scale.append(b1[:])
  for prop,values,kind in [('translation',loc,'VEC3'),('rotation',quat,'VEC4'),('scale',scale,'VEC3')]:
   if prop!='rotation' and np.ptp(values,axis=0).max()<.000002 and np.max(np.abs(np.array(values[0])-np.array(g['nodes'][ids[n]].get(prop,[1]*3 if prop=='scale' else [0]*3))))<.000002:continue
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=prop)))
   anim['samplers'].append(dict(input=source,output=access(values,kind),interpolation='LINEAR'))
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 arm.animation_data.action=None
 print('baked',name,action.frame_range[:],flush=True)
g['buffers'][0]['byteLength']=len(buf)
s=json.dumps(g,separators=(',',':')).encode('utf8')
s+=b' '*(-len(s)%4);buf.extend(b'\0'*(-len(buf)%4))
with open('out/sw-gatherer.glb','wb') as fp:
 fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
arm.animation_data.action=bpy.data.actions['sits']
scene.frame_set(0)
tex.pack()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=path('tmp/gatherer.blend'))
# One Workbench proof with a soft grey ground, all views from the actual skinned mesh.
scene.render.engine='BLENDER_WORKBENCH'
scene.view_settings.view_transform='Standard'
sh=scene.display.shading
sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.32,.32,.32)
sh.background_type='WORLD'
for ob in objects:
 ob.hide_render=True
for i,(name,t,angle) in enumerate([('sits',0,0),('sits',52,45),('sits',0,90),('sits',0,135),('sits',0,180),('sits2',22,35),('turns',31,-45),('sits',98,-100)]):
 for ob,hull in zip(objects,(m,b)):
  me=ob.data.copy();o=new('proof',me)
  pos=deform(hull,data[name][t])@rot(Z,-angle).T
  pos[:,0]+=((i%4)-1.5)*5.78;pos[:,2]+=(1-i//4)*6.2
  me.vertices.foreach_set('co',pos.astype('f').ravel());me.update()
camera=new('proof camera',bpy.data.cameras.new('proof camera'));camera.data.type='ORTHO';camera.data.ortho_scale=23.35
camera.location=(0,-30,6.08);camera.rotation_euler=(pi/2,0,0);scene.camera=camera
scene.render.resolution_x=2048;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=path('tmp/workbench.png')
bpy.ops.render.render(write_still=True)

"""Pack Blender's per-loop data using the exact rest hierarchy and inverse binds."""
import bpy,copy
from tailor import *
def assemble(models):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=str(Path('refs/sw-hero.glb').resolve()))
 for o in list(bpy.data.objects):
    if o.type!='ARMATURE':bpy.data.objects.remove(o,do_unlink=True)
 arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
 arm.animation_data_clear()
 tex=bpy.data.images.load(str(Path('tmp/ash.jpg').resolve()))
 mat=bpy.data.materials.new('Cinder');mat.use_nodes=True
 nodes=mat.node_tree.nodes;nodes.clear()
 im=nodes.new('ShaderNodeTexImage');im.image=tex
 em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
 mat.node_tree.links.new(em.inputs[0],im.outputs[0]);mat.node_tree.links.new(out.inputs[0],em.outputs[0])
 nodes.active=im
 for m in models:
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata((m.p[:,[0,2,1]]*[.001,-.001,.001]).tolist(),[],m.f.tolist())
    mesh.update()
    assert not mesh.validate(verbose=True)
    uv=mesh.uv_layers.new(name='Hand')
    uv.data.foreach_set('uv',(m.uv.reshape(-1,2)/768*[1,-1]+[0,1]).astype('f').ravel())
    mesh.materials.append(mat)
    o=bpy.data.objects.new(m.name,mesh);bpy.context.collection.objects.link(o)
    o.parent=arm
    groups={n:o.vertex_groups.new(name=n) for n in hero.joints}
    for i,weights in enumerate(m.w):
        for n,v in weights.items():groups[n].add([i],v,'REPLACE')
    o.modifiers.new('sw-human','ARMATURE').object=arm
    m.obj=o
    mesh.update()
 bpy.context.view_layer.update()

def save(models):
 from copy import deepcopy
 nodes=hero.nodes;index={i:j for j,i in enumerate(k for k,n in enumerate(nodes) if 'mesh' not in n)}
 joints=[]
 for i in index:
    joint=deepcopy(nodes[i])
    if 'children' in joint:joint['children']=[index[j] for j in joint['children'] if j in index]
    joints.append(joint)
 sk=deepcopy(hero.skin);sk['joints']=[index[j] for j in sk['joints']]
 root=index[next(i for i,n in enumerate(nodes) if n['name']=='sw-human')]
 g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Traveller'),scene=0,scenes=[dict(nodes=[root])],nodes=joints,skins=[sk],accessors=[],bufferViews=[],images=[],meshes=[],materials=deepcopy(hero.g['materials']),textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
 buf=bytearray()
 def chunk(data):
    g['bufferViews'].append(dict(buffer=0,byteLength=len(data),byteOffset=len(buf)))
    buf.extend(data);buf.extend(bytes(-len(data)%4))
    return len(g['bufferViews'])-1
 def acc(data,kind=None,extent=False):
    if kind==None:kind='VEC'+str(data.shape[1])
    a=dict(bufferView=chunk(data.tobytes()),componentType={'f':5126,'B':5121,'H':5123}[data.dtype.char],count=len(data),type=kind)
    if extent:a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
    g['accessors'].append(a);return len(g['accessors'])-1
 sk['inverseBindMatrices']=acc(hero.fetch(hero.skin['inverseBindMatrices']),'MAT4')
 g['images']=[dict(name='Ash',mimeType='image/jpeg',bufferView=chunk(Path('tmp/ash.jpg').read_bytes()))]
 g['materials'][0]['name']='Cinder'
 for i,m in enumerate(models):
    joints[root]['children'].append(len(joints));joints.append(dict(name=m.name,mesh=i,skin=0))
    mesh=m.obj.data
    p=np.array([v.co[:] for v in mesh.vertices]);n=np.array([v.normal[:] for v in mesh.vertices])
    F=np.array([v.vertex_index for v in mesh.loops]);uv=np.array([v.uv[:] for v in mesh.uv_layers[0].data])
    data=np.column_stack([F,uv])
    unique,ind=np.unique(data,axis=0,return_inverse=True);vi=unique[:,0].astype(int)
    p=(p[vi][:,[0,2,1]]*[1,1,-1]).astype('f');n=(n[vi][:,[0,2,1]]*[1,1,-1]).astype('f')
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
    uv=(unique[:,1:]*[1,-1]+[0,1]).astype('f')
    # Slightly inset every chart, retaining eight whole pixels before mipmapping.
    group=np.arange(len(uv))
    for a,b,c in ind.reshape(-1,3):
        if group[a]!=group[b]:group[group==group[b]]=group[a]
        if group[a]!=group[c]:group[group==group[c]]=group[a]
    for g0 in np.unique(group):
        sel=group==g0;mn=uv[sel].min(0);mx=uv[sel].max(0)
        uv[sel]+=((mx+mn)*.5-uv[sel])/(mx-mn)*.08/768
    attributes=dict(POSITION=acc(p,extent=True),NORMAL=acc(n),TEXCOORD_0=acc(uv),JOINTS_0=acc(m.j[vi]),WEIGHTS_0=acc(m.v[vi]))
    g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attributes,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
 g['buffers']=[dict(byteLength=len(buf))]
 js=json.dumps(g,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 path=Path('out/sw-coat.glb')
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 result=File(path)
 assert result.joints==hero.joints and np.array_equal(result.ibm,hero.ibm)
 print('wrote',path,path.stat().st_size)

def preview(models,keys,M):
 from mathutils import Vector
 scene=bpy.context.scene
 scene.render.engine='BLENDER_WORKBENCH'
 scene.display.shading.light='FLAT'
 scene.display.shading.color_type='TEXTURE'
 scene.display.shading.show_shadows=False
 scene.display.shading.show_cavity=False
 scene.display.shading.show_specular_highlight=False
 scene.display.shading.show_object_outline=False
 scene.display.shading.background_type='WORLD'
 scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.33,.32,.30)
 scene.view_settings.view_transform='Standard'
 scene.render.resolution_x=1600;scene.render.resolution_y=790
 scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG'
 camera=bpy.data.cameras.new('Inspection');camera.type='ORTHO';camera.ortho_scale=4.06
 o=bpy.data.objects.new('Inspection',camera);scene.collection.objects.link(o)
 o.location=(0,-8,.94);o.rotation_euler=(pi/2,0,0);scene.camera=o
 from test import deform
 for m in models:
    p=deform(m,M[[list(keys).index('ready 2')]])[0]
    m.obj.hide_render=True
    for j,angle in enumerate([0,90,180,225]):
        a=angle*pi/180
        q=p@np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
        mesh=m.obj.data.copy()
        mesh.vertices.foreach_set('co',(q[:,[0,2,1]]*[.001,-.001,.001]).astype('f').ravel())
        mesh.update()
        obj=bpy.data.objects.new('Check',mesh);scene.collection.objects.link(obj)
        obj.location.x=(j-1.5)*.99
 scene.render.filepath=str(Path('tmp/workbench.png').resolve())
 bpy.ops.render.render(write_still=True)
def verify(models):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=str(Path('out/sw-coat.glb').resolve()))
 live=list(bpy.context.scene.objects)
 arm,=[v for v in live if v.type=='ARMATURE']
 assert arm.name=='sw-human' and set(arm.data.bones.keys())==set(hero.joints)
 for i in hero.skin['joints']:
    n=hero.nodes[i]['name']
    parent=next(p for p in hero.nodes if i in p.get('children',[]))
    bone=arm.data.bones[n]
    assert (bone.parent.name if bone.parent else arm.name)==parent['name']
 print("Live",[(v.name,v.type) for v in live],list(bpy.data.actions))
 assert len(live)==5 and not bpy.data.actions
 for m in models:
    obj=bpy.data.objects[m.name]
    assert obj.find_armature()==arm and np.allclose(np.array(obj.matrix_world),np.eye(4))
    assert len(obj.data.polygons)==len(m.f) and len(obj.data.uv_layers)==1
    assert not obj.data.color_attributes and not obj.data.shape_keys
    assert all(1<=len(v.groups)<=4 for v in obj.data.vertices)
    assert len(obj.data.materials)==1 and obj.data.materials[0].name=='Cinder'
 print('Round trip passed')

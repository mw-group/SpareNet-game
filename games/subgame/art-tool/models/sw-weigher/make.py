"""Build with node blender.mjs make.py. Run python3 sheet.py to regenerate the GLB proof sheet."""
import os,sys,struct,json
import bpy,bmesh
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.getcwd())
from motion import *
from preview import meshdata,joints,body,beam
import paint
flip=np.diag([-1.,-1.,1.])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='PNG'
def read_image(path):
    img=bpy.data.images.load(os.path.abspath(path))
    x,y=img.size
    buf=np.empty(x*y*4,dtype=np.float32);img.pixels.foreach_get(buf)
    values=buf.reshape(y,x,4)[::-1,:,:3]@np.array([.299,.587,.114])*255
    bpy.data.images.remove(img)
    return values
def paint_atlas(models):
    zones={k:d for m in models for k,d in m.zones.items()}
    atlas=paint.pack(zones)
    buf=paint.paint(atlas,models[0],[read_image(k+'.png') for k in ('wool','visage','concept')])
    img=bpy.data.images.new('Ash and lampblack',width=1024,height=1024,alpha=False)
    rgba=np.ones((1024,1024,4),dtype='f');rgba[:,:,:3]=buf[::-1,:,None]/255
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=os.path.abspath('tmp/weigher.jpg');img.file_format='JPEG';img.save(quality=98)
    bpy.data.images.remove(img)
    img=bpy.data.images.load(os.path.abspath('tmp/weigher.jpg'))
    mat=bpy.data.materials.new('Ash and lampblack')
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=img
    tex.location=(-520,250)
    bs=tree.nodes.get('Principled BSDF')
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value=0.;bs.inputs['Roughness'].default_value=1.
    return atlas,mat
def sew(m,a,mat):
    P,F,T,tags,W=meshdata(m)
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata((P@flip).tolist(),[],F.tolist())
    mesh.update()
    ob=bpy.data.objects.new(m.name,mesh)
    bpy.context.collection.objects.link(ob)
    for n in bones:ob.vertex_groups.new(name=n)
    for i,weights in enumerate(m.weights):
        for n,w in weights.items():ob.vertex_groups[n].add([i],float(w),'REPLACE')
    layer=mesh.uv_layers.new()
    for face,key,t in zip(mesh.polygons,tags,T):
        for li,(u,v) in zip(face.loop_indices,paint.uvs(a,key,t)):layer.data[li].uv=(u,1-v)
        face.use_smooth=True
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    seen=set();shells=[]
    for x in bm.verts:
        if x in seen:continue
        seen.add(x);stack=[x]
        for y in stack:
            for e in y.link_edges:
                z=e.other_vert(y)
                if z not in seen:stack.append(z);seen.add(z)
        shells.append(len(stack))
    bm.normal_update();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    close=[]
    for x in bm.verts:
        for co,n,i,d in tree.find_nearest_range(x.co,.006):
            f=bm.faces[i]
            if x in f.verts or n.dot(x.normal)<.65 or any(e.other_vert(x) in f.verts for e in x.link_edges):continue
            close.append((x.index,tags[i],round(d*1000,1)))
    print(m.name,'tris',len(F),'loose shells',shells,'near',len(close),close[:16])
    bm.to_mesh(mesh);bm.free();mesh.update()
    mesh.materials.append(mat)
    return ob,(P,F,tags,W)
def skeleton(obs):
    name='sw-weigher'
    rig=bpy.data.objects.new(name,bpy.data.armatures.new(name))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(par,a,b) in bones.items():
        j=rig.data.edit_bones.new(name)
        j.head=flip@a;j.tail=flip@b
        j.align_roll(Vector(flip@(X if abs((b-a)@X)<.8*norm(b-a) else Z)))
        if par:j.parent=rig.data.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs:
        ob.parent=rig
        ob.modifiers.new('Skin','ARMATURE').object=rig
    bpy.context.view_layer.update()
    return rig
def read(path):
    d=open(path,'rb').read()
    size=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+size]),bytearray(d[28+size:])
def write(g,buf,path):
    buf.extend(b'\0'*(-len(buf)%4))
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake(rig):
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/rig.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=read('tmp/rig.glb')
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    print('nodes',ids)
    g['animations']=[]
    def accessor(values,kind):
        v=np.asarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in rig.data.bones.items()}
    rig.animation_data_create()
    for name,duration in lengths.items():
        act=bpy.data.actions.new(name);act.use_fake_user=True
        rig.animation_data.action=act
        # Include exact half-frame change of stance. Match velocities across each loop seam.
        times=np.unique(np.r_[np.arange(0,duration+.01,1 if name=='waits' else .5),.1,duration-.1])
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=accessor(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[motion(name,t) for t in times]
        for n,(parent,_,_) in bones.items():
            pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);base=Quaternion((w,x,y,z))
            prev=None;rot=[];pos=[]
            def joint(p):
                if not parent:return Quaternion((1,0,0,0))
                return Matrix(R[n].T@flip@p.r(parent).T@p.r(n)@flip@R[n]).to_quaternion()
            for i,(t,p) in enumerate(zip(times,poses)):
                q=joint(p)
                if i in (1,len(poses)-2):
                    q0=joint(poses[0])
                    right=q0.rotation_difference(joint(poses[1]))
                    left=joint(poses[-2]).rotation_difference(q0)
                    tangent=right.slerp(left,.5)
                    q=q0@(tangent if i==1 else tangent.inverted())
                if prev and q.dot(prev)<0:q.negate()
                prev=q;pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                k=base@q;rot.append([k.x,k.y,k.z,k.w])
                if n in ('hips','root'):
                    x=p.a(n)
                    if i in (1,len(poses)-2):x=poses[0].a(n)+(poses[1].a(n)-poses[-2].a(n))*(.5 if i==1 else -.5)
                    loc=R[n].T@flip@(x-bones[n][1]);pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    pos.append(tuple(Vector(node.get('translation',(0,0,0)))+base@Vector(loc)))
            channel(n,'rotation',rot)
            if pos:channel(n,'translation',pos)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,act.frame_range[:])
        rig.animation_data.action=None
    mat=g['materials'][0]
    mat.setdefault('extensions',{})['KHR_materials_unlit']={}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    write(g,buf,'out/sw-weigher.glb')
    rig.animation_data.action=bpy.data.actions['waits']
    scene.frame_set(0)
    return rig
def verify(data):
    P,F,K,W=data[0];p,f,k,w=data[1]
    F=np.concatenate((F,f+len(P)))
    K=np.concatenate((K,k));W=np.vstack((W,w));P=np.vstack((P,p))
    fsets=[set(q) for q in F]
    def contact(pts):
        tr=BVHTree.FromPolygons(pts.tolist(),F.tolist(),all_triangles=True)
        return [(str(K[i]),str(K[j])) for i,j in tr.overlap(tr) if i<j and not fsets[i]&fsets[j]]
    print('crossings at bind',contact(P)[:16])
    from collections import Counter
    for name,duration in lengths.items():
        col=Counter()
        for t in np.arange(0,duration,.5):
            p=joints(P,W,motion(name,t))
            col.update(contact(p))
        print(name,'contacts at half frames',col)
    for name in tests:
        p=joints(P,W,extreme(name))
        print(name,'floor',round(p[:,2].min(),4),'contacts',len(contact(p)))
    return P,F,K,W
def proofs(rig):
    # One emission render of the authored skin in Blender. More angles and all
    # motion strips are rendered by sheet.py from the actual published GLB.
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=8
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1600;scene.render.resolution_y=760
    scene.world=bpy.data.worlds.new('Newsprint');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.62,.62,1)
    mat=bpy.data.materials.get('Ash and lampblack')
    nt=mat.node_tree;em=nt.nodes.new('ShaderNodeEmission')
    tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    cam=bpy.data.cameras.new('Proof');camera=bpy.data.objects.new('Proof',cam)
    scene.collection.objects.link(camera)
    cam.type='ORTHO';cam.ortho_scale=11.75
    camera.location=(0,-25,0);camera.rotation_euler.x=pi/2;scene.camera=camera
    dg=bpy.context.evaluated_depsgraph_get()
    src=[]
    for name in ('body','beam'):
        ob=bpy.data.objects[name]
        src.append(bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg))
        ob.hide_render=True
    for j,ang in enumerate([0,45,90,180,135,-90]):
        for me in src:
            ob=bpy.data.objects.new('Proof',me);scene.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(Vector((-3.74+3.74*(j%3),0,.11-2.74*(j//3))))@Matrix.Rotation(radians(3),4,'X')@Matrix.Rotation(radians(-ang),4,'Z')@Matrix.Translation(Vector((0,.33,0)))
    scene.render.filepath=os.path.abspath('tmp/blender-proof.png')
    bpy.ops.render.render(write_still=True)
m=[body(),beam()]
atlas,mat=paint_atlas(m)
obs,data=zip(*[sew(o,atlas,mat) for o in m])
rig=skeleton(obs);verify(data);bake(rig)
bpy.data.images.get('weigher.jpg').pack()
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
    bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/weigher.blend'))
proofs(rig)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-weigher.glb'))
restored=bpy.data.objects['sw-weigher']
print('Reimported',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions],len(restored.data.bones),'bones')
assert set(b.name for b in restored.data.bones)==set(bones)

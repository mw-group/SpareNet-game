"""Run with node blender.mjs make.py. All intermediate files stay in tmp/."""
import os,sys,shutil,subprocess,struct,json
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0,HERE)
import bpy,bmesh
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from garment import *
from layout import plates,W,H
model='sw-linkedone'
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
def run(script):
    env=os.environ.copy()
    for k in ['PYTHONHOME','PYTHONPATH']:env.pop(k,None)
    py=shutil.which('python3') or '/opt/homebrew/bin/python3'
    if os.path.isfile('/opt/homebrew/bin/python3'):py='/opt/homebrew/bin/python3'
    return subprocess.run([py,script],env=env,cwd=HERE).returncode==0
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c=bpy.context.scene
    c.render.fps=30;c.frame_start=0;c.frame_end=90
    c.view_settings.view_transform='Standard'
    return c
def rigged(m):
    scene=clean()
    arm=bpy.data.objects.new(model,bpy.data.armatures.new(model))
    scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=a*.001;bone.tail=b*.001
        bone.align_roll(Vector(Z if abs(unit(b-a)[2])<.92 else Y))
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh=bpy.data.meshes.new('body')
    mesh.from_pydata((m.V*.001).tolist(),[],m.F.tolist())
    mesh.update()
    for f in mesh.polygons:f.use_smooth=True
    u=mesh.uv_layers.new(name='Plate')
    uv=m.uv/512
    uv[:,:,1]=1-uv[:,:,1]
    u.data.foreach_set('uv',uv.astype('f').ravel())
    obj=bpy.data.objects.new('body',mesh)
    scene.collection.objects.link(obj)
    obj.parent=arm
    for i,n in enumerate(bones):
        g=obj.vertex_groups.new(name=n)
        for j in np.where(m.W[:,i]>0)[0]:
            g.add([int(j)],float(m.W[j,i]),'REPLACE')
    obj.modifiers.new('Skin','ARMATURE').object=arm
    mat=bpy.data.materials.new('Washed linen')
    mat.use_nodes=True
    tree=mat.node_tree
    tx=tree.nodes.new('ShaderNodeTexImage')
    tx.image=bpy.data.images.load(os.path.abspath('paint.jpg'))
    tree.links.new(tx.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=tx
    mat.use_backface_culling=True
    mesh.materials.append(mat)
    bpy.context.view_layer.update()
    return arm,obj
def check(m,obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2
    assert len(bm.faces)<=1200 and bm.calc_volume(signed=True)>0
    bvh=BVHTree.FromBMesh(bm)
    tight=[]
    for a in bm.verts:
        for _,normal,i,d in bvh.find_nearest_range(a.co,.006):
            f=bm.faces[i]
            if a in f.verts or normal.dot(a.normal)<.65:continue
            if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
            tight.append((a.index,i,d))
    print('close parallel faces',tight[:10], 'min edge',min(e.calc_length() for e in bm.edges))
    fs=m.F.tolist();vsets=list(map(set,fs))
    for name in ['bind','lies','crawls','brace','reach','roll','curl']:
        clashes=[]
        for t in np.arange(0,dur.get(name,1),.25 if name=='crawls' else 1):
            p=m.V if name=='bind' else m.deform(pose(name,t))
            tree=BVHTree.FromPolygons(p.tolist(),fs,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not vsets[i]&vsets[j]]
            if hits:clashes.append((t,hits[:2]))
        print('surface intersections',name,len(clashes),clashes[:4])
    bm.free()
def saveglb(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    buf+=b'\x00'*(-len(buf)%4)
    with open('out/'+model+'.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON'))
        fp.write(js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(arm):
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='AUTO',export_skins=True,export_attributes=False,export_texcoords=True,export_all_influences=False,export_normals=True,export_rest_position_armature=True)
    data=open('tmp/bind.glb','rb').read()
    size=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+size])
    buf=bytearray(data[28+size:])
    assert g['images'][0]['mimeType']=='image/jpeg'
    ids={o['name']:j for j,o in enumerate(g['nodes'])}
    print('nodes',ids)
    g['animations']=[]
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    def write(a,kind):
        a=np.asarray(a,dtype='<f4')
        buf.extend(b'\x00'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,period in dur.items():
        # Include two short tangent samples round the loop, as in refs/publish.py.
        times=np.sort(np.r_[np.arange(0,period+1,dtype=float),.1,period-.1])
        poses=[pose(name,t) for t in times]
        an=dict(name=name,channels=[],samplers=[])
        g['animations'].append(an)
        inp=write(times/30,'SCALAR')
        def channel(n,path,vals):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[n],path=path)))
            an['samplers'].append(dict(input=inp,output=write(vals,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        act=bpy.data.actions.new(name)
        act.use_fake_user=True
        arm.animation_data.action=act
        for n,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            prev=None;rots=[];locs=[]
            def joint(rig):
                if parent is None:return Quaternion()
                return Matrix(R[n].T@rig.d[parent][1].T@rig.d[n][1]@R[n]).to_quaternion()
            q0=joint(poses[0])
            delta=joint(poses[-2]).rotation_difference(q0).slerp(q0.rotation_difference(joint(poses[1])),.5)
            step=(poses[1].d[n][0]-poses[-2].d[n][0])*.5
            for j,(t,rig) in enumerate(zip(times,poses)):
                p=rig.d[n][0]
                q=joint(rig)
                if j==1 or j==len(times)-2:
                    q=q0@(delta if j==1 else delta.inverted())
                    p=poses[0].d[n][0]+step*(1 if j==1 else -1)
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qj=basis@q
                qj.normalize()
                rots.append([qj.x,qj.y,qj.z,qj.w])
                if n=='hips':
                    pb.location=R[n].T@(p-head)*.001
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locs.append(Vector(node.get('translation',[0,0,0]))+basis@pb.location)
            channel(n,'rotation',rots)
            if locs:channel(n,'translation',locs)
        for layer in act.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        arm.animation_data.action=None
        print('action',name,act.frame_range[:])
    arm.animation_data.action=bpy.data.actions['lies']
    bpy.context.scene.frame_set(0)
    saveglb(g,buf)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/puppet.blend'))
def render(m):
    scene=clean()
    # Flatten the complete test programme into a single orthographic camera.
    # Emission viewed through Standard is the unlit base colour in the file.
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=(W*.0005,H*.0005,4)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(W,H)*.001
    cam.data.clip_start=.01;cam.data.clip_end=10
    allq=plates(m)
    allv=np.concatenate([p for p,b in allq])*.001
    ff=[];alluv=[]
    for j,(pos,kind) in enumerate(allq):
        use=np.ones(len(m.F),bool)
        if kind>1:
            ys=H-pos[m.F,1]
            use=(ys.min(1)<kind+158)&(ys.max(1)>kind-158)
        ff.append(m.F[use]+j*len(m.V));alluv.append(m.uv[use])
    allf=np.concatenate(ff)
    mesh=bpy.data.meshes.new('Poses')
    mesh.from_pydata(allv.tolist(),[],allf.tolist());mesh.update()
    u=mesh.uv_layers.new()
    uv=np.concatenate(alluv)/512
    uv[:,:,1]=1-uv[:,:,1]
    u.data.foreach_set('uv',uv.astype('f').ravel())
    o=bpy.data.objects.new('Poses',mesh)
    scene.collection.objects.link(o)
    mat=bpy.data.materials.new('Print')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    output=tree.nodes.new('ShaderNodeOutputMaterial')
    em=tree.nodes.new('ShaderNodeEmission')
    tx=tree.nodes.new('ShaderNodeTexImage')
    tx.image=bpy.data.images.load(os.path.abspath('paint.jpg'))
    tree.links.new(tx.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],output.inputs['Surface'])
    tree.nodes.active=tx
    mesh.materials.append(mat)
    scene.render.film_transparent=True
    scene.render.resolution_x=W;scene.render.resolution_y=H
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=os.path.abspath('tmp/proof.png')
    scene.render.engine='BLENDER_WORKBENCH'
    cfg=scene.display.shading
    cfg.light='FLAT';cfg.color_type='TEXTURE';cfg.show_shadows=False
    cfg.show_object_outline=False;cfg.show_cavity=False;cfg.show_specular_highlight=False
    scene.display.render_aa='16'
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        scene.render.engine='CYCLES'
        scene.cycles.device='CPU';scene.cycles.samples=4;scene.cycles.max_bounces=0;scene.cycles.use_denoising=False
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if not run('paint.py'):raise RuntimeError('Texture generation failed')
    m=create()
    arm,obj=rigged(m)
    check(m,obj)
    publish(arm)
    render(m)
    if not run('sheet.py') or not run('verify.py'):raise RuntimeError('Proof check failed')
    shutil.copyfile('notes-source.md','out/notes.md')

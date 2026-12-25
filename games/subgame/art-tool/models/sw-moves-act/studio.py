"""Build the Blender source with the studio rig and emit unmodified render buffers."""
from drape import *
from mathutils import Matrix,Quaternion,Vector
import bpy,model,publish
from publish import flip,pack
from copy import deepcopy
def objects():
    # Generate the identical control mesh using the supplied modelling script.
    # Restore the original export triangulation, positions and seams by vertex,
    # retaining model.py's neighbourhood weights and the exact accepted atlas.
    im='tmp/field.jpg'
    open(im,'wb').write(reference.jpeg)
    field=bpy.data.images.load(os.path.abspath(im))
    field.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=field;tex.location=(-400,0)
    emit=tree.nodes.new('ShaderNodeEmission');emit.location=(-100,0)
    out=tree.nodes.new('ShaderNodeOutputMaterial');out.location=(180,0)
    tree.links.new(tex.outputs[0],emit.inputs[0]);tree.links.new(emit.outputs[0],out.inputs[0])
    objs=[]
    for obj,data in zip([model.mesh(model.build(),'body'),model.mesh(model.steel(),'sword')],reference.meshes):
        me=obj.data
        xyz=np.array([v.co[:] for v in me.vertices])@flip
        from mathutils.kdtree import KDTree
        kd=KDTree(len(xyz))
        for i,v in enumerate(xyz):kd.insert(v,i)
        kd.balance()
        close=[kd.find(p) for p in data['P']]
        ids=[x[1] for x in close]
        dev=max(x[2] for x in close)
        print(obj.name,'rest deviation',dev,'vertex count',len(set(ids)),len(me.vertices))
        assert dev<.00001 and len(set(ids))==len(me.vertices)
        # Recreate loops using the exported faces so an unwrap never changes the JPEG registration.
        me.clear_geometry()
        me.from_pydata(xyz@flip,[],np.array(ids)[data['F']].tolist())
        me.update()
        uv=me.uv_layers.new(name='UVMap');coords=data['U'][data['F']].reshape(-1,2)
        coords[:,1]=1-coords[:,1]
        uv.data.foreach_set('uv',coords.astype('f').ravel())
        for n in data["names"]:
            if n not in obj.vertex_groups:obj.vertex_groups.new(name=n)
        used=set()
        for j,i in enumerate(ids):
            if i in used: continue
            used.add(i)
            for k in np.where(data['W'][j]>.000001)[0]:
                obj.vertex_groups[data['names'][k]].add([i],float(data['W'][j,k]),'REPLACE')
        for p in me.polygons:p.use_smooth=True
        me.materials.append(mat)
        objs.append(obj)
    objs[1]['mass_kg']=1.2
    return objs

def skeleton(objs):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        joint=arm.data.edit_bones.new(n)
        joint.head=flip@a;joint.tail=flip@b
        if n in cloth:joint.roll=0
        else:joint.align_roll(Vector(flip@rest[n][1][:,1]))
        if p:joint.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objs:
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=78
    bpy.context.scene.view_settings.view_transform='Standard'
    bpy.context.view_layer.update()
    return arm

def fresh(arm):
    g=deepcopy(reference.g)
    # Drop the old animation accessors and bytes, keeping only the static asset.
    g['animations']=[]
    g['accessors']=g['accessors'][:13]
    g['bufferViews']=g['bufferViews'][:14]
    last=g['bufferViews'][-1];buf=bytearray(reference.bin[:last['byteOffset']+last['byteLength']])
    sk=g['skins'][0];acc=g['accessors'][sk['inverseBindMatrices']];idx=acc['bufferView']
    view=g['bufferViews'][idx];start=view['byteOffset']+view['byteLength']
    ids=reference.ids.copy()
    # World change of basis for Blender -> glTF (right-handed, Y up).
    togl=np.eye(4);togl[:3,:3]=C@flip
    for n,(p,_,_) in cloth.items():
        b=arm.data.bones[n]
        local=b.parent.matrix_local.inverted()@b.matrix_local
        q=local.to_quaternion()
        ids[n]=len(g['nodes'])
        g['nodes'][ids[p]].setdefault('children',[]).append(ids[n])
        g['nodes'].append(dict(name=n,translation=list(local.to_translation()),rotation=[q.x,q.y,q.z,q.w],extras={'length':b.length}))
        sk['joints'].append(ids[n])
        mat=np.linalg.inv(togl@np.array(b.matrix_local))
        buf[start:start]=mat.T.astype('<f4').tobytes()
        start+=64;view['byteLength']+=64;acc['count']+=1
        for other in g['bufferViews'][idx+1:]:other['byteOffset']+=64
    return g,buf,ids

def fcurve(bag,pb,path,ts,values):
    for j in range(len(values[0])):
        fc=bag.fcurves.new(data_path=pb.path_from_id(path),index=j)
        pts=fc.keyframe_points;pts.add(len(ts))
        pts.foreach_set('co',np.c_[ts,np.asarray(values)[:,j]].astype('f').ravel())
        for key in pts:key.interpolation='LINEAR'
        fc.update()

def bake(arm):
    g,buf,ids=fresh(arm)
    def write(a,kind):
        values=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        view=dict(buffer=0,byteOffset=len(buf),byteLength=values.nbytes)
        buf.extend(values.tobytes())
        spec=dict(bufferView=len(g['bufferViews']),type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(values.min())],max=[float(values.max())])
        g['bufferViews'].append(view);g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    first=None
    for name in duration:
        ts,poses=sample(name)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=write(ts/30,'SCALAR')
        def channel(n,path,arr):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=write(arr,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        a=bpy.data.actions.new(name);a.use_fake_user=True
        slot=a.slots.new('OBJECT',arm.name)
        bag=a.layers.new('Controls').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
        if first is None:first=a
        for n,(p,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            quats=[];locs=[];rq=[];rl=[]
            prev=None
            for i,f in enumerate(poses):
                if not p or n in ('gripR','gripL','back','belt','toeL','toeR','fingersL') or (n=='fingersR' and name!='die'):q=Quaternion()
                else:q=Matrix(R[n].T@flip@f.rot(p).T@f.rot(n)@flip@R[n]).to_quaternion()
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                quats.append(list(q))
                r=basis@q
                rq.append([r.x,r.y,r.z,r.w])
                if n=='hips':
                    loc=R[n].T@flip@(f.pos(n)-rest[n][0])
                    locs.append(loc)
                    rl.append(list(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc)))
            fcurve(bag,pb,'rotation_quaternion',ts,quats)
            channel(n,'rotation',rq)
            if locs:
                fcurve(bag,pb,'location',ts,locs)
                channel(n,'translation',rl)
            if n=='root':channel(n,'translation',np.zeros((len(ts),3)))
        print('Baked',name,a.frame_range[:],len(ts))
    arm.animation_data.action=first
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,'out/sw-moves-act.glb')
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs=objects()
    add_cloth()
    arm=skeleton(objs)
    bake(arm)

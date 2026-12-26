"""Rebuild the source armature and bake local transforms using refs/publish.py conventions."""
from drape import *
import bpy,model
from mathutils import Matrix,Quaternion,Vector
from functools import lru_cache
flip=np.diag([-1.,-1.,1.])
destination='out/sw-moves-pole.glb'
def build(gl):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name in cloth:b.roll=0.
        else:b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    # Compare the procedural source with the accepted triangulation. Keep its
    # published seam splits, UVs, normals, weights and compressed image bytes.
    src=model.mesh(model.build(),'body')
    points0=np.array([a.co[:] for a in src.data.vertices])@flip
    assert np.max([np.min(np.linalg.norm(points0-p,axis=1)) for p in gl.meshes[0]['P']])<.00002
    bpy.data.objects.remove(src,do_unlink=True)
    for i,(o,name) in enumerate(zip(gl.meshes,['body','sw-pole'])):
        me=bpy.data.meshes.new(name+'-bind')
        me.from_pydata((o['P']@flip).tolist(),[],o['F'].tolist())
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
        for j,b in enumerate(bones):
            group=ob.vertex_groups.new(name=b)
            for k in np.where(o['W'][:,j]>0)[0]:
                group.add([int(k)],float(o['W'][k,j]),'REPLACE')
        for p in me.polygons:p.use_smooth=True
        uv=o['U'][o['F']].copy();uv[:,:,1]=1-uv[:,:,1]
        me.uv_layers.new().data.foreach_set('uv',uv.flatten())
        path=os.path.abspath('tmp/'+name+'.jpg')
        open(path,'wb').write(gl.textures[i])
        tex=bpy.data.images.load(path);tex.pack()
        m=bpy.data.materials.new(['Porcelain','Washi_Gate'][i]);m.use_nodes=True
        ns=m.node_tree.nodes;ns.clear()
        out=ns.new('ShaderNodeOutputMaterial')
        em=ns.new('ShaderNodeEmission');em.location=(-200,0)
        im=ns.new('ShaderNodeTexImage');im.image=tex;im.location=(-510,0)
        m.node_tree.links.new(im.outputs['Color'],em.inputs['Color'])
        m.node_tree.links.new(em.outputs[0],out.inputs[0])
        me.materials.append(m)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=48
    scene.view_settings.view_transform='Standard'
    bpy.context.view_layer.update()
    for name,b in arm.data.bones.items():
        expect=flip@C@np.linalg.inv(gl.bind[gl.ids[name]])[:3,:3]
        error=norm(expect-np.array(b.matrix_local.to_3x3()))
        assert error<5e-5,(name,error)
    return arm
def timelines(n):
    markers={'light1':[.12,.26,.278,.338,.38,.446667,.58,.594,.746],'light2':[.099,.228,.319,.386667,.516,.723],'heavy':[.094,.208,.242,.36,.372,.52,.533,.61,1.077,1.08,1.228],'poke':[.179,.304,.424,.490667],'run-hit':[.05,.14,.302,.496,.626,.679],'roll-hit':[.161,.414,.456,.748],'fall-hit':[.034,.064,.078,.22,.55,.642,.839],'kill':[.418,.51,.745,1.05],'backstab':[.695,1.]}
    T=duration[n];a,b=hits[n]
    # 30 Hz baseline with subframe baking for loaded pivots and rapid actions.
    keys=np.r_[np.arange(0,T,1/60),T,markers[n],a,b]
    for x,y in {'light1':[(.15,.571)],'light2':[(.1,.56)],'poke':[(.306,.632)],'heavy':[(.08,.4),(.52,1.112)],'run-hit':[(0,.69)],'roll-hit':[(.18,.55)],'fall-hit':[(0,.224)],'kill':[(.493,.76),(1.12,1.41)],'backstab':[(.44,.74),(1.10,1.32)]}[n]:
        keys=np.r_[keys,np.arange(int(x*180),int(y*180)+1)/180]
    if n in ('light1','light2','poke'):
        keys=np.r_[keys,np.arange(int((a-.055)*720),int((b+.115)*720)+1)/720]
    if n in steps:keys=np.r_[keys,steps[n][:2]]
    return np.unique(np.round(keys,6))
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(gl,arm):
    po=GL('refs/sw-pole.glb')
    g=copy.deepcopy(gl.g)
    ids=gl.ids
    g['animations']=[]
    g['asset']['generator']='Blender 5.1 / Hand scale'
    g['accessors']=g['accessors'][:7]
    g['bufferViews']=g['bufferViews'][:8]
    end=g['bufferViews'][-1]
    buf=bytearray(gl.bin[:end['byteOffset']+end['byteLength']])
    def view(raw,target=None):
        buf.extend(b'\0'*(-len(buf)%4))
        vv=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
        if target:vv['target']=target
        g['bufferViews'].append(vv)
        buf.extend(raw)
        return len(g['bufferViews'])-1
    def access(a,kind,dtype='<f4',target=None,bounds=False):
        x=np.asarray(a,dtype=dtype).reshape(len(a),-1)
        spec=dict(bufferView=view(x.tobytes(),target),type=kind,count=len(x),componentType={'<f4':5126,'<u2':5123,'u1':5121}[dtype])
        if kind=='SCALAR' or bounds:spec.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    g['images'].append(dict(mimeType='image/jpeg',name='Washi_Gate',bufferView=view(po.img(0))))
    g['textures'].append(dict(sampler=0,source=1))
    mat=copy.deepcopy(po.g['materials'][0]);mat['pbrMetallicRoughness']['baseColorTexture']['index']=1
    g['materials'].append(mat)
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=['KHR_materials_unlit']
    p=gl.meshes[1]
    normal=po.arr(1)@lean(-90).T@np.linalg.inv(gl.bind[ids['gripR']])[:3,:3].T
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    weights=np.zeros((len(normal),4));weights[:,0]=1
    attrs=dict(POSITION=access(p['P']@C,'VEC3',target=34962,bounds=True),NORMAL=access(normal,'VEC3',target=34962),TEXCOORD_0=access(p['U'],'VEC2',target=34962),JOINTS_0=access(weights*gl.joints.index(ids['gripR']),'VEC4','u1',34962),WEIGHTS_0=access(weights,'VEC4',target=34962))
    g['nodes'][ids['sword']]=dict(name='sw-pole',mesh=1,skin=0)
    g['meshes'][1]=dict(name='sw-pole',primitives=[dict(attributes=attrs,material=1,indices=access(p['F'].ravel(),'SCALAR','<u2',34963))])
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    @lru_cache(maxsize=750)
    def history(n,t):return sample(n,t)
    for n in duration:
        times=timelines(n)
        poses=[]
        for t in times:
            f=sample(n,t)
            drape(n,t,f,history)
            poses.append(f)
        name='pole-'+n
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times,'SCALAR')
        def channel(j,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[j],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for j,(parent,_,_) in bones.items():
            pb=arm.pose.bones[j];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[j]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for t,f in zip(times,poses):
                delta=f.rot(parent).T@f.rot(j) if parent else I
                q=Matrix(R[j].T@flip@delta@flip@R[j]).to_quaternion() if norm(delta-I)>1e-7 else Quaternion((1,0,0,0))
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t*30),group=j)
                qnode=basis@q
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if j in ('hips','skirtF'):
                    shift=f.rot(parent).T@(f.pos(j)-f.pos(parent))-(rest[j][0]-rest[parent][0])
                    loc=R[j].T@flip@shift
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t*30),group=j)
                    locations.append(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
            channel(j,'rotation',rotations)
            if locations:channel(j,'translation',locations)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('baked',name,len(times),action.frame_range[:])
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['pole-light1']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,destination)

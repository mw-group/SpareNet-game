"""Build the rig using the same Blender bases as refs/publish.py.
Pack actions into the approved GLB so the UV splits, bind matrices, weights,
normals and the embedded JPEG survive without a second export conversion.
"""
import copy
import model
from publish import flip
import bmesh
def rigged_body():
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        joint=arm.data.edit_bones.new(n)
        joint.head=flip@a
        joint.tail=flip@b
        if n in cloth_names:joint.roll=0
        else:joint.align_roll(Vector(flip@rest[n][1][:,1]))
        if parent:joint.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    # Confirm the procedural source still describes this approved body.
    ob=model.mesh(model.build(),'source')
    assert len(ob.data.vertices)==len(np.unique(body['P'],axis=0))
    bpy.data.objects.remove(ob,do_unlink=True)
    _,rep,inv=np.unique(body['P'],axis=0,return_index=True,return_inverse=True)
    ob=meshgeo('body',body['P'][rep]@flip,inv[body['F']],skinmat,body['U'])
    for i,n in enumerate(bones):
        group=ob.vertex_groups.new(name=n)
        if n not in cloth_names:
            for j,weight in enumerate(body['W'][rep,i]):
                if weight>0:group.add([j],float(weight),'REPLACE')
    ob.parent=arm
    ob.modifiers.new('sw-human','ARMATURE').object=arm
    for p in ob.data.polygons:p.use_smooth=True
    bpy.context.view_layer.objects.active=arm
    bpy.context.view_layer.update()
    return arm

def publish_new():
    add_cloth()
    arm=rigged_body()
    sc.frame_start=0;sc.frame_end=150
    sc.render.fps=30
    # Drop the second mesh, second object node, and all its buffers.
    g=copy.deepcopy(orig.g)
    assert [m['name'] for m in g['meshes']]==['body','sword']
    assert g['nodes'][29]['name']=='sword'
    g['meshes']=g['meshes'][:1]
    del g['nodes'][29]
    g['nodes'][29]['children'].remove(29)
    for scene in g['scenes']:
        scene['nodes']=[29 if j==30 else j for j in scene['nodes']]
    ids={node['name']:j for j,node in enumerate(g['nodes'])}
    g['accessors']=g['accessors'][:7]
    g['bufferViews']=g['bufferViews'][:8]
    g['animations']=[]
    skin=g['skins'][0]
    assert skin['inverseBindMatrices']==6 and g['accessors'][6]['bufferView']==7
    invview=g['bufferViews'][7]
    buf=bytearray(orig.bin[:invview['byteOffset']+invview['byteLength']])
    # Blender bone matrices, mapped into the engine's Y-up basis.
    convert=np.eye(4);convert[:3,:3]=C@flip
    B={n:convert@np.array(j.matrix_local) for n,j in arm.data.bones.items()}
    for n in cloth_names:
        parent=bones[n][0]
        ids[n]=len(g['nodes'])
        g['nodes'][ids[parent]].setdefault('children',[]).append(ids[n])
        rel=np.linalg.inv(B[parent])@B[n]
        q=Matrix(rel[:3,:3]).to_quaternion()
        g['nodes'].append(dict(name=n,translation=rel[:3,3].tolist(),rotation=[q.x,q.y,q.z,q.w]))
        skin['joints'].append(ids[n])
        buf+=np.linalg.inv(B[n]).T.astype('<f4').tobytes()
        invview['byteLength']+=64
        g['accessors'][6]['count']+=1
    for n in orig.ids.keys() & set(bones):
        assert np.max(abs(B[n]@orig.bind[ids[n]]-np.eye(4)))<5e-6,n
    def access(a,kind):
        values=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=values.nbytes))
        buf.extend(values.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(values.min())],max=[float(values.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    lengths.clear()
    lengths.update({'sit-table':150,'wash':150})
    R={n:np.array(j.matrix_local.to_3x3()) for n,j in arm.data.bones.items()}
    arm.animation_data_create()
    for name in lengths:
        times=np.arange(151,dtype=float)
        if name=='wash':
            times=np.unique(np.r_[times,np.arange(12,69,.5),np.arange(69,123,.25)])
        poses=[pose(name,t) for t in times]
        assert max(max(f.errors.values()) for f in poses)<.00001
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        sampler=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=sampler,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,a,b) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None
            rot=[];trans=[]
            for t,p in zip(times,poses):
                # The root lives in the same basis for every frame.
                rel=p.rot(parent).T if parent else I
                M=R[n].T@flip@rel
                q=Matrix(M@p.rot(n)@flip@R[n]).to_quaternion()
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qn=(basis@q).normalized()
                rot.append([qn.x,qn.y,qn.z,qn.w])
                if n in ('hips','gripL'):
                    at=p.pos(parent)+p.rot(parent)@(a-rest[parent][0])
                    offset=Vector(M@(p.pos(n)-at))
                    pb.location=offset
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    trans.append(Vector(node.get('translation',(0,0,0)))+basis@offset)
            channel(n,'rotation',rot)
            if trans:channel(n,'translation',trans)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('Baked',name,len(times),action.frame_range[:])
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['sit-table']
    sc.frame_set(0)
    im.pack()
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,destination)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
destination='out/sw-moves-wash.glb'
publish_new()
source=destination
current=check.File()
body=current.meshes[0]
for a in ('P','F','U'):
    assert np.array_equal(body[a],orig.meshes[0][a])
assert np.array_equal(body['W'][:,:28],orig.meshes[0]['W'])
assert not np.any(body['W'][:,28:])
for name,(ts,data) in current.clips.items():
    print(name,'peak joint discrepancy',max(check.positionerr(current.pose(name,t),pose(name,t)) for t in ts[::4]))

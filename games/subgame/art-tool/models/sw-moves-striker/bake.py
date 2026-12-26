"""Bake the world-space control rig into local linear pose channels in Blender.
Replace only the animation block in the approved file. This avoids any mesh,
joint order, rest scale, image compression, or UV changes on round trip.
"""
import bpy,copy
from mathutils import Matrix,Quaternion
from motion import *
def timeline(n):
    d=clips[n]
    t=[*np.arange(0,d),d]
    if n in hits:
        h=hits[n]
        t+=[*np.arange(h-5,h+1.501,.125),h+3.6]
    if n in steps:
        h=hits[n];t+=[h-7.8,h-6.8,h-.6,h+12,*np.arange(h-8,h-5,.25)]
        t+=[*np.arange(.5,15,.5)]
    if n=='again':t+=[12.6,19.2]
    if n=='ring':t+=[16.5,32.4,*np.arange(15.5,35,.5)]
    if n in ('amiss','open','killed','rise','die','alone','hurt','notice'):
        t+=[*np.arange(.5,d,.5)]
    if n=="rise":t+=[*np.arange(9,30,.125)]
    if n=="open":t+=[*np.arange(16,32,.25)]
    if n=='alone':t+=[.125,d-.125]
    return np.unique(np.round(t,6))
def make_rig():
    # The original armature recipe, without the unavailable texture authoring inputs.
    flip=np.diag([-1.,-1.,1.])
    arm=bpy.data.objects.new('sw-striker',bpy.data.armatures.new('sw-striker'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    from mathutils import Vector
    for n,(parent,a,b,ref) in bones.items():
        e=arm.data.edit_bones.new(n);e.head=flip@a;e.tail=flip@b
        e.align_roll(Vector(flip@ref))
        if parent:e.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    for n,b in arm.data.bones.items():
        assert np.max(abs(np.array(b.matrix_local.to_3x3())-flip@basis[n]))<.00001
    return arm
def curvekeys(bag,path,i,t,val):
    fc=bag.fcurves.new(data_path=path,index=i);pts=fc.keyframe_points;pts.add(len(t))
    pts.foreach_set('co',np.column_stack([t,val]).astype('f').ravel())
    for kp in pts:kp.interpolation='LINEAR'
    fc.update()
def bake():
    arm=make_rig()
    g=copy.deepcopy(gs)
    stop=gs['animations'][0]['samplers'][0]['input']
    g['accessors']=g['accessors'][:stop];vstop=gs['accessors'][stop]['bufferView']
    g['bufferViews']=g['bufferViews'][:vstop]
    g['animations']=[]
    buf=bytearray(src[1][:gs['bufferViews'][vstop]['byteOffset']])
    def access(data,kind):
        a=np.asarray(data,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    for n,d in clips.items():
        t=timeline(n);ps=[pose(n,s) for s in t]
        action=bpy.data.actions.new(n);action.use_fake_user=True
        slot=action.slots.new('OBJECT',arm.name)
        bag=action.layers.new('IK bake').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
        anim=dict(name=n,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(t/30,'SCALAR')
        def write(k,path,rows):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=path)))
            anim['samplers'].append(dict(input=source,output=access(rows,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for k,(par,*_) in bones.items():
            node=gs['nodes'][ids[k]]
            basisq=Quaternion(np.roll(node['rotation'],1)).normalized()
            rot=[];pos=[];q0=None
            for i,p in enumerate(ps):
                a,U=p[k];b,V=p[par] if par else (O,I)
                r=basis[par].T if par else G.T
                q=Matrix(r@V.T@U@basis[k]).to_quaternion()
                x=r@V.T@(a-b)
                if p is rest or k=='root':
                    q=Quaternion(np.roll(start[k,'rotation'][0],1));x=start[k,'translation'][0]
                if q0 is not None and q.dot(q0)<0:q.negate()
                q0=q;rot.append(q[:]);pos.append(x)
            q=np.array(rot);x=np.array(pos)
            loc=(x-node.get('translation',O))@np.array(basisq.to_matrix())
            dq=np.array([(basisq.inverted()@Quaternion(r))[:] for r in q])
            pb=arm.pose.bones[k];pb.rotation_mode='QUATERNION'
            for prop,vals in [('location',loc),('rotation_quaternion',dq)]:
                for i,c in enumerate(vals.T):curvekeys(bag,pb.path_from_id(prop),i,t,c)
            write(k,'rotation',np.roll(q,-1,axis=1))
            write(k,'translation',x)
        arm.animation_data.action=action
        arm.animation_data.action_slot=slot
        j=len(t)//2
        bpy.context.scene.frame_set(int(t[j]),subframe=t[j]%1)
        residual=max(norm(np.array(arm.pose.bones[k].matrix.translation)*[-1,-1,1]-ps[j][k][0]) for k in names)
        print(n,len(t),'samples',d,'frames','Blender residual %.7f m'%residual,'max IK %.6f'%max(max(p.errors.values(),default=0) for p in ps))
        assert residual<.00005
        arm.animation_data.action=None
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
    Path('out/sw-moves-striker.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

"""Bake the IK control frames as ordinary FK keys. Preserve the Blender glTF skin and
append sampler data explicitly, retaining one key per frame even on constant channels."""
from motion import *
import json, struct, os
from pathlib import Path
def pack(g,b,path):
    b.extend(b'\0'*(-len(b)%4))
    g['buffers'][0]['byteLength']=len(b)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
def publish(arm):
    import bpy
    from mathutils import Matrix,Quaternion,Vector
    from mathutils.bvhtree import BVHTree
    m=model()
    data=Path('tmp/base.glb').read_bytes()
    size,=struct.unpack_from('<I',data,12)
    g=json.loads(data[20:20+size]);buf=bytearray(data[28+size:])
    ids={node['name']:i for i,node in enumerate(g['nodes'])}
    g['animations']=[]
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['skins'][0]['name']='sw-unsettled'
    def access(d,kind):
        v=np.asarray(d,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    rotations={b.name:np.array(b.matrix_local.to_3x3()) for b in arm.data.bones}
    arm.animation_data_create()
    cut=np.load('tmp/cut.npz')
    F=cut['ids'][cut['F']].tolist()
    def crossings(p):
        tr=BVHTree.FromPolygons(p.tolist(),F,all_triangles=True)
        return [(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
    for name,(fn,duration) in clips.items():
        times=np.r_[0,.1,np.arange(1,duration),duration-.1,duration]
        frames=[fn(t,m) for t in times]
        points=[p.skin(m) for p in frames]
        hits=[len(crossings(p)) for p in points]
        print(name,'crossings',max(hits),'ground',min(np.min(p[:,2]) for p in points),'seam',abs(points[0]-points[-1]).max(),flush=True)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        action=bpy.data.actions.new(name);action.use_fake_user=True;arm.animation_data.action=action
        for n,(parent,rest,end) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            R=rotations[n]
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            q=[]
            for p in frames:
                a=Matrix(R.T@p.r[parent].T@p.r[n]@R).to_quaternion() if parent else Quaternion()
                if q and q[-1].dot(a)<0:a.negate()
                q.append(a)
            # Match the two one-sided velocities of each periodic channel.
            tangent=q[-2].rotation_difference(q[0]).slerp(q[0].rotation_difference(q[1]),.5)
            q[1]=q[0]@tangent;q[-2]=q[0]@tangent.inverted()
            keys=[];pos=[]
            for j,a in enumerate(q):
                pb.rotation_quaternion=a;pb.keyframe_insert('rotation_quaternion',frame=float(times[j]),group=n)
                b=basis@a
                keys.append([b.x,b.y,b.z,b.w])
                if n=='hips':
                    t=frames[j].p[n]
                    if j in (1,len(frames)-2):t=frames[0].p[n]+(.5 if j==1 else -.5)*(frames[1].p[n]-frames[-2].p[n])
                    pb.location=R.T@(t-rest)
                    pb.keyframe_insert('location',frame=float(times[j]),group=n)
                    pos.append(list(Vector(node.get('translation',(0,0,0)))+basis@pb.location))
            channel(n,'rotation',keys)
            if pos:channel(n,'translation',pos)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for kp in curve.keyframe_points:kp.interpolation='LINEAR'
        print('linear bake',name,action.frame_range[:],flush=True)
        arm.animation_data.action=None
    pack(g,buf,'out/sw-unsettled.glb')
    print('pose tests',[(n,len(crossings(stress(n,m).skin(m)))) for n in tests])
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/unsettled.blend'))

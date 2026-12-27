"""Bake the supplied control rig into two new Blender actions.
Write just their channels after the unchanged model section of the source GLB.
"""
import bpy
from mathutils import Matrix,Quaternion,Vector
from glb import *
from steps import pose,clips
from copy import deepcopy
B=np.diag([-1.,-1.,1.])
def armature():
    arm=bpy.data.objects.new('sw-striker',bpy.data.armatures.new('sw-striker'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b,ref) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=B@a;bone.tail=B@b
        bone.align_roll(Vector(B@ref))
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    return arm
def writer(src):
    g=deepcopy(src.g)
    start=min(sm['input'] for a in g.pop('animations') for sm in a['samplers'])
    cut=g['accessors'][start]['bufferView']
    buf=bytearray(src.buf[:g['bufferViews'][cut]['byteOffset']])
    g['bufferViews']=g['bufferViews'][:cut]
    g['accessors']=g['accessors'][:start]
    g['animations']=[]
    def access(data,kind):
        a=np.asarray(data,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    def begin(name,ts):
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(ts/30,'SCALAR')
        def track(n,prop,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.ids[n],path=prop)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
        return track
    def finish():
        g['buffers'][0]['byteLength']=len(buf)
        j=json.dumps(g,separators=(',',':')).encode()
        j+=b' '*(-len(j)%4);buf.extend(b'\0'*(-len(buf)%4))
        Path(DEST).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    return begin,finish
def bake(src):
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=36
    begin,finish=writer(src)
    arm=armature()
    local={n:np.array(b.matrix_local.to_3x3()).T@B for n,b in arm.data.bones.items()}
    for clip in clips:
        act=bpy.data.actions.new(clip);act.use_fake_user=True
        arm.animation_data.action=act
        ts=np.unique(np.r_[np.arange(0,36.01,.25),.0625,35.9375,6.65,24.65,7.65,25.65,16.05,34.05])
        ps=[pose(clip,t) for t in ts]
        error=max(max(p.errors.values()) for p in ps)
        print('IK',clip,error)
        assert error<.00001
        track=begin(clip,ts)
        for i,n in enumerate(names):
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            p0=bones[n][0]
            x,y,z,w=src.restQ[i];basis=Quaternion((w,x,y,z))
            T=src.restT[i]
            qs=[];locs=[]
            for p in ps:
                a,U=p[p0] if p0 else (O,I)
                b,V=p[n]
                diff=U.T@(b-a)-origin(n)+(origin(p0) if p0 else O)
                loc=local[n]@diff
                locs.append(loc if norm(loc)>1e-8 else O.copy())
                q=Matrix(local[n]@U.T@V@local[n].T).to_quaternion() if p0 else Quaternion()
                if qs and q.dot(qs[-1])<0:q.negate()
                qs.append(q)
            # Shared tangent on either side of the seam, in local joint space.
            dv=(locs[1]-locs[-2])*.5
            locs[-1]=locs[0];locs[1]=locs[0]+dv;locs[-2]=locs[0]-dv
            assert qs[0].dot(qs[-1])>.99999
            qs[-1]=qs[0]
            dq=qs[0].rotation_difference(qs[1]).slerp(qs[-2].rotation_difference(qs[0]),.5)
            qs[1]=qs[0]@dq;qs[-2]=qs[0]@dq.inverted()
            rq=[];lq=[]
            for t,q,loc in zip(ts,qs,locs):
                pb.rotation_quaternion=q;pb.location=loc
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                pb.keyframe_insert('location',frame=float(t),group=n)
                a=(basis@q).normalized()
                rq.append([a.x,a.y,a.z,a.w] if p0 else src.restQ[i])
                lq.append(T+np.array(basis@Vector(loc)))
            track(n,'rotation',rq);track(n,'translation',lq)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        err=[]
        for t in (0,6,13,20,27,35):
            sc.frame_set(t);bpy.context.view_layer.update()
            for n in names:err.append(norm(B@np.array(arm.pose.bones[n].head)-ps[np.where(ts==t)[0][0]][n][0]))
        print(clip,'Blender evaluated residual',max(err))
        assert max(err)<.00002
        arm.animation_data.action=None
    finish()
    return GLB(DEST)

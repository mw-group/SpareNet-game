"""Replace just the animation suffix of the accepted GLB.
Keep the exact original bufferViews, skin, normals, UVs, image and node transforms.
"""
import os,bpy
from mathutils import Vector
from publish import read,write,skeleton
from acting import *
def values(g,buf,i):
    a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
    dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    return np.frombuffer(buf,dtype=dtype,offset=b.get('byteOffset',0)+a.get('byteOffset',0),
            count=b['byteLength']//np.dtype(dtype).itemsize).reshape(a['count'],-1)
def split(g):
    a=min(s['input'] for an in g['animations'] for s in an['samplers'])
    v=g['accessors'][a]['bufferView']
    return a,v,g['bufferViews'][v]['byteOffset']
def quat(q):return Quaternion((q[3],*q[:3]))
def xyzw(q):return [q.x,q.y,q.z,q.w]

def bake(src,dst,models):
    arm=skeleton(models[1])
    g,buf=read(src)
    nodes={nd['name']:i for i,nd in enumerate(g['nodes'])}
    idledata={}
    idleclip=next(a for a in g['animations'] if a['name']=='idle')
    for c in idleclip['channels']:
        idledata[c['target']['node'],c['target']['path']]=values(g,buf,idleclip['samplers'][c['sampler']]['output'])[0].copy()
    a,v,size=split(g)
    buf=buf[:size]
    del g['accessors'][a:],g['bufferViews'][v:]
    g['animations']=[]
    def block(arr):
        buf.extend(b'\0'*(-len(buf)%4))
        arr=np.asarray(arr,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        typ={1:'SCALAR',3:'VEC3',4:'VEC4'}[arr.size//len(arr)]
        attr=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,type=typ,count=len(arr))
        if typ=='SCALAR':attr.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(attr)
        return len(g['accessors'])-1
    bind={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    bpy.context.scene.frame_end=max(dur.values())
    for name,end in dur.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,samplers=[],channels=[])
        g['animations'].append(anim)
        # Compact rest plateaux give both sides of a closed seam zero velocity.
        times=samples(name)
        if name not in ('reap','rake2','killed','rise'):times=np.insert(times,1,.075)
        if name not in ('open','killed','die'):times=np.insert(times,-1,end-.075)
        frames=[home if t==.075 or t==end-.075 else pose(name,t) for t in times]
        srcid=block(times/30)
        for n,(parent,head,tail) in bones.items():
            i=nodes[n];nd=g['nodes'][i]
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            basis=quat(nd.get('rotation',[0,0,0,1]))
            location=Vector(nd.get('translation',[0,0,0]))
            def track(path,seq):
                for j,p in enumerate(frames):
                    if p is home and (i,path) in idledata:seq[j]=idledata[i,path]
                    if path=='rotation' and j and np.dot(seq[j],seq[j-1])<0:seq[j]=-np.asarray(seq[j])
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
                anim['samplers'].append(dict(input=srcid,output=block(seq),interpolation='LINEAR'))
            locs=[];qs=[];scales=[]
            for t,p in zip(times,frames):
                q=Matrix(bind[n].T@p.r[parent].T@p.r[n]@bind[n]).to_quaternion() if parent else Quaternion()
                if qs and (basis@q).dot(quat(qs[-1]))<0:q.negate()
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qs.append(xyzw((basis@q).normalized()))
                if n in ('hips','shoulderR','cord','hook'):
                    shift=p.r[parent].T@(p.p[n]-p.p[parent])-(head-start(parent))
                    l=Vector(bind[n].T@shift*.001)
                    pb.location=l;pb.keyframe_insert('location',frame=float(t),group=n)
                    locs.append(list(location+basis@l))
                if n=='cord':
                    pb.scale=(1,p.scale,1);pb.keyframe_insert('scale',frame=float(t),group=n)
                    scales.append([1,p.scale,1])
            track('rotation',qs)
            if locs:track('translation',locs)
            if scales:track('scale',scales)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('bake',name,action.frame_range[:],len(times))
        arm.animation_data.action=None
    write(dst,g,buf)
    arm.animation_data.action=bpy.data.actions['cast']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/weigher.blend'))

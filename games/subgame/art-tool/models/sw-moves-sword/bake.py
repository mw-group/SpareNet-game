import bpy
from mathutils import Matrix,Vector,Quaternion
from choreography import *
flip=np.diag([-1.,-1.,1.])
def armature():
    import model
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs=bpy.context.preferences.filepaths
    prefs.save_version=0
    if hasattr(prefs,'file_preview_type'):prefs.file_preview_type='NONE' 
    # Re-create the reference control skeleton, with Blender zero roll on the four new bones.
    src=ref('publish','def skeleton','    bpy.ops.export_scene').replace("b.align_roll(","if name not in cloth: b.align_roll(")
    exec(src+"    return arm\n",globals())
    # Use the actual approved render meshes including the original UV charts & material.
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/sw-body.glb'),import_pack_images=True)
    obs=[bpy.data.objects[n] for n in ('body','sword')]
    for o in obs:
        o.parent=None;o.modifiers.clear()
    for a in list(bpy.data.objects):
        if a not in obs:bpy.data.objects.remove(a,do_unlink=True)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    arm=skeleton(obs)
    bpy.context.scene.frame_end=120
    return arm
cloth=['cape1','cape2','skirtF','skirtB']
def addcloth(seq,n,ts):
    # Sample earlier velocities in game space. Delay increases toward the hem.
    H=np.array([f.pos('hips')+travel(n,t)*Y for f,t in zip(seq,ts)])
    B=np.array([f.pos('back')+travel(n,t)*Y for f,t in zip(seq,ts)])
    def take(tr,t):
        if n in loops:t%=dur[n]
        return np.array([np.interp(t,ts,x) for x in tr.T])
    def delayed(tr,t,d):return (take(tr,t-d+1.5)-take(tr,t-d-1.5))/3
    for i,(f,t) in enumerate(zip(seq,ts)):
        hip=f.rot('hips');ch=f.rot('chest')
        def direction(R):return degrees(atan2(R[0,1],R[1,1]))
        h=direction(hip);c=direction(ch)
        def breeze(tr,delay,ang):
            x,y,z=yaw(ang).T@delayed(tr,t,delay)
            return np.clip([140*x,195*y,-210*z],-43,43)
        close=1.
        if n not in loops:
            close=smooth((dur[n]-t)/5)
            if n in ['light1','heavy','kill','backstab']:close*=smooth(t/3)
            if n in ['light1','light2']:close*=smooth(abs(t-15)/3)
            if n in ['light2','light3']:close*=smooth(t/3)
        air=(21+6*sin(2*np.pi*(t-3)/18)) if n=='fall' else 0
        u,vv,w=breeze(B,2.25,c)*close
        # upper cape must clear the angled back even on a full bow
        arch=degrees(atan2(-ch[2,1],ch[2,2]))
        arc=max(arch+7,12+.74*vv+.43*w+air)
        f.attached('cape1',yaw(c)@pitch(arc)@lean(u*.55))
        u,vv,w=breeze(B,3.85,c)*close
        arc=max(6,9+vv+.48*w+air*1.55,.36*arc)
        f.attached('cape2',yaw(c)@pitch(arc)@lean(u))
        u,vv,w=breeze(H,2.45,h)*close
        for k,s in [('skirtF',1),('skirtB',-1)]:
            knees=[yaw(h).T@(f.pos('shin'+b)-f.pos('leg'+b)) for b in sides]
            lift=max(degrees(atan2(s*y-.056,max(.022,-z))) for x,y,z in knees)
            lag=air*.65+max(0,w)*.38-s*vv*.61
            a=max(7,12+lag,lift+3)
            if k=='skirtB':
                a=max(a,degrees(atan2(-hip[2,1],hip[2,2]))+15)
            else:
                # Raise the hem as the knee travels under the centre panel.
                for knee in ('shinL','shinR'):
                    x,y,z=yaw(h).T@(f.pos(knee)-f.pos('hips'))
                    under=smooth((.227-abs(x))/.131)
                    a=max(a,min(98,degrees(atan2(y-.04,max(.004,-z)))+20*under-2))
            
            f.attached(k,yaw(h)@pitch(-s*a)@lean(.4*u))
            if k=='skirtF':
                # A raised thigh lifts the cloth at the waist as well as
                # rotating it. Slide the unweighted tab up the belt.
                push=max(smooth((.21-abs(x))/.165)*smooth((y-.238)/.147)
                         for x,y,z in [yaw(h).T@(f.pos(leg)-f.pos('hips')) for leg in ('shinL','shinR')])
                f.waist=push*(.076*Z+.062*yaw(h)@Y)
                f.d[k]=(f.pos(k)+f.waist,f.rot(k))
def quat(M):return Matrix(M).to_quaternion().normalized()
def export(path):
    arm=armature()
    g,buf=read('refs/sw-body.glb')
    buf=bytearray(buf[:g['bufferViews'][14]['byteOffset']])
    del g['bufferViews'][14:]; del g['accessors'][13:]
    g['animations']=[]
    nodes=g['nodes'];ids={a['name']:i for i,a in enumerate(nodes)}
    sk=g['skins'][0]
    def access(a,kind):
        val=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=val.nbytes))
        buf.extend(val.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(val),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(val.min())],max=[float(val.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    B={k:C@flip@np.array(b.matrix_local.to_3x3()) for k,b in arm.data.bones.items()}
    ibm=np.frombuffer(buf,dtype='<f4',count=28*16,offset=296316).copy().reshape(28,16).tolist()
    for k in cloth:
        p,a,b=bones[k];ids[k]=len(nodes)
        B[k]=np.array(quat(B[k]).to_matrix())
        q=quat(B[p].T@B[k])
        nodes.append(dict(name=k,translation=(B[p].T@C@(a-rest[p][0])).tolist(),rotation=[q.x,q.y,q.z,q.w]))
        nodes[ids[p]].setdefault('children',[]).append(ids[k]);sk['joints'].append(ids[k])
        M=np.eye(4);M[:3,:3]=B[k];M[:3,3]=C@a
        ibm.append(np.linalg.inv(M).T.ravel().tolist())
    bind_bytes=np.asarray(ibm,dtype='<f4').tobytes()
    # Grow the original inverse-bind block in place. The first 28 matrices are unchanged.
    vbind=g['bufferViews'][7]
    assert bind_bytes[:1792]==buf[vbind['byteOffset']:vbind['byteOffset']+1792]
    off=vbind['byteOffset']+1792
    buf[off:off]=bind_bytes[1792:]
    vbind['byteLength']=len(bind_bytes)
    g['accessors'][6]['count']=len(bones)
    for bv in g['bufferViews'][8:]:bv['byteOffset']+=len(bind_bytes)-1792
    refGL=read('refs/sw-body.glb')
    def first(k):
        a=refGL[0]['animations'][0]
        for ch in a['channels']:
            if ch['target']==dict(node=ids[k],path='rotation'):
                idx=a['samplers'][ch['sampler']]['output']
                bv=refGL[0]['bufferViews'][refGL[0]['accessors'][idx]['bufferView']]
                return np.frombuffer(refGL[1],dtype='<f4',count=4,offset=bv['byteOffset']).tolist()
        return nodes[ids[k]].get('rotation',[0,0,0,1])
    arm.animation_data_create()
    for n in dur:
        ts=times(n)
        fs=[motion(n,t) for t in ts];addcloth(fs,n,ts)
        a=bpy.data.actions.new(n);a.use_fake_user=True
        arm.animation_data.action=a
        anim=dict(name=n,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(ts/30,'SCALAR')
        def channel(k,key,vals):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=key)))
            anim['samplers'].append(dict(input=source,output=access(vals,'VEC4' if key=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for k,(p,_,_) in bones.items():
            pb=arm.pose.bones[k];pb.rotation_mode='QUATERNION'
            node=nodes[ids[k]];x,y,z,w=node.get('rotation',[0,0,0,1])
            q0=Quaternion((w,x,y,z))
            qs=[quat(B[k].T@C@f.rot(p).T@f.rot(k)@C@B[k]) if p else Quaternion() for f in fs]
            if n in loops:
                tan=qs[0].rotation_difference(qs[1]).slerp(qs[-2].rotation_difference(qs[0]),.5)
                qs[1]=qs[0]@tan;qs[-2]=qs[0]@tan.inverted()
            rots=[];locs=[]
            for j,(t,q,f) in enumerate(zip(ts,qs,fs)):
                if j and q.dot(qs[j-1])<0:q.negate()
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=k)
                r=q0@q
                atready=(j==len(ts)-1 and n not in loops or j==0 and n in ['light1','heavy','kill','backstab'])
                if atready and k not in cloth:
                    x,y,z,w=first(k);r=Quaternion((w,x,y,z))
                if rots and np.dot([r.x,r.y,r.z,r.w],rots[-1])<0:r.negate()
                rots.append([r.x,r.y,r.z,r.w])
                if k=='skirtF':
                    loc=B[k].T@C@f.rot(p).T@f.waist
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=k)
                    locs.append(Vector(node['translation'])+q0@Vector(loc))
                if k=='hips':
                    pos=f.pos(k)
                    if n in loops and j in (1,len(ts)-2):
                        pos=fs[0].pos(k)+(fs[1].pos(k)-fs[-2].pos(k))*(.5 if j==1 else -.5)
                    loc=B[k].T@C@(pos-rest[k][0])
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=k)
                    locs.append(Vector(node['translation'])+q0@Vector(loc))
            channel(k,'rotation',rots)
            if locs:channel(k,'translation',locs)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',n,a.frame_range[:])
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['light1']
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,path)

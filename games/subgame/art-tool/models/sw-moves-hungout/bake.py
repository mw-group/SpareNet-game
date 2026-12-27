"""Bake onto the accepted armature. The glTF skin, mesh, bind data and material
are copied, never re-encoded. Review scene and additional contact print in tmp/."""
import json,struct,os
import bpy
from mathutils import Matrix,Quaternion,Vector
from player import File,source,output,C
from motions import *
def build(pl,frames,inspect):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(source),import_pack_images=True,bone_heuristic='BLENDER')
    scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=120;scene.render.fps=30
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    ob=next(o for o in scene.objects if o.type=='MESH')
    arm.animation_data_clear()
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    arm.animation_data_create()
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'
        pb.matrix_basis=Matrix.Identity(4)
    print(arm,len(arm.data.bones),len(ob.data.vertices))
    g=pl.g
    # Slice at the old animation boundary, preserving the exact static binary.
    start=g['bufferViews'][8]['byteOffset']
    buf=bytearray(pl.data[:start])
    _,idle=pl.channels('hangs')
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8];g['animations']=[]
    def store(A,kind):
        V=np.asarray(A,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=V.nbytes))
        buf.extend(V.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(V),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(V.min())],max=[float(V.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    solved={}
    def bake(name):
        ts=frames(name)
        poses=[action(name,t) for t in ts]
        solved[name]=pl.solved(poses)
        time=store(ts/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=pl.ids[n],path=path)))
            anim['samplers'].append(dict(input=time,output=store(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        act=bpy.data.actions.new(name);act.use_fake_user=True
        slot=act.slots.new('OBJECT',arm.name)
        bag=act.layers.new('Cloth').strips.new(type='KEYFRAME').channelbags.new(slot)
        def keys(pb,path,A):
            for i,vals in enumerate(np.asarray(A).T):
                curve=bag.fcurves.new(pb.path_from_id(path),index=i)
                curve.keyframe_points.add(len(ts))
                curve.keyframe_points.foreach_set('co',np.column_stack((ts,vals)).astype('f').ravel())
                for key in curve.keyframe_points:key.interpolation='LINEAR'
                curve.update()
        for n,(parent,h,_) in bones.items():
            pb=arm.pose.bones[n]
            B=pl.bind[n]
            U=pl.bind[parent] if parent else C.T
            # BLENDER import may set a different bone roll. Use the native
            # bone basis for the Blender action and the file basis for glTF.
            M=np.array(pb.bone.matrix_local.to_3x3().normalized())
            x,y,z,w=idle[n,'rotation'][0]
            q0=Quaternion((w,x,y,z))
            loc0=idle[n,'translation'][0]
            location=[];orientation=[];scale=[]
            pos=[];rot=[];scl=[]
            for i,p in enumerate(poses):
                par=p.R[parent] if parent else I
                R=par.T@p.R[n]
                shift=par.T@(p.P[n]-p.P[parent])-(h-bones[parent][1]) if parent else O
                if np.max(abs(shift))<1e-9:shift=O
                sc=p.S[n]
                qb=Matrix(M.T@R@M).to_quaternion()
                if i and qb.dot(last)<0:qb.negate()
                last=qb
                location.append(M.T@shift);orientation.append(tuple(qb));scale.append(np.diag(M.T@sc@M))
                q=q0@Matrix(B.T@R@B).to_quaternion()
                if np.max(abs(R-I))<1e-10:q=q0.copy()
                if i and prev.dot(q)<0:q.negate()
                prev=q
                pos.append(loc0+U.T@shift);rot.append([q.x,q.y,q.z,q.w])
                scl.append(np.diag(B.T@sc@B))
            keys(pb,'location',location);keys(pb,'rotation_quaternion',orientation);keys(pb,'scale',scale)
            channel(n,'translation',pos);channel(n,'rotation',rot);channel(n,'scale',scl)
        arm.animation_data.action=act;arm.animation_data.action_slot=slot
        scene.frame_set(int(ts[len(ts)//2]))
    for name in lengths:bake(name)
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(output,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    read=File(output)
    assert read.data[:start]==pl.data[:start]
    stats={}
    # Sample at keyed instants and halfway between, including the subframes.
    for name in lengths:
        ts=frames(name)
        v,_,_=read.sample(name)
        err=abs(v-solved[name]).max()
        print(name,'max skin deviation %.8f'%err,flush=True)
        assert err<.00002
        t2=np.sort(np.r_[ts,(ts[1:]+ts[:-1])*.5])
        V,P,pal=read.sample(name,t2/30)
        hits=inspect(read,name,t2,V)
        stats[name]=dict(hits=hits,samples=len(t2),error=float(err))
    with open('tmp/check.json','w') as fp:json.dump(stats,fp)
    arm.animation_data.action=bpy.data.actions['notice'];scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/hungout.blend'))
    gallery(scene,arm,ob,read)
def gallery(scene,arm,ob,read):
    # An independent contact print of the actual Blender action evaluations.
    from math import radians
    mat=ob.data.materials[0];nt=mat.node_tree
    tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    sh=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(tex.outputs[0],sh.inputs[0]);nt.links.new(sh.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    ob.hide_render=True
    guide=read.P
    base=np.array([tuple(v.co) for v in ob.data.vertices])
    lut={tuple(np.round(p,4)):i for i,p in enumerate(guide)}
    order=[lut[tuple(np.round(p,4))] for p in base]
    def add(n,t,x,z,w,h,az,el):
        arm.animation_data.action=bpy.data.actions[n]
        scene.frame_set(int(t),subframe=t-int(t))
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        P=np.empty(len(base)*3,dtype='f');ev.data.vertices.foreach_get('co',P)
        P=P.reshape(-1,3).astype(float)
        cmp=read.sample(n,np.array([t/30]))[0][0,order]
        print('Blender playback',n,t,np.max(abs(P-cmp)))
        V=P@(rx(el)@rz(-az)).T
        V=(V-(V.min(0)+V.max(0))*.5)*min(w/np.ptp(V[:,0]),h/np.ptp(V[:,2]))+[x,0,z]
        me=ob.data.copy();me.vertices.foreach_set('co',V.astype('f').ravel());me.update()
        inst=bpy.data.objects.new('Proof',me);bpy.context.collection.objects.link(inst)
    for i,(name,t,a,e) in enumerate([('notice',18,7,-17),('drop',20,52,13),('drop-hold',16.5,-37,14),('slap',13,-30,-12),('slap',21.5,56,10),
        ('hurt',4,-44,13),('open',66,26,0),('killed',23,-59,0),('rise',16,28,-16),('die',111,144,62)]):
        add(name,t,1.45+2.9*(i%5),6.45-4.2*(i//5),2.76,4,a,e)
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.ortho_scale=14.5
    c=bpy.data.objects.new('Proof',cam);c.location=(7.25,-20,4.35);c.rotation_euler=(radians(90),0,0)
    bpy.context.collection.objects.link(c);scene.camera=c
    scene.world=bpy.data.worlds.new('Backdrop');scene.world.color=(.13,.15,.16)
    scene.view_settings.view_transform='Standard'
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=2;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.resolution_x=2000;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=os.path.abspath('tmp/blender.png')
    bpy.ops.render.render(write_still=True)

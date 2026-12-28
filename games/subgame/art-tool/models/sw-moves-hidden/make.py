"""Rebuild inside Blender 5.1. Run with node blender.mjs make.py ."""
import os, sys, subprocess
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here);sys.path.insert(0,here)
import bpy,ast
from mathutils import Matrix,Quaternion,Vector
from controls import *
import model
# Reuse the reference packer without its unavailable sample/inspectglb imports.
def load_packer():
    tree=ast.parse(open('refs/publish.py').read())
    tree.body=[n for n in tree.body if getattr(n,'name',None)=='pack']
    exec(compile(tree,'refs/publish.py','exec'),globals())
load_packer()
path="out/sw-moves-hidden.glb"
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    # Use the reference geometry and original JPEG, with the four cloth bones
    # already in the accepted bind. Drop *all* old channels and their buffers.
    g,buf=read('refs/sw-moves-great.glb')
    g['animations']=[]
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    buf=bytearray(buf[:g['bufferViews'][-1]['byteOffset']+g['bufferViews'][-1]['byteLength']])
    pack(g,buf,'tmp/blank.glb')
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=63
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('tmp/blank.glb'),bone_heuristic='BLENDER',guess_original_bind_pose=True)
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    ob=next(o for o in scene.objects if o.type=='MESH')
    assert set(arm.data.bones.keys())==set(bones)
    m=model.build()
    assert len(m.F)>1000 and len(ob.data.polygons)==len(src.meshes[0]['F'])
    print('Rig',arm.name,len(arm.data.bones),'surface',ob.name,len(ob.data.polygons))
    return arm,g,buf
def bake():
    arm,g,buf=fresh()
    arm.animation_data_create()
    def access(values,kind):
        data=np.asarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes))
        buf.extend(data.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(data),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(data.min())],max=[float(data.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    bind={n:np.linalg.inv(src.bind[src.ids[n]])[:3,:3] for n in bones}
    flip=np.diag([-1.,-1.,1.])
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    base=src.clips['great-ready'][1]
    tangents={}
    for i,name in enumerate(actions):
        times=samples(i)
        frames=[dressed(i,t) for t in times]
        a=bpy.data.actions.new(name)
        a.use_fake_user=True;arm.animation_data.action=a
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/100,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        def unaltered(t):
            return (i in (0,3) and t<=.05) or t>=duration[i]-.05
        for n in bones:
            node=src.nodes[src.ids[n]]
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            x,y,z,w=node.get('rotation',[0,0,0,1])
            reference=Quaternion((w,x,y,z))
            prev=None;prevb=None;rotations=[];locations=[]
            incoming=tangents.get(n)
            outgoing=(86,84,None,None)[i]
            B=C@bind[n]; U=flip@R[n]
            for t,f in zip(times,frames):
                r=rel(f,n)
                q=reference@Matrix(B.T@r@B).to_quaternion()
                if unaltered(t) or n=='root':
                    x,y,z,w=base[src.ids[n],'rotation'][0];q=Quaternion((w,x,y,z))
                if prev and prev.dot(q)<0:q.negate()
                qb=Matrix(U.T@r@U).to_quaternion()
                if prevb and prevb.dot(qb)<0:qb.negate()
                # Mirror the incoming one-sided tangent at both branch points
                # for linear/slerp interpolation across the clip boundary.
                delta=f.pos(n)-rest[n][0]
                if i in (1,2) and t==.05:
                    dq,db,step=incoming
                    q=prev@dq;qb=prevb@db
                    delta=last_delta+step
                if t==outgoing:
                    tangents[n]=(prev.rotation_difference(q),prevb.rotation_difference(qb),delta-last_delta)
                prev=q;prevb=qb;last_delta=delta
                rotations.append((q.x,q.y,q.z,q.w))
                pb.rotation_quaternion=qb
                pb.keyframe_insert('rotation_quaternion',frame=float(t*.3),group=n)
                if n in ('hips','root'):
                    loc=Vector(node.get('translation',[0,0,0]))+reference@Vector(B.T@delta)
                    if unaltered(t) or n=='root':loc=base[src.ids[n],'translation'][0]
                    locations.append(list(loc))
                    pb.location=U.T@delta
                    pb.keyframe_insert('location',frame=float(t*.3),group=n)
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
        print('Baked',name,a.frame_range[:],len(times))
        arm.animation_data.action=None
    pack(g,buf,path)
    bpy.context.scene.frame_set(0)
    arm.animation_data.action=bpy.data.actions.get(actions[0])
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'),copy=True)
bake()
from verify import check
check(path)
subprocess.run(['python3','sheets.py'],cwd=here,check=True)
# Independent import. Inspect the armature and the glTF actions as Blender
# actually reads them, including the fractional final frame of the second cut.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER',guess_original_bind_pose=True)
scene=bpy.context.scene
arm=next(o for o in scene.objects if o.type=='ARMATURE')
print('Reloaded scene',[(o.name,o.type) for o in scene.objects],list(arm.data.bones.keys()))
print('Imported tracks',[(s.name,[(t.name,t.frame_start,t.frame_end) for t in s.strips]) for s in arm.animation_data.nla_tracks] if arm.animation_data else [])
# Blender may additionally synthesize a holder for the animated hierarchy.
# The GLB itself must have exactly the approved joints.
reloaded=File(path)
assert len(reloaded.joints)==32 and len(reloaded.meshes)==1 and set(reloaded.names)==set(bones)
assert set(bones).issubset(arm.data.bones.keys())
print('Round trip', [(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
clips=[a for a in bpy.data.actions if any(s in a.name for s in actions)]
assert len(clips)==4
for i,n in enumerate(actions):
    a=next(a for a in clips if n in a.name and abs(a.frame_range[1]-duration[i]*.3)<.002)
    assert abs(a.frame_range[0])<.001


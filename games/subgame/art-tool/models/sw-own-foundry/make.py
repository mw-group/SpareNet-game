"""Run with node blender.mjs make.py. All paths are relative to the job directory."""
import os,sys,subprocess,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from check import *
import model
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
def rebuild():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh=model.mesh(model.build(),'body')
    shape=np.array([p.co[:] for p in mesh.data.vertices])
    # The accepted topology is built by refs/model.py. Retain the exact original
    # UV splits, normals and JPEG by mounting the published mesh on the rig.
    print('built control surface',len(shape),'vertices',flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g,b=clean()
    del g['animations']
    pack(g,b,'tmp/rig.glb')
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('tmp/rig.glb'),bone_heuristic='BLENDER',guess_original_bind_pose=True)
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    assert set(arm.pose.bones.keys())==set(bones)
    bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=59
    bpy.context.view_layer.objects.active=arm
    arm.animation_data_create()
    flip=np.diag([-1.,-1.,1.])
    restR={k:np.array(b.matrix_local.to_3x3()) for k,b in arm.data.bones.items()}
    def commit(i,ts,poses):
        # Match the public rig's Blender basis as well as the packed glTF channels.
        a=bpy.data.actions.new(names[i]);a.use_fake_user=True;arm.animation_data.action=a
        for k,(p,_,_) in bones.items():
            pb=arm.pose.bones[k];pb.rotation_mode='QUATERNION'
            prev=None;B=flip@restR[k]
            for j,(t,f) in enumerate(zip(ts,poses)):
                if j==0:f=initial[starts[i]]
                if j==len(ts)-1:f=initial[exits[i]]
                rot=B.T@f.rot(p).T@f.rot(k)@B if p else I
                q=Matrix(rot).to_quaternion()
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t)*30,group=k)
                if k=='hips':
                    pb.location=B.T@(f.pos(k)-rest[k][0])
                    pb.keyframe_insert('location',frame=float(t)*30,group=k)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',a.name,a.frame_range[:],flush=True)
        arm.animation_data.action=None
    bake(commit)
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/foundry.blend'),compress=True)
    gl=File('out/sw-own-foundry.glb')
    rows,outcomes=check(gl,BVHTree)
    json.dump([rows,outcomes],open('tmp/check.json','w'),indent=2)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-own-foundry.glb'))
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==4
    from audit import verify,measure
    verify(gl);measure(gl)
    from proof import grid
    grid(gl)
    print('Foundry check complete',flush=True)
    # Compose at native resolution with a bilinear, unlit glTF raster and Pillow.
    # This system Python step is also usable on its own to review a finished file.
    py=shutil.which('python3')
    print('Sheet python',py,flush=True)
    if py:subprocess.run([py,'sheet.py','proof'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
    from report import write_notes
    write_notes(gl)
if __name__=='__main__':rebuild()

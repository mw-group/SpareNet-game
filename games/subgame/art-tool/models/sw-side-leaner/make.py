"""Run with node blender.mjs make.py. Add proof for Workbench renders or test for a fast geometry check."""
import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
import bpy
import numpy as np
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
from glb import motion,deliver,File,bake,save,ref,target
from steps import N,score
for folder in ('tmp','out'):Path(folder).mkdir(exist_ok=True)
def assemble(m,clips):
    # Same rig basis as refs/deliver.py. Work at the actual split UV
    # vertices to permit a direct comparison with the shipped skin.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=N
    arm=bpy.data.objects.new('sw-leaner',bpy.data.armatures.new('sw-leaner'))
    sc.collection.objects.link(arm);arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    R=deliver.R;flip=motion.flip;bones=motion.bones
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones.new(n)
        j.head=flip@a;j.tail=flip@b;j.align_roll(Vector(flip@R[n][:,2]))
        if p:j.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    me=bpy.data.meshes.new('body')
    me.from_pydata((m.pos[:,[0,2,1]]*[1,-1,1]).tolist(),[],m.F.tolist())
    me.uv_layers.new().data.foreach_set('uv',m.UV.astype('f').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(m.F),dtype=bool))
    normal=m.acc(m.g['meshes'][0]['primitives'][0]['attributes']['NORMAL'])
    me.normals_split_custom_set_from_vertices((normal[:,[0,2,1]]*[1,-1,1]).tolist())
    ob=bpy.data.objects.new('body',me);sc.collection.objects.link(ob)
    ob.parent=arm
    ob.modifiers.new('sw-leaner','ARMATURE').object=arm
    for u,n in enumerate(m.names):
        g=ob.vertex_groups.new(name=n)
        for i,k in zip(*np.where((m.J==u)&(m.W>0))):g.add([int(i)],float(m.W[i,k]),'REPLACE')
    tex=Path('tmp/ash.jpg');tex.write_bytes(m.texbytes)
    im=bpy.data.images.load(str(tex.resolve()));im.pack()
    assert tuple(im.size)==(1024,1024)
    mat=bpy.data.materials.new('Grey office');mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    image=nt.nodes.new('ShaderNodeTexImage');image.image=im
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    emission=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(image.outputs[0],emission.inputs[0]);nt.links.new(emission.outputs[0],output.inputs[0])
    image.location=(-520,0);emission.location=(-180,0)
    nt.nodes.active=image;me.materials.append(mat)
    arm.animation_data_create()
    for name,tracks in clips.items():
        act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
        for (n,path),values in tracks.items():
            b=arm.pose.bones[n];b.rotation_mode='QUATERNION'
            p=bones[n][0]
            basis=Quaternion(np.roll(deliver.quat((R[p].T if p else deliver.gltf)@R[n]),1)).inverted()
            for t,q in enumerate(values):
                if path=='rotation':
                    b.rotation_quaternion=basis@Quaternion(np.roll(q,1))
                    b.keyframe_insert('rotation_quaternion',frame=t,group=n)
                else:
                    b.location=R[n].T@(R[p]@q-bones[n][1])
                    b.keyframe_insert('location',frame=t,group=n)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
    return arm,ob
def crosscheck(arm,ob,m):
    mesh=np.zeros(m.pos.shape,'f')
    error=[]
    for name in m.A:
        arm.animation_data.action=bpy.data.actions[name]
        for t in range(N+1):
            bpy.context.scene.frame_set(t)
            dg=bpy.context.evaluated_depsgraph_get()
            ob.evaluated_get(dg).data.vertices.foreach_get('co',mesh.ravel())
            error.append(np.linalg.norm(mesh-m.pose(name,t),axis=1).max())
    print('Blender versus GLB max vertex diff (mm)',max(error)*1000)
    assert max(error)<.00002
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE' 
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('tmp/side.blend').resolve()))
def geometry(m,count):
    _,sel,idx=np.unique(m.pos,axis=0,return_index=True,return_inverse=True)
    F=idx.reshape(-1)[m.F].tolist()
    labels=np.arange(len(sel))
    for a,b,c in F:
        for j in (b,c):
            if labels[a]!=labels[j]:labels[labels==labels[j]]=labels[a]
    shells=len(np.unique(labels))
    def tag(i):return m.names[m.J[sel[i],m.W[sel[i]].argmax()]]
    def desc(i):return '+'.join(sorted(set(tag(j) for j in F[i])))
    result={}
    for name in m.A:
        data=[];pairs=Counter()
        for t in np.arange(0,N*count+1)/count:
            P=m.pose(name,t)[sel]
            tree=BVHTree.FromPolygons(P.tolist(),F,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i]).intersection(F[j])]
            data.append(len(hits))
            pairs.update((desc(i),desc(j)) for i,j in hits)
        print(name,'hits/pose',max(data),'frames',[(i/count,x) for i,x in enumerate(data) if x][:55])
        print(pairs.most_common(12))
        result[name]=max(data)
    return shells,result

def flat_proof(arm):
    # Final full-size Workbench inspection. The camera only exists in this
    # check, after the rig and GLB are written.
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.view_settings.view_transform='Standard'
    shade=sc.display.shading;shade.light='FLAT';shade.color_type='TEXTURE'
    shade.show_shadows=False;shade.show_cavity=False;shade.show_object_outline=False
    sc.render.resolution_x=800;sc.render.resolution_y=800;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Proof');sc.world.color=(.43,.41,.38)
    sc.camera=bpy.data.objects.new('Check',bpy.data.cameras.new('Check'))
    sc.collection.objects.link(sc.camera)
    sc.camera.data.lens=48
    sc.camera.location=(0,-2.66,1.64)
    sc.camera.rotation_euler=(Vector((0,0,.85))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    for name,t in [('walk-left',25),('walk-right',18)]:
        arm.animation_data.action=bpy.data.actions[name]
        sc.frame_set(t)
        sc.render.filepath=str(Path('tmp/'+name+'.png').resolve())
        bpy.ops.render.render(write_still=True)

clips=bake()
save(clips)
m=File(target)
shells,hits=geometry(m,1 if 'test' in sys.argv else 2)
print('shells',shells)
if 'test' not in sys.argv:
    arm,ob=assemble(m,clips)
    crosscheck(arm,ob,m)
    import checks,subprocess
    checks.report(m,shells,hits)

    if 'proof' in sys.argv:flat_proof(arm)

    # Run the supplied proof renderer in the local Python that has Pillow.
    # Blender itself is only launched by the job runner.
    subprocess.run(['python3','-B','sheet.py'],check=True)

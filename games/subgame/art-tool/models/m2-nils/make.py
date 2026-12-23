"""Rebuild in Blender with node blender.mjs make.py"""
import os,sys
import bpy,numpy as np
from mathutils import Vector
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path[:0]=[here,here+'/refs']
import rig,checks
from preserve import clips,read
ref='refs/m2-nils.glb'
dest='out/m2-nils.glb'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []

def start(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    ar=next(x for x in bpy.data.objects if x.type=='ARMATURE')
    ob=next(x for x in bpy.data.objects if x.type=='MESH')
    rig.action(ar,None,0)
    return ar,ob

def paths(ar):
    for b in ar.data.bones:print(b.name, np.round(np.array(b.head_local)*1000))
    for a in bpy.data.actions:
        print(a.name,a.frame_range)
        for i in range(0,int(a.frame_range[1])+1,4):
            rig.action(ar,a.name,i)
            print(i,end=' ')
            for end in ['R','L']:
                for bone in ['fore','hand']:
                    b=ar.pose.bones[bone+end]
                    print((np.array(b.head)*[1000,-1000,1000]).round().astype(int),end=' ')
                print((np.array(b.matrix@b.bone.matrix_local.inverted()@Vector((.37 if end=='R' else -.37,-.025,.44)))*[1000,-1000,1000]).round().astype(int),end=' / ')
            print()
    rig.action(ar,None,0)

if __name__=='__main__':
    ar,old=start(ref)
    if 'paths' in args: paths(ar)
    if 'paths' not in args:
        bpy.data.objects.remove(old,do_unlink=True)
        for data in [bpy.data.meshes,bpy.data.materials]:
            for d in list(data):
                if d.users==0:data.remove(d)
        import sculpt,review,studio,bake
        o=sculpt.build(ar)
        checks.check(o,sculpt.boxes)
        review.detail(o,sculpt.boxes)
        checks.charts(o,sculpt.boxes)
        checks.motion_quality(o,ar)
        review.hits(o,ar,sculpt.boxes,'verbose' in args)
        if 'test' not in args:
            a=bake.surface_bake(o,o.data,96)
            if 'clay' in args:
                p=np.array([211,174,142])*np.clip(.82+a[:,:,3:6]@[-.35,-.45,.62]*np.ones((1,1)),.43,1.2)[:,:,None]*(1-a[:,:,6:7]*.8)
                bake.material(o,bake.expand(p,a[:,:,7]>.5,6))
            else:
                import paint
                paint.bake_atlas(o,a,sculpt.boxes)
            if 'clay' not in args and 'preview' not in args:
                import deliver
                deliver.sample_export(o,ar)
                ar,o=start(dest)
                im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
                print('Reimported image',list(im.size))
                assert tuple(im.size)==(1024,1024)
                assert len(ar.data.bones)==18 and len(bpy.data.actions)==3
                assert o.parent==ar and not o.data.color_attributes and not o.data.shape_keys
                assert max(len(v.groups) for v in o.data.vertices)<=4
                for a in bpy.data.actions:
                    assert np.allclose(np.array(a.frame_range)/24,clips(read(ref)[0])[a.name])
            studio.proof(ar,o)
            if 'clay' not in args and 'preview' not in args:
                studio.game(ar,o)
                studio.page(ar,o)
                deliver.notes()

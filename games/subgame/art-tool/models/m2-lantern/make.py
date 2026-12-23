"""Rebuild the lantern in Blender 5.1 with node blender.mjs make.py.
Optional modes: check (geometry), test uv (poses and packing), proof
(quick unlit previews), page (render the in-game file without rebuilding).
"""
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
sys.dont_write_bytecode=True
import bpy,numpy as np
from rig import action
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    obj=next(o for o in sc.objects if o.type=='MESH')
    action(arm,None,1)
    return arm,obj
def construct(arm,old):
    import form
    form.build()
    bpy.data.meshes.remove(old.data,do_unlink=True)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat,do_unlink=True)
    mesh=bpy.data.meshes.new('cage')
    mesh.from_pydata(form.P,[],[q for _,q,_,_ in form.F])
    mesh.update()
    obj=bpy.data.objects.new('cage',mesh)
    bpy.context.scene.collection.objects.link(obj)
    for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
    for i,w in enumerate(form.W):
        for g,x in w.items():
            if x>.00001:obj.vertex_groups[g].add([i],float(x),'REPLACE')
    from rig import bind
    bind(obj,arm)
    return obj
def main():
    os.makedirs("out",exist_ok=True)
    os.makedirs("tmp",exist_ok=True)
    if 'page' in args:
        import studio
        arm,obj=load('out/m2-lantern.glb')
        studio.page(obj,arm,True)
        return
    import form,verify
    arm,old=load('refs/m2-lantern.glb')
    obj=construct(arm,old)
    assert not verify.contacts(np.array(form.P),True)
    if 'test' in args or not args:verify.test(obj,arm)
    if 'check' in args:return
    import layout,studio
    b=layout.layout();layout.loops(obj,b)
    verify.gaps(obj)
    verify.topology(obj)
    if "uv" in args:return
    img=layout.bake(obj,b)
    studio.material(obj,img)
    if not args or 'export' in args:
        import deliver
        stats=deliver.export(obj,arm)
        arm,obj=load(deliver.dest)
        assert len(obj.data.polygons)==stats[0] and len(bpy.data.actions)==8
        assert not obj.data.color_attributes and not obj.data.shape_keys
        assert len(obj.data.uv_layers)==1 and obj.parent==arm
        assert max(len(v.groups) for v in obj.data.vertices)<=4
        for m in obj.data.materials:
            im=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
            assert tuple(im.size)==(512,512)
        verify.playback(obj,arm)
        studio.page(obj,arm,True)
        deliver.notes(*stats)
        deliver.check()
    else:studio.page(obj,arm,False)
if __name__=='__main__':main()

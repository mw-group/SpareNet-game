import os,sys,bpy
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path[:0]=[base,base+'/refs']
from rig import action,bind
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print("start",args,os.getcwd())
ref='refs/m2-berthe.glb'
dest='out/m2-berthe.glb'
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    body=next(o for o in sc.objects if o.type=='MESH')
    action(arm,None,1)
    return arm,body
if not args:
    args=['final','audit','sheet','game']
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
def build():
    import form,paint,checks,studio
    arm,old=load(ref)
    bpy.data.objects.remove(old,do_unlink=True)
    neck=form.head()
    if 'head' not in args:form.body(neck)
    body=form.create(arm)
    bind(body,arm)
    checks.check(body,form.boxes)
    if "audit" in args or "final" in args:
        import audit
        margin=audit.motion(body,arm,form.boxes)
        audit.plan(body,arm,form.boxes)
        checks.motion_quality(body,arm)
    paint.material(body,paint.bake(body,form.boxes,1 if 'quick' in args else 2))
    if 'final' not in args:studio.proof(body,arm,'head' not in args)
    if 'final' in args:
        import delivery
        numbers=delivery.export(body,arm,ref,dest)
        arm,body=load(dest)
        assert len(arm.data.bones)==18 and len(bpy.data.actions)==3
        assert len(body.data.uv_layers)==1 and not body.data.shape_keys
        assert len(body.data.color_attributes)==0 and body.parent==arm
        assert max(len(v.groups) for v in body.data.vertices)<=4
        assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in body.data.vertices)
        assert tuple(next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE').size)==(1024,1024)
        if 'sheet' in args:
            studio.page(body,arm)
            delivery.notes(numbers,margin)
        if 'game' in args:
            arm,body=load(dest)
            studio.game(body,arm)

build()

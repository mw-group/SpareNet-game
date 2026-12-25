"""Run node blender.mjs make.py for the complete build including proofs.
Input paintings are design.png, portrait.png and coat.png. See prompts.txt.
Hair sculpt reference: hair-study.png. Strand painting is defined in locks.py.
Optional passes include survey, test, near, export, all, head, turn, detail, motion,
sheet, game. The last two use the packaged model.
"""
import os,sys,bpy,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath("refs")]
sys.dont_write_bytecode=True
from rig import action
from inspectglb import read
from preserve import clips
for folder in ("tmp","out"):os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source='refs/m5-jorun.glb'
dest='out/m5-jorun.glb'
def load(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    old=next(o for o in sc.objects if o.type=='MESH')
    action(arm,None,1)
    return arm,old
arm,old=load(source)
if 'survey' in args:
    print('args',args,arm,arm.matrix_world)
    for b in arm.data.bones:print(b.name,np.round(b.head_local,4),np.round(b.tail_local,4))
    print(clips(read(source)[0]))
    for a in bpy.data.actions:
        print(a.name,a.frame_range)
        for k in range(1,int(a.frame_range[1])+1,5):
            action(arm,a.name,k)
            print(k,*[np.round(arm.pose.bones[s].head,3) for s in ['head','handL','handR']])
    sys.exit()
import model as m,paint,bmesh,rig
from collections import Counter
def create():
    bpy.data.objects.remove(old,do_unlink=True)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
    neck=m.head()
    m.body(neck)
    m.prune();m.polish()
    print(len(m.V),len(m.F),Counter(m.T))
    me=bpy.data.meshes.new("body");me.from_pydata((np.array(m.V)*.001).tolist(),[],m.F)
    me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('boundary edges',sum(not e.is_manifold for e in bm.edges))
    bm.normal_update()
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>=.000015 for f in bm.faces)
    bm.to_mesh(me);bm.free()
    me.uv_layers.new()
    tags=me.attributes.new('cloth','INT','FACE')
    tags.data.foreach_set('value',np.array([list(paint.boxes).index(k) for k in m.T],'i'))
    for p in me.polygons:p.use_smooth=True
    me.update()
    ob=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(ob)
    groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
    for i,w in enumerate(m.W):
        for name,amt in w.items():
            if amt>.001:groups[name].add([i],amt,'REPLACE')
    rig.bind(ob,arm)
    tex=paint.bake(me)
    paint.material(ob,tex)
    return ob

ob=create()
hair_indices={i for f,t in zip(m.F,m.T) if t=='hair' or t.startswith('occ') for i in f}
print('Crown width in mm',np.ptp(np.asarray(m.V)[sorted(hair_indices),0]))
import checks
import verify
assert not verify.hits(m.V,True)
checks.check(ob,paint.boxes)
if "test" in args or not args:verify.movement(ob,arm);checks.motion_quality(ob,arm)
if "near" in args or not args:verify.close_test(ob,arm)
checks.charts(ob,paint.boxes);verify.charts(ob)
if "export" in args or not args:
    import package
    package.export(ob,arm,source,dest)
import views
views.preview(ob,arm,args)
if "sheet" in args or not args:
    arm,ob=load(dest)
    import package
    package.delivery(arm,ob,source,dest)
    views.page(ob,arm)
if "game" in args or not args:
    arm,ob=load(dest)
    views.player(ob,arm)

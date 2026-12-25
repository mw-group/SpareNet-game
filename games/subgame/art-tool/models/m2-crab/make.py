"""Rebuild the slate crab with node blender.mjs make.py.
Optional proof and test arguments write extra unlit views to tmp.
"""
import os,sys
import bpy

BASE=os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path[:0]=[BASE,BASE+'/refs']
import atlas,audit,checks,deliver,flex,forms,palette,rig,roof,studio

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['m2-crab']
    rig.action(arm,None,1)
    return arm

def build(args):
    for sub in ['out','tmp']:os.makedirs(sub,exist_ok=True)
    arm=load(deliver.REF)
    for o in list(bpy.data.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    for me in list(bpy.data.meshes):
        if not me.users:bpy.data.meshes.remove(me)
    for material in list(bpy.data.materials):bpy.data.materials.remove(material)
    knot=forms.Model('knot')
    forms.bud(knot)
    flex.relax(knot,arm)
    knot.make(arm)
    shield=forms.Model('shield')
    roof.roof(shield)
    forms.trim(shield)
    shield.make(arm)
    models=[knot,shield]
    charts=knot.charts|shield.charts
    boxes=atlas.pack(charts)
    assert len(charts)==sum(len(m.charts) for m in models)
    for key,(x,y,w,h,rot) in boxes.items():
        for other,(a,b,u,v,flip) in boxes.items():
            if other!=key:assert max(x-a-u,a-x-w,y-b-v,b-y-h)>=8
    for m in models:
        assert audit.basic(m,True)==(1 if m is knot else 4)
        atlas.layout(m,boxes)
        checks.check(m.o,m.charts)
        checks.charts(m.o,m.charts)
    audit.compare(knot,shield)
    audit.moving(arm,knot,shield)
    if 'geom' in args:return
    atlas.bake_model(models,palette.shade,2,87)
    deliver.finalize(knot.o,arm,shield.o)
    # Each contact sheet uses a fresh import of the actual shipped file.
    studio.sheet(deliver.reopen(load),True)
    studio.distance(deliver.reopen(load))
    if 'proof' in args:
        studio.proof(deliver.reopen(load))
        studio.study(deliver.reopen(load))
        studio.detail(deliver.reopen(load))
    if 'test' in args:studio.test(deliver.reopen(load))
    deliver.notes(*deliver.check())

if __name__=='__main__':
    build(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

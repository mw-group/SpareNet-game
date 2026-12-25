"""Rebuild the mailbox crab, from the original armature to the unlit sheet.

    node blender.mjs make.py
    node blender.mjs make.py -- quick    # paint and pose studies in tmp
    node blender.mjs make.py -- geo      # rig and topology only
"""
import os,sys
import bpy
import numpy as np

base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path[:0]=[base,base+'/refs']
import form,skin,atlas,paint,studio,inspectmodel,deliver
import rig,checks
from inspectglb import read
from preserve import clips
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['m3-crab']
    rig.action(arm,None,1)
    return arm,bpy.data.objects['crab'],bpy.data.objects['shield']

def build():
    arm,original,old_lid=load('refs/m3-crab.glb')
    for o in (original,old_lid):
        data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.meshes.remove(data)
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
    crab=form.Cage('crab')
    shield=form.Cage('shield')
    form.carapace(crab)
    form.tuck(crab)
    form.house(crab)
    form.door(shield)
    for cage in (crab,shield):
        form.trim(cage)
        cage.stats()
    form.bow(shield)
    cages=[crab,shield]
    atlas.pack(cages)
    mats=[bpy.data.materials.new(name) for name in ('body','eyes_shine')]
    body=crab.bind(arm,mats)
    lid=shield.bind(arm,mats[:1])
    skin.fit(body,arm)
    skin.wrist(body)
    for c in cages:
        checks.check(c.obj,c.panel)
        checks.charts(c.obj,c.panel)
        inspectmodel.clearance(c)
    inspectmodel.spacing(cages)
    if 'quick' not in args:
        checks.motion_quality(body,arm)
        inspectmodel.check_frames(crab,shield,arm)
    if 'geo' in args:return
    atlas.bake(cages,mats,paint.paint,'quick' in args)
    if 'quick' in args:
        studio.film(arm,body,lid,True)
        return
    rig.export(body,arm,lid,'tmp/export.glb')
    deliver.finish()
    verify()

def verify():
    # The sheet and distance strip use the JPEG and the skin as read from the deliverable.
    arm,body,lid=load('out/m3-crab.glb')
    ranges=clips(read('refs/m3-crab.glb')[0])
    assert set(ranges)=={a.name for a in bpy.data.actions}
    assert len(arm.data.bones)==17
    for a in bpy.data.actions:
        assert np.allclose(np.array(a.frame_range)/24,ranges[a.name])
    for o,mats in [(body,['body','eyes_shine']),(lid,['body'])]:
        assert o.parent==arm
        assert [m.name for m in o.data.materials]==mats
        assert len(o.data.uv_layers)==1 and not o.data.color_attributes and not o.data.shape_keys
        assert all(1<=len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.00001 for v in o.data.vertices)
        image=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(image.size)==(1024,1024)
    print('Verified both skins and all clip ranges after re-import.')
    studio.film(arm,body,lid,False)
    deliver.notes()

if 'verify' in args:verify()
else:build()

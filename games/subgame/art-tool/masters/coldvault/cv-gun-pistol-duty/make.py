"""Run via node blender.mjs make.py [-- shape|maps|proof|publish|reel]."""
import sys,os,bpy,numpy as np
sys.path.insert(0,os.getcwd())
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
import form,studio,motion,pack,verify,folio,spacecheck
def main():
    master=form.build(2)
    if 'master' in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/master-mm.blend'),copy=True)
    vm=form.build(1)
    world=form.build(0)
    for parts in (master,vm,world):verify.geometric(parts)
    for parts,limit in [(vm,22500),(world,7000)]:
        assert sum(len(m.tris) for m in parts)<=limit
        dimensions=np.ptp(np.concatenate([p.verts for p in parts]),axis=0)
        print('overall mm',dimensions,flush=True)
        assert np.allclose(dimensions,[34.4,201.88,142.6],atol=.05)
    if 'shape' in sys.argv:
        verify.movement(vm,motion.frames())
        for m in vm:
            for tag in sorted(set(m.charts)):
                a=m.coords[np.array(m.charts)==tag];u=a[:,1]-a[:,0];v=a[:,2]-a[:,0];d=u[:,0]*v[:,1]-v[:,0]*u[:,1]
                print(tag,np.round(np.ptp(a.reshape(-1,2),0),1),np.round(np.min(abs(d)),6),min(sum(d>0),sum(d<0)))
        return
    import finish
    finish.prepare(master,vm,world)
    if 'layout' in sys.argv:
        for parts in [vm,world]:
            spacecheck.test_islands('',parts)
        return
    if 'proof' not in sys.argv and 'publish' not in sys.argv:
        finish.bake(master,vm)
    if 'maps' in sys.argv:return
    studio.setup(vm,world,None)
    clips=motion.frames()
    if 'publish' not in sys.argv and 'final' not in sys.argv:
        studio.check(vm,'check')
        studio.check(world,'world')
        studio.checkhands(vm,clips['idle'][0])
        studio.shots(vm,[clips[n][i] for n,i in [('idle',10),('aim-idle',0),('reload',19),('look',26)]])
        studio.lighting(True)
        studio.check(vm,'lit')
    if 'proof' in sys.argv:return
    verify.movement(vm,clips)
    files=pack.export(vm,clips),pack.export(world)
    verify.checkfiles(files,[vm,world],clips)
    for file in files:spacecheck.test_islands(file)
    if os.path.exists('out-low/vm-pistol-duty.glb'):
        import inspect_set
        inspect_set.test()
    if 'review' in sys.argv:return
    if 'reel' in sys.argv:
        studio.lighting(False)
        verify.reel(vm,clips)
    folio.sheet(vm,world,clips)
    folio.notes(vm,world,clips)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(files[0]))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    assert set(rig.data.bones.keys())==set(motion.names)
    for act in bpy.data.actions:
        assert abs(act.frame_range[1]-motion.actions[act.name])<.001
    assert len(bpy.data.actions)==11
    print('PASS • Blender 5.1 reimport',len(rig.data.bones),'joints and',len(bpy.data.actions),'clips')
main()

"""Run node blender.mjs make.py for a complete offline rebuild.
Optional stages: proof, bake, preview, gallery, sheet. Use art/ as the fixed paint inputs.
"""
import os,sys,subprocess,shutil
import bpy
sys.path.insert(0,os.getcwd())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
cmd=args[0] if args else 'all'
for path in ['tmp','out']:os.makedirs(path,exist_ok=True)
def host(script):
    # Keep image packing on the host Python with the installed JPEG codec.
    py='/opt/homebrew/bin/python3' if os.path.isfile('/opt/homebrew/bin/python3') else shutil.which('python3')
    env=dict(os.environ,TMPDIR=os.path.abspath('tmp'),PYTHONDONTWRITEBYTECODE='1')
    for k in ('PYTHONHOME','PYTHONPATH'):env.pop(k,None)
    subprocess.run([py,script+'.py'],env=env,check=True)
if cmd in ['all','proof']:
    import machines,form,mesh
    machines.build()
    form.pack()
    mesh.proofs()
if cmd in ['all','bake']:
    for script in ['trim','bake','package','verify']:host(script)
if cmd in ['all','preview','gallery']:
    import studio
    studio.gallery(cmd=='preview',*args[1:])
if cmd in ['all','sheet']:
    host('sheet')
if cmd=='import-test':
    for f in ('w-drill','w-cutter','vm-drill','vm-cutter'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        opts=bpy.ops.import_scene.gltf.get_rna_type().properties.keys()
        options={'bone_shape':False} if 'bone_shape' in opts else {}
        result=bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+f+'.glb'),**options)
        assert result=={'FINISHED'}
        print('Import',f,'objects',[(o.name,o.type) for o in bpy.data.objects], 'actions',[a.name for a in bpy.data.actions])
        if f.startswith('vm'):
            assert len(bpy.data.armatures)==1 and len(bpy.data.armatures[0].bones)==49
            assert len(bpy.data.actions)==6
        assert f in bpy.data.meshes
        for m in [bpy.data.meshes[f]]:
            assert len(m.uv_layers)==1 and len(m.materials)==1
            print('Mesh',m.name,len(m.loop_triangles),'triangles')

"""Run python3 make.py for the complete build, including all renders and measurements.
The Python stage paints the atlas. Blender, run only by the local wrapper, builds
and skins the meshes, packs the GLB, then imports the result in a clean scene.
The sheet rasterizes the four exported meshes in the supplied unlit studio.
"""
import os,sys,subprocess
from pathlib import Path

base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]

def prepare():
    subprocess.run(['python3','-B','paint.py'],check=True)

def build_file():
    from strain import build,relax,loadposes
    from gltf import assemble,save,verify,preview
    from measure import fit,audit
    from vent import finish
    from carry import carry
    models=build()
    if 'verify' in args:
        verify(models)
        return
    keys,M=loadposes(refresh=True)
    if 'inspect' in args:
        finish(models[1])
        from rig import File,weld,np
        result=File('out/sw-coat.glb')
        for i,m in enumerate(models):
            mesh=result.mesh(i)
            idx,_=weld(mesh['POSITION'],mesh['f'])
            assert np.allclose(m.p,mesh['POSITION'][idx]*1e3,atol=.001)
            m.v=mesh['WEIGHTS_0'][idx]
            m.j=mesh['JOINTS_0'][idx]
        audit(models,keys,M)
        carry(models[0],keys,M)
        verify(models)
        return
    for m in models:relax(m,M)
    finish(models[1])
    fit(models)
    assemble(models)
    save(models)
    if 'quick' in args:return
    audit(models,keys,M)
    carry(models[0],keys,M)
    if 'preview' in args:preview(models,keys,M)
    verify(models)

if __name__=='__main__':
    Path('tmp').mkdir(exist_ok=True)
    Path('out').mkdir(exist_ok=True)
    if 'bpy' in sys.modules:
        build_file()
    else:
        if 'verify' not in args:prepare()
        subprocess.run(['node','blender.mjs','make.py',*args],check=True)
        if 'verify' not in args:
            subprocess.run(['python3','-B','show.py','check'],check=True)
            subprocess.run(['python3','-B','show.py'],check=True)
        from review import notes
        notes()

"""Run: node blender.mjs make.py  (optional steps: bake, check, review, sheet, import)"""
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
sys.dont_write_bytecode=True
from acting import dur, bones
from publish import read
import studio,form,atlas,bpy
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src='refs/sw-hookarm.glb'
dst='out/sw-moves-hookarm.glb'
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
sc=studio.init()
g,buf=read(src)
def models():
    meshes=form.build()
    atlas.layout(meshes)
    view=g['bufferViews'][g['images'][0]['bufferView']]
    off=view['byteOffset']
    path=os.path.abspath('tmp/ink.jpg')
    with open(path,'wb') as f:f.write(buf[off:off+view['byteLength']])
    im=bpy.data.images.load(path)
    mat=studio.material(im)
    return meshes,[studio.sculpt(m,mat) for m in meshes],im

if not args or 'bake' in args:
    from bake import bake
    bake(src,dst,models())
    studio.init()
if not args or 'check' in args:
    from audit import check,notes
    notes(*check(src,dst))
if not args or 'review' in args:
    from boards import proofs
    from audit import File
    proofs(models(),'final',File(dst))
    studio.init()
if not args or 'sheet' in args:
    from audit import File
    from boards import plate
    plate(models(),File(dst),3 if 'quick' in args else 18)
if not args or 'import' in args:
    studio.init()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dst),disable_bone_shape=True)
    arm=bpy.data.objects['sw-weigher']
    assert set(arm.data.bones.keys())==set(bones)
    clips={a.name:tuple(round(t,4) for t in a.frame_range) for a in bpy.data.actions}
    print('Round trip',clips)
    assert clips=={n:(0,t) for n,t in dur.items()}
if 'flight' in args:
    from audit import File,flight
    flight(File(dst))
if 'cuff' in args:
    from check import report
    from audit import File
    from acting import skin
    import numpy as np
    data=File(dst)
    fails=[(t,h) for t in np.r_[np.arange(28.5,28.9,.002),np.arange(41,43.5,.025)] if (h:=report(skin(),data('cast',t)))]
    print('extra cuff contacts',len(fails),fails[:3])

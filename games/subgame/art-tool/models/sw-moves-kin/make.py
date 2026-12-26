"""Rebuild with node blender.mjs make.py, or run selected passes after --."""
import os,sys,bpy
sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from verify import read,loadmeshes,Player,embedded
import proof
import choreography as c
import export_moves as ex
import document
import audit
import shots

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
for path in ('tmp','out'):os.makedirs(path,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
g,b=read('refs/sw-kin.glb')
ms=loadmeshes(g,b)
open('tmp/colour.jpg','wb').write(embedded(g,b))
tex=proof.loadimg(bpy.data.images.load(os.path.abspath('tmp/colour.jpg')))
orig=Player(g,b)
c.reset({n:orig.get(n,'idle',0) for n in (3,4,5,6)},ms)
if not args or 'bake' in args:ex.bake()
if not args or 'audit' in args:audit.diagnostics(ms)
if not args or 'notes' in args or 'audit' in args:document.notes(ms)
if not args or any(a in args for a in ('review','strips','proof','sheet')):
    shots.init(ms,tex)
    if 'review' in args:shots.render()
    if 'strips' in args:
        for name in args[args.index('strips')+1:] or c.clips:
            shots.triple(name,sk=name.startswith(('5-','4-')))
    if not args or 'sheet' in args or 'proof' in args:shots.atlas('proof' in args)
if 'overview' in args:
    im=bpy.data.images.load(os.path.abspath('out/sheet.png'))
    assert im.size[0]==1600 and im.size[1]==10888,tuple(im.size)
    im.scale(480,round(im.size[1]*.3))
    im.filepath_raw=os.path.abspath('tmp/overview.png')
    im.file_format='PNG';im.save()
if not args or 'import' in args:document.roundtrip()

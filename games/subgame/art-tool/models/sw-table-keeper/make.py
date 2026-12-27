"""Rebuild all three release files with node blender.mjs make.py.
Optional development passes: proof, detail, verify or sheet.
"""
import os,sys,bpy
sys.path.insert(0,os.getcwd())
from release import bake,verify,readback,notes,pose,geom,path,glb,channels,palette,fk,body,box

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
if 'proof' in args:
    from plates import proof
    proof(geom(pose()))
elif 'detail' in args:
    from plates import detail
    detail({t:geom(pose(t)) for t in (0,45,112)},'detail')
else:
    from sheet import sheet
    if 'sheet' in args:
        tracks=channels(glb(path))
        def sample(t):
            pal=palette(fk(tracks,t))
            return body.deform(pal),box.deform(pal)
        sheet({t:sample(t) for t in range(181)})
    else:
        result=verify(bake())
        readback()
        if 'verify' not in args:sheet(result[0])
        notes(*result)

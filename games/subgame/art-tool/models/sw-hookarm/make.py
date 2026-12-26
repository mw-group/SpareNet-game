"""Rebuild with node blender.mjs make.py from the asset directory.

Optional arguments after make.py
    publish      only export the GLB, save the rig, verify the file
    sheet        only render the sheet (add quick for a low-sample pass)
    proof        render the turntable, value and portrait checks in tmp/
    details      inspect the coif and wrapped boots up close
    moves        render and check the exercise poses and animation samples
    import       inspect the existing GLB with Blender's glTF importer
"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from form import build
from atlas import layout
from check import report
from studio import init, texture, material, sculpt, proof
from publish import publish
from inspect_asset import verify
from plate import plate
from roundtrip import check

def main(args):
    if args==['import']:
        return check()
    os.makedirs('out',exist_ok=True)
    os.makedirs('tmp',exist_ok=True)
    init()
    meshes=build()
    box=layout(meshes)
    assert not report(meshes,detail=True,near=True)
    im=texture(box)
    mat=material(im)
    objs=[sculpt(m,mat) for m in meshes]
    if not args or 'publish' in args:
        publish(objs)
        verify(meshes)
    if not args or 'sheet' in args:
        plate(meshes,objs,im,4 if 'quick' in args else 24)
    elif 'details' in args:
        from review import details
        details(meshes,objs,im)
    elif 'moves' in args:
        from review import motionproof
        motionproof(meshes,objs,im)
    elif 'proof' in args:
        proof(meshes,objs,im)
    if not args or 'publish' in args:
        check()
if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

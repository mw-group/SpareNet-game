"""Rebuild with node blender.mjs make.py from the asset directory.

Optional arguments after make.py
    publish      only export the GLB, save the rig, verify the file
    sheet        only render the sheet (add quick for a low-sample pass)
    proof        render the turntable, value and portrait checks in tmp/
    details      inspect the coif and wrapped boots up close
    closeup      review the edges of the leather, weights and hook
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
from inspect_asset import verify,shells
from pathlib import Path
from plate import plate
from roundtrip import check

def notes(meshes,drift,coverage,masses):
    body,arm=[len(m.faces) for m in meshes]
    pieces=sum(len(shells(m)) for m in meshes)
    Path('out/notes.md').write_text(f"""# The Hook Arm

2.00 m tall. {body+arm:,} triangles total, with {body:,} in `body` and {arm:,} in `arm`. The four chest weights use {', '.join(map(str,masses[:3]))} and {masses[3]} triangles, including caps.

{pieces} connected shells before UV splits. One continuous figure includes the apron, boots and both leather flaps. The other six shells are the four weights, the long sleeve and the joined hook and cord.

One embedded 1024 × 1024 JPEG at quality 98. UV coverage is {coverage:.2f}% with 10 px between charts.

The original `sw-weigher` bind pose, `idle` and `walk` are unchanged. Maximum foot slip measured {drift:.1f} mm at 2.9 m/s. The cast shows 7 m from shoulder to hook eye.

The head tie and knot are painted. At 10 m they disappear, and the bright diagonal fold is the clearest sign of the overlap.
""",encoding='utf-8')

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
        stats=verify(meshes)
    if not args or 'sheet' in args:
        plate(meshes,objs,im,4 if 'quick' in args else 24)
    elif 'details' in args:
        from review import details
        details(meshes,objs,im)
    elif 'closeup' in args:
        from review import closeup
        closeup(meshes,objs,im)
    elif 'moves' in args:
        from review import motionproof
        motionproof(meshes,objs,im)
    elif 'proof' in args:
        proof(meshes,objs,im)
    if not args or 'publish' in args:
        check()
        notes(meshes,*stats)
if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

"""Run python3 -B make.py here. Requires only NumPy, Pillow and the local files.

The unmodified input was copied from out/ to accepted/ before the first pass.
Rebuild from that snapshot so repeated runs never compound JPEG loss.
Use python3 -B make.py --verify to check the existing delivery without writing.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode=True
from exchange import SOURCE,DELIVERY,REFERENCE,replace,verify
from repairs import repaint,measure
from raster import Model
from plates import plate

def validate():
    report=verify()
    scores=measure(Model(DELIVERY))
    assert len(scores)==15 and all(a>b for a,b in scores.values())
    print('SHA-256, excluding the image, in both files',report['hash'])
    return report,scores

def make():
    for name in ['out','tmp']:Path(name).mkdir(exist_ok=True)
    accepted=Model(SOURCE)
    original=Model(REFERENCE)
    painting,region=repaint(accepted,original)
    replace(accepted,painting,region)
    r,scores=validate()
    plate()
    delta=[a-b for a,b in scores.values()]
    Path('out/notes.md').write_text(f"""# One Step Ahead II

3,498 triangles across the body (3,350), sword (104) and case (44). Seven connected shells before UV splits. One unlit 1024 × 1024 JPEG at quality 98.

All 15 repairs have worn grey cloth and short, broken runs of dark thread. Their visible interiors average {min(delta):.0f}–{max(delta):.0f} grey levels lighter than the adjacent fabric on a 0–255 scale. The front and back comparisons use the same lens, a 1.63 m eye height and frame 22 of `talk` in both files.

## Preservation

Only the JPEG at byte range [{r['first']}, {r['last']}) changed. All {r['total']-r['last']+r['first']:,} other bytes match `accepted/sw-ahead2.glb` exactly, including all {r['views']} non-image buffer views, the UVs, skin, rig and five motions. The decoded face, case, tallies and sword match pixel for pixel. The blade retains its accepted edge.

Run `python3 -B make.py --verify` for a direct comparison. Both files have this SHA-256 with the JPEG omitted.

`{r['hash']}`

## Still visible

The hood's front repair nearly merges into the lit fold at 6 m. The seated hem still clips the hip and the bent sleeve pinches.
""")

if __name__=='__main__':
    if '--verify' in sys.argv:validate()
    else:make()

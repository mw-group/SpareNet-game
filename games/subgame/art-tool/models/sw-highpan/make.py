"""Run python3 make.py from this folder. Repaint, render, then verify.

Inputs are snapshots of the supplied GLBs in art/projection, the initial
image-tool iron painting in art/body.jpg and the reference in refs. The
patch operates only on the shared JPEG. No modelling application is used.
"""
from panfile import OUT, patch
from page import compose
from verify import check_all
from bake import STROKES


def build():
    patch()
    compose()
    near,far = check_all()
    a,b = near['underside'],far['underside']
    silver=sum(w>0 for _,_,_,w,_ in STROKES)
    ink=len(STROKES)-silver
    count=near['mesh']['bytes']+far['mesh']['bytes']
    notes = f"""# The High Pan

| File | Triangles | Loose shells | Stroke coverage |
| --- | ---: | ---: | ---: |
| sw-highpan.glb | 420 | 17 | {a['stroke_fraction']:.1%} |
| sw-highpan-far.glb | 118 | 4 | {b['stroke_fraction']:.1%} |

Both files share a 1024 × 1024 JPEG. The {silver} pale and {ink} black brush strokes cover about a quarter of the underside at half opacity or greater. On a 0–255 scale the wash averages {a['wash']:.0f}, the shadow under the lip {a['rim_band']:.0f}, the pale paint {a['silver']:.0f} and the ink {a['ink']:.0f}.

The finest bristle gaps still merge near the far edge at shallow angles.

The comparison crop comes from the 35° view. Both ground views keep 40% contrast. The inside camera is 112 m below the rim so that the opposite edge sits at 25°.

Run `python3 verify.py` to compare against the input files in `art/projection/`. All {count:,} mesh bytes, including the UVs, match. `proof.json` beside the script records the hashes.
"""
    (OUT/'notes.md').write_text(notes,encoding='utf8')


if __name__=='__main__':
    build()

"""Rebuild the texture-only revision with python3 make.py, or audit via --verify.

The previous modelling script is archived in sculpt_reader.py. This build
starts at the accepted file so every original glTF accessor stays intact.
"""
import os
from pathlib import Path
import argparse
import sys
import numpy as np
from PIL import Image

sys.dont_write_bytecode=True
os.chdir(Path(__file__).resolve().parent)
from robe_glb import GLB,ACCEPTED,SOURCE,OUTPUT,check
from keep_jpeg import protected
from catalogue import show

def shells(faces):
    groups=np.arange(faces.max()+1)
    for face in faces:
        a,b,c=groups[face]
        if a!=b: groups[groups==b]=a
        if a!=c: groups[groups==c]=a
    return len(np.unique(groups[faces]))

def audit(digest):
    src=GLB(ACCEPTED)
    dst=GLB(OUTPUT)
    hero=GLB(SOURCE)
    assert src.joints==dst.joints==hero.joints
    assert np.array_equal(dst.ibm,hero.ibm)
    keep=protected(src)
    assert np.array_equal(src.tex[keep],dst.tex[keep])
    print('Same RGB at',np.count_nonzero(keep),'protected pixels including sampling margins')
    assert dst.g['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
    table=[]
    tris=total=charts=0
    footprint=0.
    for m in dst.models:
        f=m['f']
        _,weld=np.unique(m['POSITION'],axis=0,return_inverse=True)
        count=shells(weld.ravel()[f])
        charts+=shells(f)
        total+=count
        tris+=len(f)
        a,b,c=m['TEXCOORD_0'][f].astype(float).transpose(1,0,2)
        x,y=(b-a).T
        u,v=(c-a).T
        footprint+=.5*np.sum(abs(x*v-y*u))
        table.append(f"| {m['name']} | {len(f):,} | {count} |")
    assert (tris,total,charts)==(5612,5,32)
    with Image.open('out/sheet.png') as im:
        assert im.size==(1600,3054)
        im.verify()
    print(*table,sep='\n')
    return f"""# The Reader

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
{chr(10).join(table)}
| **Total** | **{tris:,}** | **{total}** |

One unlit 768 × 768 JPEG, {len(dst.jpg):,} bytes. The {charts} UV islands cover {footprint:.1%} of the atlas. Only the two forearms are separate.

## Preservation check

`python3 make.py --verify` compares the output with `accepted.glb`. All 25 non-image buffer views match byte for byte, including UVs, indices, normals, positions, weights, joint indices and inverse binds. Only the JPEG, padding and packing offsets or lengths changed. Both files have 32 joints and no motion clips.

The {len(src.bin)-(len(src.jpg)+3)//4*4:,} non-image binary bytes in each file have the same SHA-256 digest.

`{digest}`

The face, hair, forearms and hands match exactly across {int(keep.sum()):,} decoded RGB pixels including margins.

## Review

`python3 make.py` rebuilds the repaint and renders the sheet in NumPy. The 5 m views look down 20°. All six poses use the original hero’s motion data.

The rear skirt still flares in profile and stretches sharply during the roll. The unchanged ink cuff keeps its bright side highlight.
"""

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--verify',action='store_true',help='Check the delivered files without rebuilding')
    args=cli.parse_args()
    if args.verify:
        digest=check()
    else:
        from cloth import repaint
        OUTPUT.parent.mkdir(exist_ok=True)
        digest=repaint()
        show(aa=4)
    notes=audit(digest)
    path=Path('out/notes.md')
    if args.verify:
        assert path.read_text()==notes
        print('Checked sheet dimensions, image integrity and audit notes')
    else:
        path.write_text(notes)

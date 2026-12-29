"""Capture comparison results directly from both exported binaries."""
from verify import report
from unchanged import comparebody
import numpy as np, json
from PIL import Image
from pathlib import Path
t,n,m,tf,nf,mf,bones,actions=report()
body,bodyfar=comparebody()
neck=json.load(open('tmp/neckcheck.json'))
master=neck['master']
assert not master['crossings']
samples=json.load(open('tmp/poses.json'))
close=json.load(open('tmp/spacing.json'))
high=len(np.load('tmp/high.npz')['tri'])
assert close['triangles']==t
pages=json.load(open('tmp/pages.json'))
def spacing(mat):
    boxes=[pages['box'][str(i)] for i,row in enumerate(pages['charts']) if row[3]==mat]
    return min(max(x-(a+w),a-(x+l),y-(b+h),b-(y+k)) for i,(x,y,l,k) in enumerate(boxes) for a,b,w,h in boxes[i+1:])
gap=min(spacing(0),spacing(1))
assert gap>=16
def peak(*tags):return max((v[p],k) for k,v in samples['report'].items() for p in tags)
s,sa=peak('strap','web','sideweb')
h,ha=peak('blued','tie','knot','band')
assert Image.open('out/sheet.png').size==(1600,3074)
def table_rows():
    a=list(actions.items())
    for (k,t),(l,u) in zip(a[:len(a)//2],a[len(a)//2:]):
        yield f'| {k} | {t:.4f} | {l} | {u:.4f} |'
rows='\n'.join(table_rows())
text=f"""# Canyon vault detective

| Asset | Triangles | Connected shells | Largest shell | Textures |
| --- | ---: | ---: | ---: | --- |
| Master | {t:,} | {n} | {m:,} triangles | body and head, 4096 × 4096 each |
| Far | {tf:,} | {nf} | {mf:,} triangles | one 1024 × 1024 set |

Each file contains one 1.780 m skinned mesh named `body`. Shell counts include the main surface, with identical positions welded. The ears and knot now share the continuous head and neck surface. The head material accounts for {t-body:,} master triangles and {tf-bodyfar:,} triangles on the far mesh.

Each set embeds quality 95 JPEG base colour, +Y tangent normal and RGB occlusion, roughness and metalness. Master charts have {gap} px minimum clearance. The bake used a {high:,} triangle surface.

## Preservation and fit

`unchanged.py` matched the original body at all triangle corners on both meshes, including positions, normals, UVs, joints and weights. The {body:,} master body triangles and {bodyfar:,} far body triangles are unchanged. The three master body images and the decoded body regions of the three far maps match the originals.

`neckcheck.py` verified coincident positions and equal weights across the collar ({master['seam']} vertices on the master and {neck['far']['seam']} on the far mesh). Across {master['frames']:,} keyed poses, no nonadjacent triangles crossed in the {master['triangles']:,} triangles tested around the throat and jaw. The most compressed triangle retained {master['smallest'][0]:.1%} of its rest area in `{master['smallest'][1]}`.

The largest sampled inward distances were {s:.1f} mm for straps and webbing and {h:.3f} mm for the pale band, both in `{sa}`. The rest check found {close['close']} master triangle centres within 4 mm of another similarly oriented shell. These checks sample the geometry and keyed poses.

## Limitations

Fine wisps are painted into the hairline, so they stay against the skin in profile. The far mesh softens the eyelids. I inspected one frame per action with a temporary rifle attached to `hold.R`. The stock crosses the torso in some non-rifle actions. Neither file includes the rifle.

## Rig comparison

`verify.py` compared the GLBs directly with `refs/cv-moves.glb`. Both matched all {len(bones)} bone names, the node hierarchy, rest transforms and inverse bind matrices. The master matched all {len(actions)} action names, lengths, channel targets, time samples and values exactly. The far file contains zero actions.

Durations in seconds are identical in source and master. The two aim poses have one key each.

| Action | Seconds | Action | Seconds |
| --- | ---: | --- | ---: |
{rows}
"""
Path('out/notes.md').write_text(text)

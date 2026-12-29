"""Capture comparison results directly from both exported binaries."""
from verify import report
import numpy as np, json
from PIL import Image
from pathlib import Path
t,n,m,tf,nf,mf,bones,actions=report()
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
assert Image.open('out/sheet.png').size==(1600,2392)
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

Each GLB has one skinned mesh named `body`, 1.780 m tall. I counted connected components after welding identical positions across UV and material seams. Each count includes the main surface. The separate parts include the knot, ears, collar, webbing, belt cases, watch, laces and eyelets. Each set embeds quality 95 JPEG base colour, tangent normal (+Y) and occlusion / roughness / metallic (RGB). The master UV charts have at least {gap} pixels of separation. The high surface used for baking had {high:,} triangles.

## Fit and limitations

I reviewed one render per action with a temporary rifle on `hold.R`. The GLBs omit the rifle. Its stock crosses the body in some clips meant for other equipment. The hair ends look chunky close up. The watch strap and lace edges lose definition on the far mesh.

Across {samples['frames']:,} keyed poses, the largest estimated inward distance to the torso for a strap or webbing vertex was {s:.1f} mm in `{sa}`. The largest estimate for the other fittings was {h:.3f} mm at the pale band in `{ha}`. The rest-pose check found {close['close']} master triangle centres within 4 mm of a similarly facing triangle on another shell (normal dot product above 0.9). These are sampled checks. They cannot exclude every hidden sliver or contact between samples.

## Rig comparison

`verify.py` compared the GLBs directly with `refs/cv-moves.glb`. Both matched all {len(bones)} bone names, the node hierarchy, rest transforms and inverse bind matrices. The master matched all {len(actions)} action names, lengths, channel targets, time samples and values exactly. The far file contains zero actions.

Durations in seconds are identical in source and master. The two aim poses have one key each.

| Action | Seconds | Action | Seconds |
| --- | ---: | --- | ---: |
{rows}
"""
Path('out/notes.md').write_text(text)

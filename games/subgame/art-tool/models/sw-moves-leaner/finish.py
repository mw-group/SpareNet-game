"""Postflight in standard Python. No Blender process is launched here."""
from verify import *
from localqa import hits
from sheet import sheet
from PIL import Image
from io import BytesIO

def report(results):
    texture=doc['bufferViews'][doc['images'][0]['bufferView']]
    start=texture['byteOffset']
    image=Image.open(BytesIO(buf[start:start+texture['byteLength']]))
    assert image.format=='JPEG' and image.size==(1024,1024)
    count=sum(x['samples'] for x in results.values())
    low=np.min([x['min'] for x in results.values()],axis=0)
    high=np.max([x['max'] for x in results.values()],axis=0)
    lines=[f"""# The Leaner · motion set

{len(m.F):,} triangles · {image.width} × {image.height} JPEG · {shell_count()} connected shell after welding UV splits · 0 loose pieces.

The mesh, normals, UVs, weights, bind matrices and JPEG match the source byte for byte. The node hierarchy, rest transforms and material are unchanged. Only these ten actions ship. Each keys all 25 joints at 30 fps with linear interpolation and a stationary root.

## Playback checks

I sampled the exported skin at every key and every quarter frame ({count:,} poses). Slip is the greatest 3D displacement of any fully foot/toe-weighted vertex from the start of a plant, including game travel. The deliberate rear slide, foot rolls and airborne swings are outside those locks.

| Motion | Seconds | Worst slip, mm | Lowest point, mm | Peak during HIT |
|---|---:|---:|---:|---|"""]
    for n,d in results.items():
        peak=''
        if n in ('lean','press','turn'):
            tm,v=d['peak']
            a,b={'lean':(1.10,2.70),'press':(.70,.90),'turn':(.62,.80)}[n]
            assert a<tm<b
            peak=f"{tm:.3f} s · {v:.2f} m/s"
        lines.append(f"| {n} | {lengths[n]/30:.2f} | {d['slip']:.2f} | {d['floor']:.2f} | {peak} |")
    lines.append(f"""
Peak speed follows the front of the right shoulder for lean and press, and the left fingers for turn. Times are sample midpoints. Lean covers exactly 9 m from 1.05 to 2.70 s (5.455 m/s). Press covers 0.8 m from 0.50 to 0.80 s.

- Knees flexed {low[0]:.1f}°–{high[0]:.1f}° and elbows {low[1]:.1f}°–{high[1]:.1f}°. No bend reversed relative to the keyed IK plane.
- No limb crossed the torso in the triangle tests. These exclude joint folds with rest triangle centres within 115 mm and faces sharing a vertex.
- The five idle-to-idle clips close within 0.001 mm with zero seam speed. Slump matches lean at 1.60 s. Open, killed and rise join within 0.01 mm. Die holds its final pose.

## What still bothers me

The eyes are painted shut. The head movement in notice suggests a glance, but there is no literal blink. The shared finger controls also leave a slight hook to the open hand in turn.

## Rebuild

Run `node blender.mjs make.py` followed by `python3 -B finish.py`. The supplied motion script imports a missing `refs.rig` module. The local `rig.py` supplies its math helpers. The first idle pose comes directly from the reference GLB. Camera strips are in `tmp/<motion>.jpg`, ordered front, right and above the hero.
""")
    Path('out/notes.md').write_text('\n'.join(lines))

def postflight():
    results=check()
    for n,N in lengths.items():
        # Blender BVHs test all actual keys. Test the interpolated triangles as well.
        assert not json.loads(Path('tmp/'+n+'.json').read_text()),n
        for t in np.arange(.25,N,.25):
            if t in m.T[n]:continue
            overlap=hits(m.pose(n,t)*[-1,-1,1])
            assert not overlap,(n,t,overlap)
        print(n,'intersection test passed',flush=True)
    from look import strips
    strips()
    sheet()
    report(results)
    with Image.open('out/sheet.png') as im:
        assert im.width==1600
        im.verify()
if __name__=='__main__':postflight()

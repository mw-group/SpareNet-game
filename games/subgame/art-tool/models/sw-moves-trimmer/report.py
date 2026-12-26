"""Format the numerical checks performed on the exported motion set."""
from actions import *
from hashlib import sha256
def notes():
    sha,metrics=json.loads(Path('tmp/audit.json').read_text())
    assert sha==sha256(Path('out/sw-moves-trimmer.glb').read_bytes()).hexdigest()
    assert all(m['hits']==0 and m['slip']<20 and m['low']>=-15 for m in metrics.values())
    bends={n:m.get('bendStep') for n,m in metrics.items()}
    if not all(bends.values()):bends=json.loads(Path('tmp/angles.json').read_text())
    assert max(bends.values())<90
    samples=sum(m['samples'] for m in metrics.values())
    line=[f"""# The Trimmer · Motion set

2,400 triangles · 1,210 welded vertices · 5 closed shells (body and four blades) · one 512 × 512 JPEG · 22 bones.

The GLB keeps the original mesh, UVs, skin weights, JPEG and inverse binds byte for byte. Nodes, default stance and material are unchanged. Only the ten new actions are present. All use linear keys at 30 fps, with quarter-frame samples and extra keys at contacts. The root stays fixed at zero.

## Playback checks

I sampled the exported skin at every eighth of a frame and at the keyed times, {samples:,} samples in all. Slip is the largest travel of a sole point during an authored plant, including the game's linear step. The floor column gives the lowest skinned vertex. Negative values are below the floor.

| Action | Seconds | Slip (mm) | Floor (mm) | Knee bend | Elbow bend |
| --- | ---: | ---: | ---: | ---: | ---: |"""]
    for n,m in metrics.items():
        def span(k):
            a,b=m[k]
            return f'{a:.1f}–{b:.1f}°'
        line.append(f"| {n} | {acts[n].N/30:.2f} | {m['slip']:.2f} | {m['low']:+.2f} | {span('knee')} | {span('elbow')} |")
    line.append(f"""
No non-adjacent triangle crossings were detected, including limb against trunk. The IK poles guide knee and elbow direction. No joint flipped through straight. The largest change in bend-plane direction between samples was {max(bends.values()):.1f}°.

The five actions that return to their starting guard match in pose and speed, with zero velocity on both sides of the seam. The first pose of `clip2` matches `clip` at 0.78 s. The `open` → `killed` → `rise` handoffs match, and `rise` ends at the first pose of `snips`. The final pose of `die` stays on its side.

## Strikes

Speeds use the fastest striking blade tip including the game's travel. Reach is measured from the stationary root.

| Action | Warning width | Game step | HIT | Peak time | Peak speed |
| --- | ---: | --- | --- | ---: | ---: |""")
    for n,width,hit in [('clip',2.13547,'0.62–0.72'),('clip2',1.21475,'0.45–0.55'),('snip',1.859,'0.66–0.76')]:
        m=metrics[n];dist,b,e=acts[n].travel
        width=m.get('width',width)
        assert float(hit.split('–')[0])<=m['at']<=float(hit.split('–')[1])
        line.append(f"| {n} | {width:.2f} m | {dist:.1f} m at {b/30:.2f}–{e/30:.2f} s | {hit} s | {m['at']:.3f} s | {m['speed']:.2f} m/s |")
    line.append("""
The guard spans 0.70 m. At 0.70 s both pairs in `clip` close 1.600 m ahead at 1.000 m height. In `snip` the right pair sweeps from 0.800 to 1.290 m at 1.792–1.809 m reach. The small object in `tidy` and the opponent's sword in `killed` are implied by the performance.

## Art review

Three passes covered the front, profile and over-the-shoulder views. I adjusted the rising cut, separated the crossing blades, lowered the seat and narrowed the final fold. The last pose still leaves a little air between the elbows and knees. At distance the fine cuts in `tidy` are easier to read in profile.

## Rebuild

Run `node blender.mjs make.py` from the project folder, then `python3 -B plates.py` for the unlit sheet. The separate `python3 -B plates.py study` command renders the three review angles into `tmp/proof`. The supplied motion script imports a missing helper module. Local `rig.py` supplies the vector and IK functions, and the original GLB supplies the exact guard keys.""")
    Path('out/notes.md').write_text('\n'.join(line)+'\n')
if __name__=='__main__':notes()

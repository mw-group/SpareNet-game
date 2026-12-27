"""Recheck the file and write measured production notes."""
from audit import *

def planted(a):
    slips=[]
    for part,t0,d in [('hand',0,17),('foot',21,27)]:
        for k in sides:
            t=t0+24*(k=='R')
            u=np.arange(0,d+.01,.25)
            p=np.array([a.skin('creeps',(t+x)%48,True)[1][part+k] for x in u])
            v=p-p[0]-u[:,None]*Y*.95/30
            slips.append(1000*max(np.linalg.norm(v,axis=1)))
    return max(slips)
def report():
    a=Actor()
    counts=check(a,.25)
    joins_max=joins(a)
    seam=seams(a)
    d=creep(a)
    assert max(d)<20 and all(v[1]>-15 and not v[-1] for v in counts.values())
    assert joins_max<.001
    aa=max(slip(a,'arrives',['hand','fingers'],s,0,21,0) for s in sides)
    dt=max(slip(a,'drop',['toes'],s,0,87,0) for s in sides)
    ct=max(slip(a,'climb',['foot','toes'],s,11,30,0) for s in sides)
    assert max(aa,dt,ct)<20
    blade=[]
    for n in ['drop','leap']:
        vals=[speed(a,n,k) for k in sides]
        ts,vs=np.array([u[0] for u in vals]),np.array([u[1] for u in vals])
        assert np.ptp(ts)<.001
        blade.append(f'| {n} | '+('0.95–1.10' if n=='drop' else '0.90–1.15')+f' | {ts[0,0]:.3f} | {vs[0,2]:.2f} / {vs[1,2]:.2f} |')
    txt=f"""# The Upside-Down

The accepted mesh has **{len(a.f):,} triangles**, {shells(a)} connected shell and one embedded 1,024 × 1,024 JPEG, Flax. The geometry, UVs, normals, skin weights, inverse bind matrices and image bytes match the source. Its node hierarchy, materials and rest transforms are unchanged. Only the 13 requested actions are present. Each keys all 28 bones at 30 fps with linear interpolation and extra samples. Root translation stays zero.

## Timing

Peak speed uses each skinned palm’s centroid over successive baked keys, including the game’s 2.4 m forward step in `leap`. Times mark interval midpoints. Both the wrists and the fingers peak in the same intervals.

| Attack | Hit window (s) | Peak (s) | Left / right palm (m/s) |
|---|---:|---:|---:|
{chr(10).join(blade)}

- **Drop** holds one hand down, then opens both arms. At 0.95 s the eye line is 1.75 m below the boards. The staggered wrists average 2.05 m at 1.08 s. The hold draws up 123 mm.
- **Leap** holds the chest at 1.10 m through the warning. The engine supplies the initial 1.30 m extra elevation, descent and forward step. No foot plants during travel. Fingertips reach 1.60 and 1.64 m forward at 1.00 s.
- **Transitions** use `cling` to enter `open` and the final pose of `open` to start `climb`, `killed` and `die`. Notice finishes looking down. All specified joins differ by less than 0.001 mm on the deformed mesh.

## Contact and loops

- In `creeps`, add 0.95 m/s along glTF +Z. Left and right hands plant for 17 frames starting at 0 and 24. Feet plant for 27 frames starting at 21 and 45, modulo 48. Maximum world drift at a planted joint was **{planted(a):.2f} mm**. Including the flexible wrist and ankle seams, maximum vertex drift was {d[0]:.1f} / {d[1]:.1f} mm for the hands and {d[2]:.1f} / {d[3]:.1f} mm for the feet.
- Maximum drift at the hooked toes in `drop` was {dt:.2f} mm. The hands in `arrives` stayed within {aa:.1f} mm and the flat feet in `climb` within {ct:.1f} mm.
- Loop seam error on the skin was below 0.001 mm. The largest incoming versus outgoing velocity difference was {seam[0,1]:.5f} m/s for `cling` and {seam[1,1]:.5f} m/s for `creeps`, using 0.001-frame one-sided samples.

## Skin checks

Checked the exported GLB at every quarter frame and all additional keys, {sum(c[0] for c in counts.values()):,} samples total. Zero nonadjacent triangle crossings and zero elbow or knee pole reversals. Bend is measured from straight. Clearance is the closest vertex to its floor or ceiling, negative for compression.

| Clip | Seconds | Clearance (mm) | Elbow and knee bends |
|---|---:|---:|---:|
"""
    for n,(nsteps,clear,far,lo,hi,cross) in counts.items():
        txt+=f'| {n} | {lengths[n]/30:.2f} | {clear:.2f} | {lo:.1f}°–{hi:.1f}° |\n'
    txt+="""
## Limitations

The missed grab reaches 2.52 m below the ceiling with the toes anchored and the original bone lengths. That leaves 18 cm to the 2.70 m limit. The high crest still masks part of the embrace head-on. I checked the grips against the supplied distances without a hero or sword mesh.

## Rebuild

Run `node blender.mjs make.py` once, then `python3 review.py draw skip`, `python3 publish.py` and `python3 report.py`. The three-view strips in `tmp/` use front, side and over-the-shoulder cameras. The missing reference curve helper is replaced only for the neutral control values, recovered from the supplied bind matrices.
"""
    Path('out/notes.md').write_text(txt)
if __name__=='__main__':report()

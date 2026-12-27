def notes(gl,rows,report,num):
    iron,scale=list(gl.clips)
    nonhand={k for info in report.values() for k in info['contacts'] if k!='joined fists'}
    assert not nonhand,nonhand
    with open('out/notes.md','w') as dest:
        dest.write(f"""# Own Street

{len(gl.meshes['body']['F']):,} triangles · {num} connected shell · 0 loose pieces · one 1024 × 1024 JPEG. The mesh, UVs, weights, texture and original inverse binds match `sw-body.glb` byte for byte. The four unweighted cloth joints use the rest transforms from `sw-moves-sword.glb`. Only the two attacks and the mannequin are in the GLB.

## Baked motion checks

| Clip | Keys per channel | Slip mm | Body min Z mm | Weapon min Z mm | Knee ° | Elbow ° | Max °/frame | Outside hit °/frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{rows[0][0]}
{rows[1][0]}

Both clips use linear keys on all 32 bones at 30 fps with subframes. Checks cover all keys and their midpoints, including every 30 Hz frame ({rows[0][1]} and {rows[1][1]} poses). Turns use sliding 1/30 s windows. Positive bends indicate the intended direction. Root displacement is zero. Both ends match frame zero of `ready` on the original bones and the sword heavy’s starting pose on cloth. Neither clip loops.

Slip tracks planted sole vertices, or the contacting toe during heel roll, after adding the game's uniform step. Reach is measured forward from the starting root. The upper body holds in character space while the legs compensate for travel. Blender mesh tests found no weapon crossings outside the gripping hand and no cloth centreline crossings. The closed hands meet during the press.

- **Iron · 1.28 s** — 1.00 m step at 0.26–0.58 s. Hold at 0.30–0.42 s. The level sole drops from 1.90 to 0.70 m at 1.60 m reach over 0.56–0.68 s. Peak speed at {rows[0][2]:.3f} s. Point drift stays below {rows[0][3]+.01:.2f} mm through the lean to 0.90 s.
- **Scale · 1.20 s** — 0.50 m step at 0.24–0.54 s. Hold at 0.34–0.44 s. Peak sweep at {rows[1][2]:.3f} s inside the 0.52–0.62 s hit. At 0.57 s the rim reaches 2.40 m at about 1.30 m height. The beam levels from 0.86 to 0.957 s.

## Review

The scale’s two supplied shapes give the pan a visible jump at the mesh changes. The sheet uses `swung` from 0.48 through 0.70 s and `still` otherwise. The path plot breaks at those switches. From directly behind, the torso hides the iron during the lean, so the rear strips look slightly over the right shoulder.

Rebuild with `node blender.mjs make.py`. The larger multiview strips, game view and Blender actions are in `tmp/`.
""")

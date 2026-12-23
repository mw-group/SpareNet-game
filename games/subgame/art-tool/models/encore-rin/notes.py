# Measure the deliverable, including any triangulation performed on export.
env={'__name__':'asset_check'}
exec(compile(open('verify.py').read(),'verify.py','exec'),env)
count,shells=env['inspect_asset']()
with open('out/notes.md','w') as report:
    report.write(f"""# Encore · Rin

- {count:,} triangles in one skinned mesh
- {shells} connected shell after welding the UV and material splits
- One embedded 1024 × 1024 JPEG shared by `body` and `light_shine`
- 28 joints, 1.72 m tall, one two-second `idle` loop

The jacket fronts and bob are joined to the main surface. Their bones give them a small swing. The fingers share one curl per hand. I would like a softer transition at the hip crease in the high knee and a rounder silhouette on the crescent earpiece.

Rebuild with `node blender.mjs make.py` from the project folder. The sheet shows the relaxed idle above the nine pose tests. Only the idle is in the GLB.
""")

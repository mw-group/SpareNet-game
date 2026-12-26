from pathlib import Path
def notes(models):
 counts=[]
 for m in models:
  adj={i:set() for i in range(len(m.V))}
  for f in m.F:
   for i in f:adj[i].update(f)
  pool=set(adj);count=0
  while pool:
   count+=1;queue=[pool.pop()]
   for i in queue:
    for j in adj[i]:
     if j in pool:pool.remove(j);queue.append(j)
  counts.append(count)
 total=sum(len(m.F) for m in models)
 text=f"""# The Grinder

{total:,} triangles, {sum(counts)} connected shells before UV splits. One monochrome 1024 × 1024 JPEG, quality 98, with 10 px between packed charts.

| Mesh | Triangles | Shells |
| --- | ---: | ---: |
"""
 for m,n in zip(models,counts):text+=f"| {m.name} | {len(m.F):,} | {n} |\n"
 text+="""
The seated figure, fingers, shawl knot and hair share one surface. The block is the other body shell. The dress covers both feet.

Play **stay** for the working pose. The game controls **box** visibility. The sheet shows it during **gives** from frame 15 through 67, with the offer held from 36 through 60. The knife lies across the open right palm in **talk2**.

The wrist still narrows a little during the offer. The rear folds look more regular than I wanted, and the fixed lids limit the last glance. I used head angle and breath for speech on the shared rig.

Rebuild with `node blender.mjs make.py` from the project folder. The three source paintings and their prompts sit alongside the scripts.
"""
 Path('out/notes.md').write_text(text)

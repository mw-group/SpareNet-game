"""Write inspection results from the imported meshes and the GLB render tests."""
from check import *
def notes():
    info=json.loads(Path('tmp/verified.json').read_text())
    assert len(info)==10
    rows=[]
    for k in names:
        assert audit(k)==audit(k+'-far')
        a,b=info[k],info[k+'-far']
        assert a['sha256']==b['sha256']==sha
        assert a['shells']==b['shells']==1
        scores,means=metrics(k)
        rows.append(f"| {k} | {a['triangles']} / {b['triangles']} | {a['shells']} / {b['shells']} | {means[0]:.1f} / {means[1]:.1f} | {scores.min():.1f}–{scores.max():.1f}% |")
    content="""# The Chain · II

Counts and mean RGB values (0–255) are near / far. Overlap is the intersection over union of occupied pixels, including the gaps, across six orthographic views.

| Part | Triangles | Shells | Mean RGB | Overlap |
| --- | ---: | ---: | ---: | ---: |
"""+'\n'.join(rows)+f"""

All ten files use one 1024 × 1024 JPEG. Each embedded image was extracted and compared byte for byte with `refs/chainset.jpg`. The SHA-256 for the source and every copy is `{sha}`.

Blender reimport found one connected surface per file. Only the two stringer sockets at each landing are open. Their near and far edges coincide. The landing dimensions were inferred from the accepted sheet because no first-set mesh was supplied.

**Remaining issues**  
The 85% minimum is missed. At 45 m the stair switch is visible against sky. The far decks close the tread gaps, the rail ends taper, the chair straps merge, the wrist loops lose their holes and the curls flatten. Some brush marks on the far decks read larger. I would keep the near parts longer in exposed views.

Rebuild with `node blender.mjs make.py`. The unlit sheet is rasterized from the finished GLBs. The 45 m comparison is in `tmp/45m.png`.
"""
    Path('out/notes.md').write_text(content)

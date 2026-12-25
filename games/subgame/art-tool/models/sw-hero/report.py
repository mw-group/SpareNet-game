counts=[(m.label,len(m.f),len(m.shells)) for m in models.values()]
with open('out/notes.md','w') as file:
    file.write("""# SW hero

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
""")
    for k,n,s in counts:file.write(f"| {k} | {n:,} | {s} |\n")
    file.write(f"| **sw-hero.glb** | **{sum(n for k,n,s in counts):,}** | **{sum(s for k,n,s in counts)}** |\n")
    file.write("""| sw-lid.glb | 396 | 3 |
| sw-sword.glb | 236 | 1 |

Each file has one embedded unlit JPEG. The hero uses 1024 × 1024, the lid 512 × 512 and the separate sword 256 × 256. The tunic, sleeves, mantle and hood form one continuous surface. The knot and both tails form a single piece.

The hero keeps the six source clips. I also checked roll, light3, heavy, guard, run, die and rest from the separate motion library. The turnaround uses a relaxed display pose. The three small back views are from 5 m.

## Remaining issues

The hood and plate can catch the hair in a high swing. The mantle can touch a bent forearm or the blade, and cloth still overlaps the legs in the tight tuck and kneeling pose. The plate can flex as the character falls.

Rebuild with `node blender.mjs make.py`. The two PNG studies and the reference files supply the source art and motion data.
""")

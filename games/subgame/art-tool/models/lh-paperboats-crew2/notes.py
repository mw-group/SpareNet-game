from pathlib import Path
def seconds(t):
    return f'{t[0]:.4f}–{t[1]:.4f}'
def listed(items):
    return ', '.join(f'`{n}`' for n in items)
lines=[
    '# Paperboats · Bumblebee · Crew 2','',
    f"{final['tri']:,} triangles in {shells} closed shell, including both oars. One embedded 1024 × 1024 JPEG supplies the unlit base colour. The UVs cover {hit.mean():.1%} of the atlas with a minimum gap of {minspace:.0f} pixels.",
    '',
    'The grip, finger creases and wing veins are painted. Close up, the forelock still looks angular in profile and the far hand can disappear behind the head.',
    '',
    '## GLB comparison','',
    f"Both files contain mesh {listed(final['meshes'])} and material {listed(final['materials'])}. Both measure {final['ye']-final['ys']:.6f} m high in the bind pose, including the blades below the origin.",
    '',
    f"All eight bones match in name, hierarchy, rest transform and inverse bind matrix. Both files use {listed(final['bones'])}.",
    '',
    'All nine sampled actions match, including every channel, timestamp and sample value. The table shows the earliest and latest keys and their difference in seconds.',
    '',
    '| Action | Source range | Export range | Source length | Export length |',
    '|---|---:|---:|---:|---:|',
]
for name,t in original['times'].items():
    q=final['times'][name]
    lines.append(f'| {name} | {seconds(t)} | {seconds(q)} | {t[2]:.4f} | {q[2]:.4f} |')
lines+=['','The mesh uses up to two weights per vertex. A triangle intersection check found no crossings between nonadjacent faces in the bind pose, at the original keys or at 48 Hz between them.','']
Path('out/notes.md').write_text('\n'.join(lines))

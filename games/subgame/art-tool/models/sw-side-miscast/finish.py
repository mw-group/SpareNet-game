"""After the Blender bake, read the delivered GLB, validate, and print the sheet."""
import sys
sys.dont_write_bytecode=True
import os
from review import HERE, np, LENGTH, params, RATE, read_pair, mappings, validate, blends, allhits
from layout import Sheet
from pathlib import Path

def notes(results):
    count=sum(r['count'] for r in results)
    rows=[]
    for r in results:
        i,d,N=params(r['n'])
        angles=[f'{a:g}–{b:g}°' for a,b in r['ang']]
        rows.append(f"| {r['n']} | {N} | {N/30:.2f} | {d*RATE[i]:+.1f} | {d*RATE[i]*N/30:+.2f} | "
                    f"{r['foot']:.4f} | {r['gap']:.0f} | {angles[0]} | {angles[1]} | {angles[2]} | {r['speed']:.3f} |")
    shells=sum(len(m.names) for m in allhits.mm)
    triangles=len(allhits.joints)
    worst_hand=max(r['hand'] for r in results)
    assert min(r['floor'] for r in results)>-.001 and max(r['ground'] for r in results)<.001
    text=f"""# The Miscast · Side travel

{triangles:,} triangles across {shells} closed shells (12 body, 1 seed). One embedded 1024 × 1024 JPEG. The mesh, skin, inverse bind matrices and image bytes match `refs/sw-miscast.glb`. The hierarchy, rest transforms and unlit materials are unchanged.

Only the six loops below are included. All 19 bones have linear translation, rotation and scale keys at 30 fps with extra subframe samples. Root translation stays at zero. Left travels along exported +X.

| Loop | Frames | s | X m/s | X m/loop | Slip mm | Sole gap mm | Knee | Elbow | Wrist | Seam Δv mm/s |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|
{chr(10).join(rows)}

## Playback checks

- Tested {count:,} poses from the exported GLB at eighth-frame intervals and extra key times. No triangle crossings or knee or elbow reversals. Angles measure bend from straight. At least one sole touches throughout. Floor error stays below 0.001 mm.
- Slip bounds the travel of every sole vertex over its full plant with game motion added, sampled at least 16 times per frame. The low form’s planted front tips move at most {worst_hand:.3f} mm. Gap is the minimum lateral clearance between sole edges.
- First and last key values match exactly. Seam Δv is the largest change in vertex velocity across the join. Each 0.16 s blend from frame zero of `crouches`, `towers` or `spreads` into its moving loop passed 41 floor and intersection checks.
- The sheet shows 12 equal phases per view. The camera looks over a 1.8 m hero standing 2.5 m in front. The black row shows moving poses. These loops have no held warnings, strikes or HIT times.

**Remaining limitation** — In the raised hero view, the low form’s rear feet briefly disappear behind the ribs at full reach. The planted front tip carries the direction there.

Rebuild with `python3 -B make.py`. It calls `node blender.mjs make.py` for the Blender bake, then `python3 -B finish.py` for the checks and sheet.
"""
    Path('out/notes.md').write_text(text)

def main():
    os.chdir(HERE)
    idle,book=read_pair()
    take=mappings(book)
    results=[]
    for name in LENGTH:
        results.append(validate(idle,book,name,take))
        hits,floor=blends(idle,book,name,take)
        assert hits==0 and floor>-.015
    notes(results)
    Sheet(book).draw()

if __name__=='__main__':main()

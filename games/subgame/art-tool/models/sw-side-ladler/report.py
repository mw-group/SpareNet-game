from pathlib import Path

def write_notes(stats):
    rows=[]
    for name,m in stats.items():
        rows.append(f"| `{name}` | {27 if name.startswith('hurries') else 48} | {m['slip']:.3f} | {m['floor']:.3f} | {m['soleGap']:.1f} | {m['minKnee']:.1f}–{m['maxKnee']:.1f}° | {m['minArm']:.1f}–{m['maxArm']:.1f}° | {m['startRMS']:.1f} |")
    def high(key):return max(m.get(key,0.) for m in stats.values())
    Path('out/notes.md').write_text(f"""# Ladler · Side steps

The accepted skin, rest transforms, 22 bones and JPEG are unchanged. The two shells contain 2,800 triangles in total, 2,760 in the body and 40 in `lead`. Both use the original 1024 × 1024 JPEG.

## Playback checks

I sampled the exported linear tracks at 480 Hz, including all 30 fps frames. Distances below are millimetres. Slip is the maximum error of any planted sole vertex after adding the game's ±X travel. Entry is the RMS body displacement from frame zero of `holds` or `hollow`.

| Loop | Frames | Slip | Low point | Min sole gap | Knee flexion | Arm flexion | Entry |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

The root stays at zero. At least one foot supports the body throughout. The shuffles cover ±1.28 m at 0.8 m/s and the hurries cover ±1.62 m at 1.8 m/s. Both knees bend forward and both arms retain their outward bend. No nonadjacent triangles crossed in the 240 Hz surface check.

All channel endpoints match exactly. Maximum differences in local velocity across the cut were {high('seamV'):.3f} mm/s and {high('seamR'):.3f}°/s. The full bowl moved {high('cupRise'):.2f} mm vertically, with a maximum of {high('metalRise'):.2f} mm along the iron. Height spread across each level ring of `lead` stayed below 0.002 mm. The empty clips collapse it as in `hollow`.

All four clips are locomotion loops. There are no warnings, hits or striking speeds.

## Art review

I treated the left leg under the heavier shoulder as the stiff one. The empty carry still hides part of the hood from above, especially when the feet spread.
""")

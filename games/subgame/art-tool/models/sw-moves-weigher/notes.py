"""Write out/notes.md after make.py and audit.py."""
from stage import *
import json
a=Asset('out/sw-moves-weigher.glb')
data=json.load(open('tmp/audit.json'));stats=data['stats']
contacts=json.load(open('tmp/bvh.json'))
assert len(contacts)==13 and not any(contacts.values())
assert max(x['slip'] for x in stats.values())<20 and min(x['floor'] for x in stats.values())>=-15
assert min(min(x['kmin'],x['emin']) for x in stats.values())>0
samples=sum(len(ts) for ts,_ in a.clips.values())
def sample(n,t,b,local):
    return a.palette(n,t)[a.names.index(b)]@np.r_[bones[b][1]+local,1.]
def dish(n,t):return sample(n,t,'dish',-.831*Z)
def footmark(n,t):return sample(n,t,'footR',v(.019,.07,-.091))
def span(k):
    return '%.1f° to %.1f°'%(min(x[k+'min'] for x in stats.values()),max(x[k+'max'] for x in stats.values()))
def at(n,t,b):return a.palette(n,t)[a.names.index(b),:,:3]
def inclination(n,t):
    return degrees(asin((at(n,t,'beam')@spar@Y)[2]))
def hips(n):
    dx=np.stack([at(n,t,'hips')@X for t in np.arange(0,lengths[n]+.1,.5)])
    return np.degrees(np.unwrap(np.arctan2(-dx[:,1],dx[:,0])))
rows=[]
for n,s in stats.items():
    hit='—' if 'time' not in s else '%.4f s · %.2f m/s'%(s['time'],s['speed'])
    rows.append('| %s | %.2f | %.3f | %.3f | %s |'%(n,lengths[n]/30,s['slip'],s['floor'],hit))
text=f"""# The Morning Weigher

13 new actions at 30 fps. The original meshes, skin, node transforms, inverse bind matrices, material and JPEG are unchanged. The two earlier clips are excluded.

- 3,200 triangles across the figure (2,788) and beam assembly (412).
- One unlit 1024 × 1024 JPEG. 13 connected shells after welding UV seams, seven on the figure and six in the beam assembly.
- All 28 joints keyed in each action with linear interpolation. Root translation is zero throughout.

## Playback checks

I sampled the exported GLB {data['total']:,} times, including every frame, quarter frames and the denser keys around the blows. Slip is the greatest displacement of a planted sole from its contact pose, including the toe pivot in round. I added 0.50 m of uniform forward travel from 0.60 to 0.90 s in dip. Floor is the lowest skinned vertex.

| Action | Seconds | Slip (mm) | Floor (mm) | Peak strike time · speed |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

Strike speed uses the incoming distance per sample at the bottom centre of the pan or weight, or the centre of the right sole. All four peaks occur inside the hit windows.

- At 0.90 s the pan lands {dish('dip',27)[1]:.3f} m forward in dip, the weight lands {-sample('tail',27,'poise',-.485*Z)[1]:.3f} m behind in tail, and the pan crosses centre {dish('round',27)[1]:.3f} m ahead in round. Distances are relative to the moving figure.
- Kick reaches {footmark('kick',20)[1]:.3f} m forward at {footmark('kick',20)[2]:.3f} m high. The hip turn in round totals {abs(hips('round')[-1]-hips('round')[0]):.3f}° left.
- At 0.70 s the pan is {dish('weigh',21)[1]:.3f} m ahead and {dish('weigh',21)[2]:.3f} m clear in weigh. In bend it rests {dish('bend',21)[1]:.3f} m ahead. Maximum swing from vertical across the set is {max(x['swing'] for x in stats.values()):.2f}°.
- Signed flexion stayed positive. Knee flexion ranged from {span('k')} and elbow flexion from {span('e')}. Blender triangle tests found no limb crossing the trunk at {samples:,} baked poses, excluding triangles that share a vertex.
- Return poses and open → killed → rise match within {data['match']:.5f} mm. Both ends ease to rest. Motion across either end interval is below 0.001 mm.
- Three review passes covered front, profile, the view above a 1.8 m traveller standing 2.5 m ahead and the warnings in black at 6 m.

## Limits

The fixed face has no eyelid control, so the bowed head carries the half-shut expression. The five back pans settle in three rigged groups. Some cloth folds pinch around the high knee and elbows, and the hook grazes a suspension cord in bend. The sword thrust is acted by the weigher only.

## Rebuild

Run `node blender.mjs make.py render`, then `python3 audit.py`, `python3 notes.py` and `python3 sheet.py`. For the three camera strips run `python3 proof.py review pass3 final`.
"""
open('out/notes.md','w').write(text)

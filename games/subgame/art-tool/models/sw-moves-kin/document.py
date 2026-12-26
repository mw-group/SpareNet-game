"""Report the checks on the shipped bytes, including the game-side placement curves."""
from export_moves import *
def roundtrip():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    result=bpy.ops.import_scene.gltf(filepath=os.path.abspath(PATH))
    assert 'FINISHED' in result
    arms=[ob for ob in bpy.data.objects if ob.type=='ARMATURE']
    assert len(arms)==1 and set(arms[0].data.bones.keys())==set(bones)
    actions={a.name:float(a.frame_range[1]-a.frame_range[0]) for a in bpy.data.actions}
    print('Round trip',len(actions),len(arms[0].data.bones),len(bpy.data.meshes),flush=True)
    assert len(actions)==len(c.clips) and set(actions)==set(c.clips),actions
    for name,L in c.clips.items():assert abs(actions[name]-30*L)<.001,(name,L,actions[name])
def notes(ms):
    r=json.load(open('tmp/checks.json'))
    assert list(r)==list(c.clips)
    def worst(key):return max(p[key] for p in r.values() if key in p)
    def least(key):return min(p[key] for p in r.values() if key in p)
    def bend(i):
        return '%.1f° to %.1f°'%(min(p['bend'][i][0] for p in r.values()),max(p['bend'][i][1] for p in r.values()))
    def reach(i):return max(p['stretch'][i][0] for p in r.values())
    counts={m.name:len(m.f) for m in ms}
    total=sum(counts.values())
    active=counts['body']+max(counts['head'+a] for a in 'ABC')+counts['skirt']+counts['knotR']*2
    # Weld on position only to count physical shells across export UV splits.
    shells=0
    for m in ms:
        _,inv=np.unique(np.array(m.v),axis=0,return_inverse=True)
        inv=inv.ravel()
        link={i:set() for i in inv}
        for ids in inv[m.f]:
            for a in ids:link[a].update(ids)
        while link:
            stack=[next(iter(link))];shells+=1
            while stack:
                j=stack.pop()
                if j in link:stack.extend(link.pop(j))
    text=f"""# The Household · Second shape

**62 new clips** at 30 fps, baked from the two-link IK rig with linear keys and extra samples through contact. Root stays at zero. The reference nodes, meshes, skin, inverse binds, material and embedded 512 × 512 JPEG are unchanged. The original idle and walk clips remain in `refs/sw-kin.glb`.

{total:,} triangles across {shells} loose shells after welding UV splits. Up to {active} triangles are visible with one head, both knots and the skirt. Choose one of headA, headB or headC. Use knotL and knotR for the linked hands and retain them through death. The stump variants are alternatives at a broken wrist.

## Playback

Place each actor facing out at radius `0.75 / sin(π/n)` metres. Start at Blender −Y and add 360°/n towards the wearer's left (+X). Start clips together. Left meets the next actor's right. Play `ringback` from `ring` at 1.650 s. Turn the group +370° and −370° respectively during the two hit intervals. `open` loops on the knees. `killed` returns to that loop, `rise` leaves it and `3-die` starts standing.

**Idle transition.** The reference staggers idle phases, so identical first frames leave 74.7–121.6 mm gaps. I kept the idle pose on all 17 non-knot joints and centred the two knots on the shared seam. Blend with shared hand targets.

**Charge.** The front dancer counters 4 m at 8 m/s from 0.60 to 1.10 s. For a rigidly translating circle, each other heading needs game-side foot IK. During stance add `8 (t − t₀) (actorForward − travelForward)` metres to that ankle in world space, using unit directions. Ease offsets through flight. These targets tested within {worst('steered'):.3f} mm of their plants across all headings. The table below reports the baked front dancer.

| Foot | Stance in seconds | t₀ |
| --- | --- | --- |
| L | 0.60000–0.64167 | 0.60000 |
| R | 0.76667–0.85000 | 0.80833 |
| L | 0.93333–1.01667 | 0.97500 |

## Fling placement

Use floor-level GLB **(X, Z)** metres from table centre. Hold faces +Z. Positive yaw turns towards +X. Lead’s left grips link’s right, and link’s left grips hold’s right.

| Time (s) | Lead | Link | Hold | Lead and link yaw |
| ---: | ---: | ---: | ---: | ---: |
"""
    for t in [0.,.55,.8,.91,1.02,1.5,1.9]:
        row=[f'{t:.2f}']
        for j in range(3):
            p,R=c.stage(t,j)
            row.append(f'({p[0]:.4f}, {-p[1]:.4f})')
        R=c.stage(t,0)[1]
        row.append(f'{np.degrees(np.arctan2(R[1,0],R[0,0])):.3f}°')
        text+='| '+' | '.join(row)+' |\n'
    text+="""
Evaluate the following continuously between the marks to keep both joins closed. S is smoothstep with its time parameter clamped to [0, 1].

```
S(a,b) = u² (3 − 2u),  u = clamp((t − a) / (b − a), 0, 1)
θ = 64° × (S(0.772,1.048) − S(1.106,1.500))
d = 1.422 + 0.087 × (S(0.750,0.920) − S(1.110,1.500))
hold = (1.422, 1.160)
link = hold + d × (−cos θ, sin θ)
lead = hold + 2d × (−cos θ, sin θ)
```

## Checks on the GLB

"""
    text+=f"""Decoded {sum(p['samples'] for p in r.values()):,} poses at 240 Hz with the exported joint hierarchy and inverse binds. For shared hands I checked both the centres and all eight corresponding vertices of each seam. Feet use the entire flat sole after the game's travel is applied.

| Actors | Worst joined gap (mm) | Planted slip (mm) | Lowest vertex (mm) | Limb through torso (frames) |
| --- | ---: | ---: | ---: | ---: |
"""
    for j in ['6','5','4','3','fling']:
        rows=[p for k,p in r.items() if k.startswith(j+'-')]
        text+=f"| {j} | {max(p['seam'] for p in rows):.3f} | {max(p['slip'] for p in rows):.3f} | {min(p['floor'] for p in rows):.3f} | {sum(p['cross'] for p in rows)} |\n"
    text+=f"""
Tested the skinned sleeve, hand and leg triangles against the trunk at all {sum(round(30*L)+1 for L in c.clips.values()):,} whole-frame poses, excluding the shared shoulder and hip transitions. Floor includes the optional skirt. Elbow flexion spans {bend(0)} and knee flexion {bend(1)}. Minimum signed forward knee bend was {least('knee'):.2f} mm. The closest any hinge came to straight was {least('clear'):.2f} mm from the shoulder–wrist or hip–ankle line. Largest change of bend direction in 1/240 s was {worst('turn'):.1f}°. No pole reversals.

Returning clips have {worst('loop'):.4f} mm maximum endpoint drift and {worst('tangent'):.4f} maximum difference in first and last local channel slopes. The reverse turn and kneeling cuts agree within {worst('cut'):.4f} mm. The count stays still from 2.10 to 3.00 s with {worst('wait'):.4f} mm maximum drift. All six beats remain in every count.

### Peak speed

Times below are midpoints of 1/240 s intervals in the game frame. Each cell gives **seconds / m/s** for the joined knot, the free right knot for fling, or the chest for the incoming thrust. Count variants share the same strike.

| Action | Hit (s) | Six | Five | Four | Three |
| --- | --- | ---: | ---: | ---: | ---: |
"""
    for act,a,b in [('ring',.95,1.6),('ringback',.8,1.35),('close',1.15,1.30),('count2-0',3.,3.16),('killed',.6,1.05)]:
        vals=[r[f'{j}-{act}']['peak'] for j in [6,5,4,3]]
        assert all(a<t<b for t,v in vals)
        text+='| '+act.split('-')[0]+f' | {a:.2f}–{b:.2f} | '+' | '.join(f'{t:.4f} / {v:.2f}' for t,v in vals)+' |\n'
    t,v=r['fling-lead']['peak']
    text+=f"""
Fling peaks at **{t:.4f} s / {v:.2f} m/s** inside 0.80–1.02 s.

## Artist's note

The tight three-person ring still pulls the sleeves long. Peak IK chain length is {reach(0):.3f}× bind for arms and {reach(1):.3f}× for legs. Without eye or jaw controls, head and neck motion carry the glances and the cry. The skirt creases sharply in the final sit.

Rebuild with `node blender.mjs make.py`. For three-view inspection use `node blender.mjs make.py -- strips 6-ring 3-die` with any clip names. The last view looks over a 1.8 m player's shoulder at 2.5 m. The sheet uses the embedded colour only.
"""
    assert worst('cross')==0 and worst('slip')<20 and worst('seam')<10 and least('floor')>=-15
    assert least('knee')>0 and worst('turn')<90 and worst('wait')<.01
    open('out/notes.md','w',encoding='utf8').write(text)

"""Make a handoff note from the exported clip headers and triangle buffers."""
import json
from pathlib import Path
import struct
def metadata(file):
    raw=Path('out',file+'.glb').read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    model=json.loads(raw[20:20+size])
    count=sum(model['accessors'][prim['indices']]['count']//3 for m in model['meshes'] for prim in m['primitives'])
    return model,count
vm,nt=metadata('vm-rifle-carbine')
out=['''# Canyon Station · Carbine and crew

All four files use metres, Y up and one opaque metallic-roughness material each. The carbine measures 766 mm from pad to muzzle. The world pivot sits inside the pistol grip. The view origin is the eye. Fit the chosen arms by matching all 49 joint names to the view weapon and playing its animation. The arm files contain no clips.

| Model | Triangles | Closed shells | Embedded JPEG | Max influences |
|---|---:|---:|---|---:|''']
for name,count,atlas,infl in [('vm-rifle-carbine',14,'carbine',1),('w-rifle-carbine',14,'carbine','—'),('arms-police',3,'arms',3),('arms-robber',2,'arms',3)]:
    _,n=metadata(name)
    out.append(f'| {name} | {n:,} | {count} | {atlas} · 3 × 4096 × 4096 | {infl} |')
out.append('''
Shell counts ignore splits at UV seams and hard normals. Each pair shares three identical JPEGs at quality 95 with full chroma resolution. Base colour includes contact shade, scuffs and dust. Normal is tangent space, +Y. The third image stores occlusion in red, roughness in green and metallic in blue. The two sleeves include their hands and all five digits. The police watch case is separate. The world weapon has one mesh and no armature.

## Build

Blender generated the dense steel and polymer forms from bevelled profiles, and the sleeves from subdivided sewing patterns with sculpted compression folds. The projection used 176,712 carbine triangles, 374,524 police triangles and 381,696 robber triangles. The bake samples the high surfaces for tangent normals, ambient occlusion and curvature. The material paintings add grain, edge wear and stitching. The station behind the eight Blender camera renders is a separate illustration used only on the sheet.

## Animation

Events use zero-based frames at 30 fps. Ready marks the first settled, usable pose after the action.

| Action | Seconds | Loop | Mag out | Mag in | Ready |
|---|---:|:---:|---:|---:|---:|''')
ready=[0,'—',21,'—',12,6,0,18,62,85,90]
for k,a in enumerate(vm['animations']):
    acc=a['samplers'][0]['input']
    frames=vm['accessors'][acc]['count']-1
    duration=f'{frames/30:.3f}'.rstrip('0').rstrip('.')
    loop='yes' if a['extras']['loop'] else 'no'
    events='17 | 46' if a['name'].startswith('reload') else '— | —'
    out.append(f"| {a['name']} | {duration} | {loop} | {events} | {ready[k]} |")
out.append('''
Draw starts below the frame and reaches hip idle at frame 21. Away starts at hip idle and finishes in the same lowered pose at frame 12. Both arm sets clear the bottom of the 65° vertical, 16:9 camera.

Aim-in reaches the centred sight picture at frame 6. That pose matches both ends of aim-idle and aim-fire on all 49 joints. Play the full aim-idle loop. Aim-fire retains its firing cue at frame 6, peaks at frame 8 and settles at frame 18.

The magazine clears the well at frame 17 (0.567 s) and seats at frame 46 (1.533 s). Its mesh is reused during the off-screen exchange. In reload-empty the left index finger pulls the handle through frames 62–68 and releases on frame 69. The carrier returns by frame 73. The hand is back on the handguard at frame 85.

## Remaining compromises

The gloves can sink slightly into the handguard during motion. The hands reuse palm and digit patterns between sides. Small edge strips and end faces share trim. The receiver sides use 90 px/cm along the barrel. Median area-based density is about 77 px/cm on the rail, 67 on the palms and 80 on the fingers. Parts of the sleeves, recesses and bevels fall below 60. The vents have recessed bottoms. The watch dial, individual stitches and small screw slots are baked details.

## Rebuild

Run `node blender.mjs make.py` from the project directory. Keep the new paintings in `source/` with the scripts. Blender builds the dense forms and the game meshes, then `finish.py` compiles the local `bake.cpp` projector with clang++ and paints with NumPy and Pillow. `sheet.py` and `report.py` assemble the plates and this file. Run `python3 verify.py` to check the GLBs, compare bind data and animation samples with `out-low/`, and test both costumes in every frame. The Blender build also accepts `-- review fast` for transition and contact renders, `-- audit fast` for the rest-mesh check and `-- roundtrip` for an import check.
''')
Path('out/notes.md').write_text('\n'.join(out))

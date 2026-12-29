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

All four files use metres, Y up and a single unlit base colour. The carbine is 764 mm long. The world pivot sits inside the pistol grip. The view origin is the eye. Fit the chosen arms by matching all 49 joint names to the view weapon and playing its animation. The arm files contain no clips.

| Model | Triangles | Closed shells | Embedded JPEG | Max influences |
|---|---:|---:|---|---:|''']
for name,count,atlas,infl in [('vm-rifle-carbine',14,'carbine',1),('w-rifle-carbine',13,'carbine','—'),('arms-police',3,'arms',2),('arms-robber',2,'arms',2)]:
    _,n=metadata(name)
    out.append(f'| {name} | {n:,} | {count} | {atlas} · 1024 × 1024 | {infl} |')
out.append('''
Shell counts ignore splits at UV seams and hard normals. Each pair shares the same JPEG bytes. The two sleeves include their hands and all five digits. The police watch case is separate. The world weapon has one mesh and no armature.

## Animation

Events use zero-based frames at 30 fps. Ready marks the first settled, usable pose. Every clip starts and ends at the hip idle pose.

| Action | Seconds | Loop | Mag out | Mag in | Ready |
|---|---:|:---:|---:|---:|---:|''')
ready=[0,'—',21,'—',12,3,6,15,62,85,90]
for k,a in enumerate(vm['animations']):
    acc=a['samplers'][0]['input']
    frames=vm['accessors'][acc]['count']-1
    duration=f'{frames/30:.3f}'.rstrip('0').rstrip('.')
    loop='yes' if a['extras']['loop'] else 'no'
    events='17 | 46' if a['name'].startswith('reload') else '— | —'
    out.append(f"| {a['name']} | {duration} | {loop} | {events} | {ready[k]} |")
out.append('''
The magazine clears the well at frame 17 (0.567 s) and seats at frame 46 (1.533 s). Its visible mesh is reused through an off-screen exchange. On reload-empty the support hand draws back the operating handle at frames 62–68 and the carrier returns by frame 73. The muzzle and port joints are attachment points.

To keep the common endpoints, aim-in reaches alignment at frame 3 and returns. For uninterrupted aiming use frames 6–54 of aim-idle. Draw and away each include a lowered pose and a return. The sheet uses the 65° vertical, 16\u003a9 camera and a blurred background painted for presentation.

## Remaining compromises

I would refine the wrist bend and finger contact during the charging stroke. Some wear repeats on mirrored panels. The player-facing receiver has about 26 pixels per centimetre, but smaller trims, parts of the lower body and sections of the sleeves fall below 25. The reference directory was empty, so scale comes from the grip and arm fit.

## Rebuild

Run `node blender.mjs make.py` from the project directory. The Blender script calls `paint.py`, `sheet.py` and `report.py` through the local Python 3 with NumPy and Pillow. Run `python3 verify.py` to check the GLBs. The Blender build also accepts `-- audit fast` for the rest-mesh check and `-- roundtrip` for an import check.
''')
Path('out/notes.md').write_text('\n'.join(out))

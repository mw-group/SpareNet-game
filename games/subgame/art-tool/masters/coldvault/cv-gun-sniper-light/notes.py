from pathlib import Path
import pickle
import inspectref as rd
import numpy as np
def stats(mode):
 g,data=rd.read('out/'+mode+'-sniper-light.glb')
 t=sum(g['accessors'][q['indices']]['count']//3 for m in g['meshes'] for q in m['primitives'])
 s=len(pickle.load(open('tmp/'+mode+'.pkl','rb')))
 return f"{t:,} | {s} | {len(g['meshes'])}"
note=f"""# Canyon Station · Light sporting rifle

| Model | Triangles | Loose shells | Mesh objects |
|---|---:|---:|---:|
| vm-sniper-light | {stats('vm')} |
| w-sniper-light | {stats('w')} |

Both GLBs embed the same three 4096 × 4096 JPEGs at quality 95. The atlas contains sRGB base colour, tangent normal (+Y) and linear occlusion / roughness / metallic in RGB. The near receiver, side of the chassis and eyepiece have about 64 pixels per cm. Hidden and distant areas have less.

The 0.971 m length follows the new concept. No earlier light rifle was supplied for size comparison. The world origin is at the grip. The view uses the reference's 49 joints and inverse bind matrices. Each weapon vertex has one influence. The police sleeves appear only on the sheet.

## Animation

Frames start at zero at 30 fps. Ready marks the return to the resting pose or arrival on aim. Play `bolt` after `fire`. The empty reload includes this stroke. The departing and incoming magazines share one mesh while the hand passes below frame.

| Action | Length (s) | Loop | Magazine out | Magazine seated | Ready / transition |
|---|---:|:---:|---|---|---|
| idle | 3.000 | yes | — | — | F0 |
| run | 0.600 | yes | — | — | F18 |
| draw | 0.700 | no | — | — | F21 |
| away | 0.400 | no | — | — | Hidden F12 |
| fire | 0.433 | no | — | — | Bolt starts F13 |
| bolt | 0.800 | no | — | — | F24 |
| aim-in | 0.200 | no | — | — | F6 |
| aim-idle | 2.000 | yes | — | — | F0 |
| aim-fire | 0.733 | no | — | — | On aim F22 |
| reload | 2.400 | no | F16 · 0.533 s | F46 · 1.533 s | F72 · 2.400 s |
| reload-empty | 3.200 | no | F16 · 0.533 s | F46 · 1.533 s | F96 · 3.200 s |
| look | 3.000 | no | — | — | F90 |

## Limitations

The separate `lens` mesh shows a coated reflection. A live magnified sight needs the engine's scope pass. I would refine the glove contact during the fastest part of the bolt stroke and the coarser fluting on the world optic. Some fitted parts retain buried mating surfaces.
"""
Path('out/notes.md').write_text(note)

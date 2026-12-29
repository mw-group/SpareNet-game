from pathlib import Path
import pickle
def stats(label):
 parts=pickle.load(open('tmp/'+label+'.pkl','rb'))
 return f"{sum(len(part['f']) for part in parts):,} | {len(parts)}"
Path('out/notes.md').write_text(f"""# Canyon Station · Bullpup

| File | Triangles | Closed shells | Mesh objects |
| --- | ---: | ---: | ---: |
| vm-rifle-bullpup.glb | {stats('uv')} | 20 |
| w-rifle-bullpup.glb | {stats('world')} | 1 |

Both files embed the same three 4096 × 4096 JPEGs at quality 95. The maps are sRGB base colour, tangent normal (+Y) and linear ORM (red occlusion, green roughness, blue metallic). The broad left faces and top of the handle use 63.5 px/cm. The world mesh retains the view atlas.

The world origin is the grip. Length is 0.652 m, chosen without a previous bullpup for scale comparison. The view model uses the 49 police joints and the supplied rest matrices. Attach the shared arms separately. The carbine performance provides the base hand poses and motion, with new grip alignment, arm solves, magazine travel and burst timing.

## Animation

Event frames count from zero at 30 fps. Out marks the first frame clear of the well. In marks full seating. Ready marks the return to a settled firing pose. A dash means the event does not apply.

| Action | Seconds | Loop | Out | In | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.000 | Yes | — | — | 0 |
| run | 0.600 | Yes | — | — | 18 |
| draw | 0.700 | No | — | — | 21 |
| away | 0.400 | No | — | — | — |
| fire | 0.667 | No | — | — | 20 |
| aim-in | 0.200 | No | — | — | 6 |
| aim-idle | 2.000 | Yes | — | — | 0 |
| aim-fire | 0.667 | No | — | — | 20 |
| reload | 2.400 | No | 16 | 46 | 72 |
| reload-empty | 3.033 | No | 16 | 46 | 91 |
| look | 3.000 | No | — | — | 90 |

Both bursts start shots at frames 0, 3 and 6. The three recoil peaks are at 1, 4 and 7. The empty reload includes a manual pull and release at frames 62–74. The magazine changes below the camera using a single animated mesh.

## Art review

The front sight looks square in strict profile. The world version loses some knurl definition. Small fasteners and grip checkering rely on the maps. The gloves can compress into the surfaces slightly during the regrip.

## Rebuild

Run `node blender.mjs make.py` in the source directory. The built-in image tool declined the weapon concept, so I drew the three-view study locally. It supplied the material swatches and the empty location plate. See `art-direction.md` for source prompts.
""",encoding='utf8')

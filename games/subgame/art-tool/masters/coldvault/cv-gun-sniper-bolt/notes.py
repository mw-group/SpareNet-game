from pathlib import Path
from motion import frames
from inspect_asset import shells,GL
def write():
 high,low=[GL(f'out/{k}-sniper-bolt.glb') for k in ('vm','w')]
 count=lambda g:format(sum(g.j['accessors'][p['indices']]['count']//3 for m in g.j['meshes'] for p in m['primitives']),',')
 description=f"""# Canyon Station • Bolt rifle

| File | Triangles | Mesh objects | Loose shells |
|---|---:|---:|---:|
| vm-sniper-bolt.glb | {count(high)} | 19 | {shells(high)} |
| w-sniper-bolt.glb | {count(low)} | 1 | {shells(low)} |

Shells are connected components after joining coincident vertices inside each mesh. The unrigged world mesh measures 1.233 m along Blender −Y from butt to muzzle. Its origin is at the grip.

Both files embed the same three 4096 × 4096 JPEGs at quality 95 with full chroma resolution. Burnish uses sRGB base colour, tangent-space +Y normals and linear occlusion, roughness and metallic in R, G and B. The 221,084-triangle master supplies surface normals, curvature and ray-traced occlusion. The near stock flats, receiver exterior, eyepiece, bolt and dials have dedicated UVs. The rear lens averages 136 px/cm.

The view model uses the 49-joint police bind pose and contains no arm geometry. The shared arms appear on the sheet. The separate `lens` carries a painted reflection and reticle. A live magnified view requires the game's scope pass on this surface.

## Playback

Times are seconds. Frames start at zero at 30 fps. Magazine out marks first clearance and magazine in marks full seating. Ready marks the end of recovery.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
|---|---:|:---:|---:|---:|---:|
"""
 for name,last in frames.items():
  loop='yes' if name in ('idle','run','aim-idle') else 'no'
  out,seat=('0.533 (F16)','1.667 (F50)') if name.startswith('reload') else ('—','—')
  ready='—' if loop=='yes' or name in ('away','fire','aim-fire') else f'{last/30:.3f} (F{last})'
  description+=f'| {name} | {last/30:.3f} | {loop} | {out} | {seat} | {ready} |\n'
 description+="""
Play `bolt` after `fire`. The handle lifts at F7, brass clears the port at F14, the slide reaches its rear stop at F17 and locks at F25. The right hand returns by F33. The case is animated on `part1`. The empty reload cycles the action from F69 to F87. The magazine swaps below the frame. `aim-fire` returns to `aim-idle` so the game can blend out before cycling.

## Finish review

I kept the original motion keys. The muzzle briefly crosses the centre on frames 2–3 of hip fire, and the right glove creases at full bolt travel. Some bevels, the butt and the distant barrel fall below 60 px/cm. The small adjustment screws outside the scope mounts use baked relief.

Rebuild from this folder with `node blender.mjs make.py`. Add `-- verify audit` to reimport the exports and check the camera at every frame.
"""
 Path('out/notes.md').write_text(description)
if __name__=='__main__':write()

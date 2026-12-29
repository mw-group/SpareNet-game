def write(shapes,clips):
 lines=['# Canyon Station · Police SMG','',
 '| Model | Triangles | Mesh objects | Closed shells |',
 '|---|---:|---:|---:|']
 for name,model in zip(['vm-smg-police','w-smg-police'],shapes):
  lines.append(f'| `{name}` | {sum(len(p.tri) for p in model):,} | {len(model) if name.startswith("vm") else 1} | {len(model)} |')
 lines+=['',
 'Both GLBs embed the same three 4096 × 4096 JPEGs at quality 95. One UV layout serves base colour, +Y tangent normals and packed occlusion, roughness and metallic (RGB). The view receiver averages 83 px/cm and the rear sight 120 px/cm. The atlas has 22 px gutters.',
 '',
 'The 626 mm length, grip origin, view bind pose, part names and 11 clips follow the earlier SMG. The shared arms appear only in the sheet. The 130,804-triangle source supplies the curvature, ambient occlusion and smooth normal bake. Fasteners, the charging guide, the open muzzle vents and the magazine pressings are formed in the mesh. Fine grooves, drive slots, chipped finish and the fabric weave use texture relief.',
 '',
 '## Actions',
 '',
 'At 30 fps, frame 0 is the first sample. Times below are in seconds. Ready marks the return to the idle or aimed hold. Both reloads exchange the magazine below the frame. The empty change pulls the handle back at frames 63–68 and releases it by frame 74.',
 '',
 '| Action | Length | Loop | Magazine out | Magazine in | Ready |',
 '|---|---:|:---:|---:|---:|---:|']
 for k,c in clips.items():
  duration=(len(c)-1)/30
  loop='Yes' if k in ('idle','aim-idle','run') else 'No'
  out,ins=('0.60 · F18','1.53 · F46') if k.startswith('reload') else ('—','—')
  ready='—' if k in ('run','away') else '0.00' if k in ('idle','aim-idle') else f'{duration:.2f}'
  lines.append(f'| `{k}` | {duration:.2f} | {loop} | {out} | {ins} | {ready} |')
 lines+=['','## Limitations','',
 'The right middle fingertip presses about 3 mm into the grip at idle. The cloth has sculpted folds, but the frayed edges are painted. The stock stays open in all clips.',
 '','Rebuild and check from the project folder with `node blender.mjs make.py -- verify`. Keep the painted sources in `art/` and the reference GLBs in `refs/`. The verification pass also compares the original keys in `out-low/`.']
 open('out/notes.md','w').write('\n'.join(lines)+'\n')

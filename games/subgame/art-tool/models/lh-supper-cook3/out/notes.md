# Galley turtle

4,994 triangles · 1 connected shell · 1.1259766 m tall · one embedded 1024 × 1024 JPEG at quality 97. The UV charts cover 76.7% of the atlas and have at least 10 pixels between them. All lighting is in the base colour.

## GLB comparison

I read both files after export. Mesh `soft`, material `wax` and rig `cook3` match. Each vertex has at most 3 bone influences. The 10 bone names, rest transforms, inverse bind matrices, channels, sample times, interpolation and motion values match exactly.

Bones in joint order are ‘hips’, ‘chest’, ‘head’, ‘armL’, ‘foreL’, ‘armR’, ‘foreR’, ‘tail’, ‘legL’, ‘legR’.

| Motion | Reference seconds | Export seconds |
| --- | ---: | ---: |
| chop | 0.458333 | 0.458333 |
| glad | 0.791667 | 0.791667 |
| haul | 0.541667 | 0.541667 |
| hold | 3.041667 | 3.041667 |
| idle | 3.041667 | 3.041667 |
| scrub | 0.625000 | 0.625000 |
| walk | 0.541667 | 0.541667 |

## Limit

In `glad` the raised arms clip the cheeks and scarf during the sway. I kept the original motion. The mesh stays connected.

## Rebuild

Run `node blender.mjs make.py` from the project folder with the provided references and `concept.png`. The built-in image tool produced the turnaround used to paint the face, shell and pocket. The prompt is in `concept-prompt.txt`.

import json
def notes():
    rows=json.load(open('tmp/results.json'))
    assert len(rows)==14
    def peak(i):return max(x[i] for x in rows)
    assert peak(3)<15 and peak(4)<15 and peak(5)<10
    assert peak(7)<=150 and peak(9)<=150
    assert all(r[6]>0 and r[8]>0 and (r[0].startswith('roll') or r[10]<60) for r in rows)
    assert peak(11)==peak(12)==0
    text=['# Sword actions',
          '',
          '3,942 triangles in two connected shells. The body has 3,754 triangles and the sword has 188. One embedded 1024 × 1024 JPEG supplies the colour. The static vertex attributes, indices, original bind matrices and JPEG match the accepted GLB.',
          '',
          '14 one-shot actions at 30 fps. Every action keys all 32 bones with linear interpolation. The root stays fixed. The four unweighted cloth bones follow the chest or hips with 2–4 frames of lag and a clearance constraint.',
          '',
          '## Export checks',
          '',
          'Measured after glTF interpolation at every key, whole frame and key midpoint. **Plant** is the largest displacement over a planted interval, with game travel added. It tracks the sole pivot during heel lift. **Slip** is the largest horizontal shift of the same sole vertex within 15 mm of the ground on successive keys or whole frames, including contact transitions. **Floor** is the deepest penetration of any body or sword vertex. **Turn** is the largest parent-relative rotation between consecutive whole frames, including the fractional last frame.',
          '',
          '| Action | Seconds | Keys per bone | Plant mm | Slip mm | Floor mm | Knee ° | Elbow ° | Turn ° |',
          '|:--|--:|--:|--:|--:|--:|--:|--:|--:|']
    for n,sec,keys,drift,slip,depth,klo,khi,elo,ehi,turn,hits,cloth in rows:
        text.append(f'| {n} | {sec:.2f} | {keys} | {drift:.2f} | {slip:.2f} | {depth:.2f} | {klo:.1f}–{khi:.1f} | {elo:.1f}–{ehi:.1f} | {turn:.1f} |')
    text+=['',
           'The three rolls use uniform forward travel of 4.2, 3.6 and 2.6 m respectively. Backstep uses 1.7 m backward through 0.30 s. All other checks use zero travel.',
           '',
           'Ready boundaries match the reference first pose to less than 0.001 mm. Both guard starts match the guard-hit finish. Down ends exactly where rise starts. Die ends suspended, with a 0.502 m pelvis lift from the collapse. There are no repeating clips or velocity seams to match.',
           '',
           'Mesh intersection tests found no blade strikes on the body. Rays along the cloth bones cleared the torso and legs at all sampled times. The heavy roll takes the forearm at frame 6. In down, the hip and upper back reach within 3 mm of the floor at frame 12.',
           '',
           '## Art review',
           '',
           'Three passes of 12 samples per clip from the side, front and rear three-quarter view. I revised the heavy roll support, separated the thighs and hands in the tuck, and corrected the turning sword and the final wrist angle. The heavy roll still comes up quickly after its two-frame pause. The rigid fist shape makes the release in die subtle.',
           '',
           'Rebuild with `node blender.mjs make.py`. The editable actions are saved in `tmp/motion.blend`. The sheet is an unlit projection of the exported skin.']
    open('out/notes.md','w').write('\n'.join(text)+'\n')
if __name__=='__main__':notes()

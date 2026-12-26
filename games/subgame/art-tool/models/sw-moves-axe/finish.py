"""Offline check, render and document. Run with python3 finish.py after node blender.mjs make.py."""
from validate_motion import *
from rounds import review
from sheet import sheet,Image
def notes():
    gl=Glb(output);ref=Glb('body')
    rows,ends,seams,hit=filecheck(True)
    assert np.array_equal(gl.arr(6)[:28],ref.arr(6))
    assert np.array_equal(gl.arr(6),walk.arr(6))
    assert list(gl.clips)==['axe-'+n for n in duration]
    assert Image.open(io.BytesIO(gl.tex)).size==(1024,1024)
    assert gl.g['images'][0]['mimeType']=='image/jpeg'
    assert not set(gl.ids).intersection({'sword','axe','sw-maul'})
    assert max(s[0] for s in ends)<.01 and max(s[1] for s in ends)<.001
    assert all(windows[n][0]<=hit[n][0]<=windows[n][1] and hit[n][3]>.8 for n in blows)
    assert max(s[0] for s in seams)<.001
    assert all((gl.clips['axe-'+n][1]['root','translation']==0).all() for n in duration)
    for n in duration:
        ts,d=gl.clips['axe-'+n]
        assert all((k,'rotation') in d and np.isfinite(d[k,'rotation']).all() for k in bones)
        assert all(np.max(abs(np.linalg.norm(d[k,'rotation'],axis=1)-1))<.00001 for k in bones)
    contacts=json.load(open('tmp/contact-check.json'))
    assert len(contacts)==20 and not any(contacts.values()),contacts
    # At the floor use the low corner of the curve. At chest height use
    # the centre of the cutting edge. Reach uses the forwardmost edge point.
    def at(n,t):return gl.pose('axe-'+n,t)
    def bite(n,t):
        p=axe(at(n,t))[0]
        return p[p[:,2].argmin()]
    for n,t in [('light3',.6),('fall-hit',.05)]:
        print('Floor contact',n,bite(n,t))
    for n,t in [('heavy',.72),('kill',.60),('backstab',.55)]:
        print('Chest contact',n,edge(at(n,t)))
    for n,t in [('run-hit',.26),('fall-hit',0)]:
        P=points(m,at(n,t))
        print('Foot heights',n,[P[np.isin(labels,['toe'+k,'foot'+k]),2].min() for k in sides])
    reach=[]
    for n,(a,b) in windows.items():
        t,sp,far,dot=hit[n]
        cue=f'{a:.2f}–{b:.2f}' if n in blows[:7] else f'{b:.2f} contact'
        reach.append(f'| axe-{n} | {cue} | {t:.3f} | {sp:.1f} | {dot:.2f} |')
    intro=f"""# One-handed axe

Blender 5.1 • 20 actions • 30 fps • 32 bones • fixed root

The body has 3,754 triangles in one closed shell, zero loose pieces and one embedded 1024 × 1024 JPEG. The body vertex streams, indices, original inverse binds and JPEG match `sw-body.glb` byte for byte. The four unweighted cloth controls use the rest transforms from `sw-moves-walk.glb`. Both weapons are absent. Blender reimported all 20 actions.

**Attachment.** The preview uses gripR local +Y along the shaft and +Z toward the cutting edge. In axe-jog the socket slides 0.366 m down the shaft to put the head close to the hand. Preserve the socket translation when playing this clip. The seven travel cycles retain the supplied leg timing and tracks.

**Review.** I revised the landing to clear the face, moved the backhand wind-up closer to the ear and separated the hands through the shield strike. The run-hit slide reads mostly through the hips as the feet take the last part of the game's travel. The fall-hit is the hardest beat to read at 30 fps because contact comes just 1½ frames in.

## Export checks

Every action keys every bone with linear interpolation. The two combo handoffs at 0.68 and 0.70 s and all required ready endpoints agree within 0.001 mm and 0.001°. The ten loops close within 0.001 mm. Maximum joint-speed mismatch at a seam was {max(s[1] for s in seams):.4f} m/s.

I checked every key and every 30 fps frame. Slip is horizontal displacement of the toe or heel while within 1.5 mm of the floor, with game travel added. Side travel uses 2.2 m/s and backpedalling uses 2.0 m/s. Floor columns show maximum penetration. The turn column measures local rotation per 30 fps frame. The 60° limit excludes blows.

| Action | Seconds | Keys per bone | Slip mm | Body mm | Axe mm | Knee ° | Elbow ° | Turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""
    outro=f"""
## Contact

Peak speeds include game travel. Alignment is the dot product of the cutting direction and edge velocity at peak speed. A value of 1 means the edge leads directly. Blender found no blade intersections, left-arm crossings with the shaft outside the grip, or cloth control lines crossing the body beyond the attachment allowance of 22 mm at the baked keys.

| Attack | Hit or contact s | Peak s | Peak m/s | Alignment |
|---|---:|---:|---:|---:|
"""
    end=f"""
The first two cuts reach {hit['light1'][2]:.2f} and {hit['light2'][2]:.2f} m. Light3 bites the floor {bite('light3',.6)[1]:.2f} m forward at 0.60 s. The heavy edge spans to {axe(at('heavy',.72))[0][:,1].max():.2f} m at 0.72 s with its centre {edge(at('heavy',.72))[2]:.2f} m high. The fall-hit bites {bite('fall-hit',.05)[1]:.2f} m forward. Kill and backstab land at {edge(at('kill',.60))[1]:.2f} m forward × {edge(at('kill',.60))[2]:.2f} m high and {edge(at('backstab',.55))[1]:.2f} × {edge(at('backstab',.55))[2]:.2f} m respectively.

Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`. The second command reads the exported skin for the unlit sheet, review strips and this report.
"""
    with open('out/notes.md','w') as fp:fp.write(intro+'\n'.join(rows)+'\n'+outro+'\n'.join(reach)+'\n'+end)
if __name__=='__main__':
    notes()
    if '--notes' not in sys.argv:
        gl=Glb(output)
        sheet(gl);review(gl,4)

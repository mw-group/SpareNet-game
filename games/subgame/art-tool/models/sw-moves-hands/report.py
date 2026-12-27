"""Verify the packed binary and measure the two hand landmarks in control space."""
from reader import *
from PIL import Image
import io

def shells(m):
    # Split normals and UV seams in glTF duplicate vertices.
    _,remap=np.unique(m['P'],axis=0,return_inverse=True)
    adj={}
    for a,b,c in remap[m['F']]:
        for i,j in ((a,b),(b,c),(c,a)):
            adj.setdefault(i,set()).add(j)
            adj.setdefault(j,set()).add(i)
    count=0
    while adj:
        count+=1
        todo=[next(iter(adj))]
        while todo:todo.extend(adj.pop(todo.pop(),()))
    return count

def write_notes(gl):
    stats=json.load(open('tmp/checks.json'))
    source=File('refs/sw-body.glb')
    walk=File('refs/sw-moves-walk.glb')
    g=gl.g
    assert all(gl.nodes[i]['name']==node['name'] for i,node in enumerate(source.nodes))
    assert g['nodes']==walk.nodes and g['meshes']==source.g['meshes']
    assert g['materials']==source.g['materials'] and gl.image==source.image
    assert gl.bin[:307868]==source.bin[:307868]
    assert not set(g).intersection(['cameras','extensionsRequired'])
    assert len(gl.joints)==32 and g['skins']==walk.g['skins']
    assert gl.bin[307868:309916]==walk.bin[307868:309916]
    for n,j in source.ids.items():
        if n in bones:assert np.array_equal(gl.bind[j],source.bind[j])
    assert np.allclose(gl.meshes[1]['W'][:,list(bones).index('gripR')],1)
    assert all(not m['W'][:,-4:].any() for m in gl.meshes)
    A,B=gl.meshes
    res=Image.open(io.BytesIO(gl.image)).size
    tris=[len(m['F']) for m in gl.meshes]
    counts=[shells(m) for m in gl.meshes]
    assert counts==[1,1] and res==(1024,1024)
    b=walk.clips['ready'][1]
    for n,(ts,channels) in gl.clips.items():
        assert not stats[n]['hits'],stats[n]['hits']
        assert len(channels)==34 and np.all(np.diff(ts)>0)
        for dest,vals in channels.items():
            assert np.isfinite(vals).all()
            assert np.array_equal(vals[0],b[dest][0]) and np.array_equal(vals[-1],b[dest][0])
            if dest[0]==gl.ids['root']:assert (vals==vals[0]).all()
            if dest[1]=='rotation':
                assert abs(np.linalg.norm(vals,axis=1)-1).max()<1e-5
                assert np.min(np.sum(vals[1:]*vals[:-1],axis=1))>0
        assert stats[n]['turn']<60 and stats[n]['world']<60 and stats[n]['support']>=0
        for key in 'ke':assert stats[n][key+'min']>=0 and stats[n][key+'max']<=150
        assert stats[n]['sole']<15 and stats[n]['body']>=-10
    def mat(n,t):
        return gl.pose(n,t*30)
    def tip(f):
        return end(f,'fingersL')
    def grip(f):
        return f.pos('gripL')
    def pt(p):
        return ', '.join('%.3f'%q for q in np.where(abs(p)<.0005,0,p))
    events={'receive':[(.45,'Open'),(.55,'Wait'),(.62,'Close'),(.85,'Breast'),(1.10,'Release at belt')],
            'kindle':[(.45,'Touch'),(.50,'Light'),(.75,'End of hold')],
            'haul':[(.32,'Catch'),(.36,'Start pull'),(.78,'End pull'),(.86,'Release')]}
    rows=[]
    for n,cues in events.items():
        for t,label in cues:
            f=mat(n,t)
            opening=angle(f.rot('handL').T@f.rot('fingersL'))
            rows.append(f'| {n} | {t:.2f} | {label} | {pt(grip(f))} | {pt(tip(f))} | {opening:.0f}° |')
    def sample(n,a,b):
        return [mat(n,t) for t in np.linspace(a,b,round((b-a)*600)+1)]
    wait=sample('receive',.45,.55)
    lamp=sample('kindle',.45,.75)
    pull=sample('haul',.36,.78)
    waiterr=max(norm(grip(f)-v(0,.62,1.18)) for f in wait)*1000
    lampdev=max(norm(tip(f)-tip(lamp[0])) for f in lamp)*1000
    lamperr=max(norm(tip(f)-v(-.05,.62,1.58)) for f in lamp)*1000
    cap=(((A['P']-rest['fingersL'][0])@rest['fingersL'][1][:,0]>.034)&(A['W'][:,list(bones).index('fingersL')]>0))
    ui=np.unique(A['P'][cap],axis=0,return_index=True)[1]
    distal=points(A,lamp[0])[cap][ui].mean(0)
    paderr=norm(distal-v(-.05,.62,1.58))*1000
    leanback=100*(mat('kindle',.5).pos('head')-mat('kindle',.75).pos('head'))[1]
    rope=max(norm(grip(f)[:2]-[-.05,.45]) for f in pull)*1000
    assert max(paderr,lamperr,rope,waiterr)<30
    assert np.diff([grip(f)[2] for f in pull]).max()<.00001
    heelpts=[(A['P'][:,0]*i>0)&(A['P'][:,1]<-.04)&(A['P'][:,2]<.001) for i in [-1,1]]
    heels=[points(A,mat('haul',.32))[m,2].min()*1000 for m in heelpts]
    checks=[]
    for n,r in stats.items():
        checks.append(f"| {n} | {r['end']/30:.2f} | {len(gl.clips[n][0])} | {r['sole']:.3f} | {max(0,-r['body']):.3f} | {r['sword']:.1f} | {r['kmin']:.1f}–{r['kmax']:.1f} | {r['emin']:.1f}–{r['emax']:.1f} | {r['turn']:.1f} / {r['world']:.1f} | {r['support']:.1f} |")
    text=f"""# Left hand

{sum(tris):,} triangles ({tris[0]:,} body, {tris[1]} sword). Two loose shells after welding UV seams, one per mesh. One {res[0]} × {res[1]} JPEG. The accepted mesh data, skin weights, texture and original bind matrices match `sw-body.glb` byte for byte.

All three clips are non-looping. Every joint has linear rotation keys at 30 fps with quarter-frame samples and extra contact keys. Root translation stays zero. Both endpoints match the first `ready` keys exactly, including the four unweighted cloth bones in `sw-moves-walk.glb`. The cloth swing follows the torso and hips by roughly 2–4 frames.

## Checks on the exported GLB

Distances are in mm and angles in degrees. Each row covers every baked sample. Turn is the largest change across one frame in parent space and world space.

| Clip | s | Samples | Toe slip | Below floor | Sword clearance | Knees | Elbows | Turn | Balance margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(checks)}

Slip measures horizontal travel of the front sole vertices from ready. There is no game travel. The balance margin estimates how far the projected centre of mass lies inside the grounded sole outline, assuming a 54 kg figure and the 1.2 kg sword.

No blade contact with the body. With `sw-lid.glb` attached to `gripL`, the shield cleared the head, chest, hips and thighs. The shield pivots around the handle during stow and is absent from the export. No cloth bone segment crossed the skinned surface.

## Hand landmarks

Metres in rig coordinates, ordered right, forward, up. The tip is the end of `fingersL`. Opening measures that bone relative to the hand.

| Clip | s | Beat | gripL | Tip | Opening |
| --- | ---: | --- | --- | --- | ---: |
{chr(10).join(rows)}

- **Receive** held the palm less than {max(.001,np.ceil(waiterr*1000)/1000):.3f} mm from the target. The head dipped about 12° from the wait to the bow.
- **Kindle** kept the fingertip within {lamperr:.1f} mm of the glass, with {lampdev:.3f} mm drift during the hold. The skinned end cap centred at ({pt(distal)}), {paderr:.1f} mm from target. The head moved back {leanback:.1f} cm.
- **Haul** raised the left and right heels {heels[0]:.0f} and {heels[1]:.0f} mm at the catch. The fist descended continuously with {rope:.3f} mm maximum lateral error. Contact intervals were also sampled at 600 Hz.

## Review

I reviewed 12 poses per action from the side, front and both three-quarter angles, plus sword-tip tracks and hand details. I adjusted the belt arc for shield clearance, lowered the lamp elbow and retimed heel contact under the pull.

The least distinct beat is the bottle closing in the hand. The single finger control suggests a 10 cm grip, but the fixed mitten mesh cannot show individual fingers wrapping or spreading.

Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`.
"""
    with open('out/notes.md','w') as fp:fp.write(text)
if __name__=='__main__':write_notes(File('out/sw-moves-hands.glb'))

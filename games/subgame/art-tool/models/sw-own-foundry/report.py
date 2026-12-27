from asset import *
from choreography import names,stops,hits
from pathlib import Path
def write_notes(gl):
    rows,checks=json.load(open('tmp/check.json'))
    assert all(not c[2] and not c[3] for c in checks),'Review the contact log before publication.'
    assert .8 in checks[3][4]['handL']
    assert max(c[0] for c in checks)<.00001
    m=gl.meshes[0]
    P,j=np.unique(m['P'],axis=0,return_inverse=True)
    graph=[set() for _ in P]
    for tri in j.reshape(-1)[m['F']]:
        for k in tri:graph[k].update(tri)
    unseen=set(range(len(P)));shells=0
    while unseen:
        shells+=1;component=[unseen.pop()]
        for k in component:
            for u in graph[k]:
                if u in unseen:unseen.remove(u);component.append(u)
    assert shells==1
    ladle,post,lead,axe=[lambda t,n=n:gl.pose(n,t) for n in names]
    def pt(f,r):return f.pos('gripR')+mount(f)@r
    a,b=[pt(ladle(t),v(0,1.30,0)) for t in [.62,.78]]
    shoe=pt(post(.72),v(0,-.45,0))
    edge=pt(axe(.60),v(0,.40,.13))
    assert abs(shoe[1]-1.2)<.001 and abs(shoe[2])<.001 and mount(post(.72))[2,1]>.99999
    h=[lead(t).pos('gripR')[2] for t in [.44,.96,1.2]]
    err=max(c[1] for c in checks)
    peaks=[]
    for i,fn in enumerate([ladle,post,lead,axe,axe]):
        lo,hi=(.72,.84) if i==4 else (stops[i][1],.72 if i==1 else hits[i][1])
        ts=np.r_[np.arange(lo,hi-.0001,1/240),hi]
        path=[fn(t).pos('gripL') if i==4 else pt(fn(t),[(0,1.3,0),(0,-.45,0),(0,1.45,0),(0,.4,.13)][i]) for t in ts]
        speed=np.linalg.norm(np.diff(path,axis=0),axis=1)/np.diff(ts)
        peaks.append(ts[speed.argmax()+1])
    lines=[
        '# Foundry • Four heavy attacks',
        '',
        f'{len(m["F"]):,} triangles · {shells} connected shell · 0 loose pieces · 1024 × 1024 embedded JPEG. The accepted geometry, normals, UVs, weights and image are unchanged. The 32 bones include the four unweighted cloth controls. Only the body ships in the GLB.',
        '',
        '## Playback checks',
        '',
        'Blender 5.1 reimported four single actions. All bones have linear keys at 30 fps with extra samples around contacts. The root remains fixed. The table covers every key and a 120 Hz interpolation pass. Slip tracks the sole pivot in world space after adding the game’s travel. Heights are minimum signed vertex heights. Turns are local over 1/30 s.',
        '',
        '| Action | Seconds | Keys per track | Slip mm | Body mm | Tool mm | Knees ° | Elbows ° | Max turn ° |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
        *rows,'',
        f'All shared endpoint rotations match the source stances. Maximum joint position error was {1000*err:.4f} mm. There are no loops. No reversed bends, tool intersections outside the hand contacts, or cloth bone segments crossing the body were found in the sampled frames.',
        '',
        '## Timing and handoff',
        '',
        f'On the attacking stroke, peak speeds occurred at {peaks[0]:.3f} s for the bowl, {peaks[1]:.3f} s for the shoe, {peaks[2]:.3f} s for the cutter, {peaks[3]:.3f} s for the axe edge and {peaks[4]:.3f} s for the second palm strike. Sampled at 240 Hz in root space.',
        '',
        f'- **Ladle** starts and ends in pole-ready. The pose locks from 0.36 to 0.50 s. The 1.30 m mark travels from {a[1]:.3f} to {b[1]:.3f} m forward at {a[2]:.3f} and {b[2]:.3f} m high between 0.62 and 0.78 s.',
        f'- **Post** holds from 0.46 to 0.60 s. At 0.72 s the upright shoe is {shoe[1]:.3f} m ahead at floor level. Replace the held timber with the stationary prop here. The hands separate and return to the body’s ready pose.',
        f'- **Cutter** holds from 0.44 to 0.60 s. Apply 0.60 m travel from 0.62 to 0.92 s. The level blade axis goes from {h[0]:.2f} m to {h[1]:.2f} m at 0.96 s and {h[2]:.2f} m at 1.20 s. The left palm supports it 0.95 m along the blade.',
        f'- **Axe** holds the upper body from 0.22 to 0.34 s while footwork begins. Apply 0.80 m travel from 0.26 to 0.52 s. The edge stops {edge[1]:.3f} m ahead at {edge[2]:.3f} m high from 0.60 to 0.76 s. The left palm contacts the wrapped back at 0.80 s.',
        '',
        '## Review',
        '',
        'I would prefer a quieter opening turn on the ladle. The required pole-ready wrist starts with the mouth down, so the bowl rolls upright during the draw. The fixed mitten shape also limits how clearly the post release reads.',
        '',
        'Rebuild with `node blender.mjs make.py`. The larger three-angle strips, Blender emission render and tool paths are in `tmp/`.'
    ]
    Path('out/notes.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':write_notes(File('out/sw-own-foundry.glb'))

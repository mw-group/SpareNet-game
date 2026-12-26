from dance import *
def report(a,rows):
    lines=['# Pendulum  /  motion checks','',
      '4,344 triangles across two connected shells, with 3,754 on the mannequin and 590 on the pendulum. One embedded 1024 × 1024 JPEG. The original mannequin UVs and all sampled body texels are unchanged. The pendulum artwork was resampled into free atlas space. The weapon is rigidly weighted to gripR.',
      '',
      '## Exported playback','',
      'All 32 joints have linear rotation tracks, with translation on hips and root fixed at the origin. I checked every key and a 120 Hz grid. Slip measures 3D drift at the planted ball of the foot after adding the specified game travel. Depth is the largest penetration of any skinned vertex. Joint turns compare successive 30 fps poses in parent space. Positive flexion means the joint bends in the intended direction.','',
      '| Action | Seconds | Keys | Slip mm | Depth mm | Knees ° | Elbows ° | Max turn ° |',
      '|---|---:|---:|---:|---:|---:|---:|---:|']
    assert len(a.names)==32 and len(a.clips)==7
    strikes=[];mismatches=[]
    for n,slip,bodylow,proplow,bends,rot,events in rows:
        clip='pendulum-'+n
        ts,data=a.clips[clip]
        assert abs(ts[-1]-clips[n])<1e-6 and len(data)==33 and (np.diff(ts)>0).all()
        for b in bends:assert min(b)>0 and max(b)<150
        assert min(bodylow,proplow)>-.01 and slip<15
        if events:print('Clearance review',n,list(events))
        def rng(x):return f'{min(x):.1f}–{max(x):.1f}'
        lines.append(f'| {clip} | {ts[-1]:.2f} | {len(ts)} | {slip:.2f} | {max(0,-bodylow,-proplow)*1000:.2f} | {rng(bends[0])} | {rng(bends[1])} | {rot:.1f} |')
        f=a.pose(clip,ts[-1])
        def compare(x,y):
            assert all(np.allclose(x.rot(k),y.rot(k),atol=1e-6) and np.allclose(x.pos(k),y.pos(k),atol=1e-6) for k in a.names)
        compare(f,stand)
        if n in ('light1','heavy'):compare(a.pose(clip,0),stand)
        if n in ('light2','light3'):compare(a.pose(clip,0),a.pose(clip[:-1]+str(int(n[-1])-1),.98))
        end=.98 if n.startswith('light') else {'heavy':.8,'fall-hit':.10,'run-hit':.828,'roll-hit':.86}[n]
        pts=np.array([disc(a.pose(clip,t)) for t in ts if t<=end])
        speeds=np.linalg.norm(np.diff(pts,axis=0),axis=1)/np.diff(ts[:len(pts)])
        j=speeds.argmax();peak=(ts[j]+ts[j+1])/2
        assert windows[n][0]<=peak<=windows[n][1]
        if n.startswith('light'):
            b=disc(a.pose(clip,.98))
            pts=[a.points(a.pose(clip,t),1) for t in np.linspace(.95,1.01,25)]
            delta=max(np.linalg.norm(x-y,axis=1).max() for x in pts for y in pts)
            assert delta<.03
            note=f'{b[0]:+.3f} m | {b[2]:.3f} m | {1000*delta:.1f} mm'
        else:note='— | — | —'
        strikes.append(f'| {n} | {peak:.3f} s | {note} |')
    lines+=['','## Timing','',
        'Speed peaks refer to the fastest keyed interval of the outgoing attack, measured at the disc centre 1.25 m along the rod. Hold drift is the largest displacement of any weapon vertex over 0.95–1.01 s. Positive lateral distance is to the wielder’s right.','',
        '| Attack | Peak speed time | Side at 0.98 s | Height at 0.98 s | Hold drift |','|---|---:|---:|---:|---:|',*strikes,'',
        'The first two sweeps cross the centreline at 0.54 s about 2.35 m ahead. At the first link the disc centre is 90° left of forward and the haft points 95° left. Light2 holds that position to 0.24 s. The heavy reaches 2.450 m forward at 1.162 m high at 0.75 s. The fall starts with 50 mm of foot clearance and touches down at 0.05 s with the disc centre 0.800 m forward.',
        '',
        'Both combo joins match all bones at 0.98 s. Light1 and heavy start at maul-ready, and every clip ends there. These are one-shot actions with no repeating loops. The third-to-first transition uses the game’s blend.',
        '',
        'No pendulum intersections outside the gripping hand, left forearm or hand crossings through the torso or legs, or cloth bone crossings through the body were detected in the sampled poses.' if not any(r[-1] for r in rows) else 'Check these remaining contacts before use. '+str([(r[0],list(r[-1])) for r in rows if r[-1]]),
        '',
        '## Art review','',
        'Three rounds of side, front and rear three-quarter strips informed the lower kneel, shorter left-side recovery and wrist adjustments. The fastest part of the heavy still feels abrupt close up. The roll recovery has only 0.22 s to get back to the shoulder.','']
    open('out/notes.md','w').write('\n'.join(lines))

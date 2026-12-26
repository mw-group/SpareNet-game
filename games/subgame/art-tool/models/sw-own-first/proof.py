"""Reprint the entire review set and numerical report from an exported animation."""
from check import *
from review import strips
from sheet import printsheet
a=Asset('out/sw-own-first.glb')
assert list(a.clips)==list(clips)
assert len(a.g['meshes'])==1 and len(a.g['skins'])==1
assert all(s['interpolation']=='LINEAR' for act in a.g['animations'] for s in act['samplers'])
tests=json.load(open('tmp/tests.json'))
notes=['# Heavy attacks','',
       f"{len(a.meshes[0]['F']):,} body triangles, {len(tests['shells'])} connected shell, one 1024 × 1024 JPEG. The mesh, skin weights and atlas are unchanged. The 32 bones include four unweighted cloth joints. The three props appear only in the renders.",'',
       '## Playback checks','',
       'Sampled the exported linear tracks at all keys and at 240 Hz. Slip measures the planted forefoot in world space after adding uniform game travel. Turn is the largest local rotation in any 1/30 s interval. Floor depth includes the visible weapon.', '',
       '| Action | Seconds | Keys per track | Slip (mm) | Floor depth (mm) | Knee bend | Elbow bend | Turn |',
       '|---|---:|---:|---:|---:|---:|---:|---:|']
extra=[]
for i,(n,d) in enumerate(clips.items()):
    r=verify(a,i)
    def ranges(b):return f'{min(b):.1f}–{max(b):.1f}°'
    depth=max(0,-min(r['bodyz']),-min(r['weaponz']))
    notes.append(f"| {n} | {d:.2f} | {len(r['ts'])} | {1000*r['slip'][0]:.2f} | {depth*1000:.2f} | {ranges(r['bends'][0])} | {ranges(r['bends'][1])} | {r['turns'].max():.1f}° |")
    assert r['held']<1e-5 and r['edgemax']<1e-5
    assert depth<.010 and r['slip'][0]<.015 and r['normal'].max()<60
    assert all(0<=min(b)<=max(b)<150 for b in r['bends'])
    def pose(t):return a.pose(n,t)
    def tip(t):return prop(pose(t),i)
    def azi(t):return degrees(atan2(*tip(t)[:2]))
    for t,u in [(0,.002),(d-.002,d)]:
        f0,f1=pose(t),pose(u)
        for m in bones:
            assert norm(f0.rot(m)-f1.rot(m))+norm(f0.pos(m)-f1.pos(m))<1e-6
    if i==0:
        extra.extend([f"- **Shears** holds from 0.14 to 0.24 s. The tip sweeps from {azi(.46):.1f}° to +{azi(.58):.1f}° in the hit window, reaching {tip(.52)[1]:.2f} m forward at 0.52 s. The radius shortens at both sides of the sweep. Peak tip speed occurs at {r['tt'][r['spd'].argmax()]:.3f} s."])
    if i==1:
        angerr=max(abs(degrees(atan2(*direction(f)[2:0:-1]))-(-90+180*(t-.6)/.52)) for f,t in zip(r['fs'],r['tt']) if .6<=t<=1.12)
        print('clock angular deviation',angerr)
        extra.append(f"- **Minute hand** holds from 0.44 to 0.60 s and 1.12 to 1.36 s. The 180° rise takes 0.52 s with at most {angerr:.2f}° deviation from constant angular speed. The tip starts {1000*tip(.52)[2]:.0f} mm above the floor. It reaches {tip(.92)[1]:.2f} m forward at {tip(.92)[2]:.2f} m height at 0.92 s and rises to {tip(1.04)[2]:.2f} m by 1.04 s. Peak tip speed occurs at {r['tt'][r['spd'].argmax()]:.3f} s. Maximum left grip error against the 240 mm offset is {max(r['err'])*1000:.2f} mm.")
        assert max(r['err'])<.01
    if i==2:
        err=norm(pose(.42).pos('gripR')-v(.25,.55,1.5))
        extra.append(f'- **Casting spike** holds from 0.18 to 0.32 s. The open grip at 0.42 s is within {max(.001,err*1000):.3f} mm of the target, 0.25 m right, 0.55 m forward and 1.50 m high. The spike is hidden until the 0.86 s pickup.')
strips(a)
printsheet(a)
problems=[(n,k) for n in clips for k in tests[n] if k.startswith(('blade','hilt','cape','skirt'))]
print('weapon and cloth contacts',problems)
notes.extend(['','The root stays fixed. All three actions return to their supplied first poses with less than 0.01 mm joint error and zero endpoint velocity. There are no loops. All four holds are static on every bone.','',*extra,''])
if not problems:
    notes.append('The triangle checks found no blade or pommel crossing the body. The cloth joint segments cleared the body in the ray tests.')
else:notes.append('Contacts flagged for review include '+', '.join(n+' '+k for n,k in problems)+'.')
notes.extend(['','## Limitations','',
 'The fixed mitten mesh makes the spike release subtle even with the fingers bone open. The greatsword fists sit above the rear hip so the full vertical blade clears the floor. The original skin folds into itself around the armpits in tight poses, including the supplied great-ready.','',
 'The timed overarm throw takes precedence over the conflicting double-push description. The game supplies both steps, the turn after the knife pass and the projectile.'])
open('out/notes.md','w').write('\n'.join(notes)+'\n')

"""Final checks against the actual binary payload, followed by the handoff notes."""
from gl import *
from flight import *
hero=GL('out/sw-moves-plumb');cord=GL('out/sw-line-moves')
records=json.load(open('tmp/numbers.json'))
assert len(records)==9
for gl in (hero,cord):
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert all(n not in gl.ids for n in ['held','sword'])
    assert all(np.all(np.isfinite(v)) for tracks in gl.an.values() for _,v in tracks.values())
for gl,ref,ids in [(hero,GL('refs/sw-moves-sword'),[0]),(cord,GL('refs/sw-plumb'),[1,2])]:
    assert np.array_equal(gl.bind,ref.bind)
    for i,j in enumerate(ids):
        for k in ['POSITION','NORMAL','JOINTS_0','WEIGHTS_0']+(['TEXCOORD_0'] if gl==hero else []):
            def read(g,m):
                return g.arr(g.g['meshes'][m]['primitives'][0]['attributes'][k])
            assert np.array_equal(read(gl,i),read(ref,j))
        assert np.array_equal(gl.mesh(i)[2],ref.mesh(j)[2])
def proper(w):return w[:3,:3]/norm(w[:3,0])
def point(n,t,index=.12):
    a=cord.world('plumb-'+n,t)[12]
    return C@(a[:3,3]+a[:3,1]*index)
def body(n,t):return hero.skin(hero.world('plumb-'+n,t),hero.mesh(0))
for n,(dur,h1,h2,*_) in clips.items():
    name='plumb-'+n
    rec=records[n]
    assert rec['root']==0 and rec['grip']<10 and rec['slip']<15 and rec['low']>=-10
    assert rec['line']<=3.00001 and rec['turn'][0]<60.0
    for q in ['start','finish']:assert rec[q][0]<1e-5 and rec[q][1]<.15
    for q in ['knees','elbows']:assert rec[q][0]>=0 and rec[q][1]<=150
    assert not rec['cloth'] and not rec['bodyhits'],(n,rec)
    assert all('handR' in k or 'fingersR' in k for k in rec['hits']),(n,rec['hits'])
    for t in [catches[n],dur]+([0] if n!='fall-hit' else []):
        w=cord.world(name,t);loc=cord.local(name,t)
        for i in range(2,13):
            assert np.allclose(np.linalg.norm(loc[i][:3,:3],axis=0),.1,atol=1e-5)
            assert norm(w[i,:3,3]-w[2,:3,3])<.00001
    ts=np.r_[np.arange(0,dur-.00001,1/30),dur];wm=[cord.local(name,t) for t in ts]
    rec['ropeTurn']=max(angle(proper(x[i]).T@proper(y[i])) for x,y,t in zip(wm,wm[1:],ts) for i in cord.j if t+1/30<=h1+1e-6 or t>=h2-1e-6)
    assert rec['ropeTurn']<=60
    if n not in ('kill','backstab'):
        speed=np.linalg.norm(np.diff([point(n,t,.248 if n=='fall-hit' else .12) for t in np.arange(0,dur,.005)],axis=0),axis=1)
        rec['peak']=.005*(speed.argmax()+.5)
        assert h1<=rec['peak']<=h2
    else:
        aim=v(0,1.1,1.) if n=='kill' else v(0,1.,1.2)
        rec['drift']=max(norm(point(n,t,.248)-aim) for t in np.linspace(h1,h2,200))*1000
        assert rec['drift']<1
    print(name, 'max weapon turn outside hits',round(rec['ropeTurn'],2), 'peak',rec.get('peak','hold'))
air=body('fall-hit',0)[:,2].min()*1000
kneeler=body('roll-hit',0);knee=C@hero.world('plumb-roll-hit',0)[hero.ids['shinR'],:3,3]
knee_gap=kneeler[np.linalg.norm(kneeler-knee,axis=1)<.115,2].min()*1000
pts=point('fall-hit',.05,.248)
maxdrift=max(records[n]['drift'] for n in ['kill','backstab'])
def triangle(g,m):return len(g.mesh(m)[2])
def pair(p):return '–'.join(f'{v:.1f}' for v in p)
doc=f"""# Plumb  /  motion notes

| File | Skin | Triangles | Connected shells |
|---|---|---:|---:|
| sw-moves-plumb.glb | sw-human · 32 joints | {triangle(hero,0)} | 1 |
| sw-line-moves.glb | sw-line · 12 joints | {triangle(cord,0)+triangle(cord,1)} ({triangle(cord,0)} line + {triangle(cord,1)} bob) | 2 |

Shells counted after joining coincident UV splits. Both files contain the same 1024 × 1024 JPEG. The sources had different atlases, so I fitted the two weapon UV bands into unused parts of the mannequin atlas. Body UVs and decoded RGB match the reference, including an 8 px border. Positions, normals, indices, weights and inverse binds match the supplied meshes.

Play each pair together at the same local origin. Both roots stay at zero. The engine supplies travel and the external `held` mesh. At rest and on catches the ten line links and bob have local scale 0.1 with all their origins at the right grip. The falling start has the short line out.

## Export checks

All tracks have linear keys on a 30 fps timeline with subframes. I checked every key, halfway between keys and every full frame, {sum(rec['samples'] for rec in records.values()):,} samples in all. Slip is maximum displacement at the planted forefoot after adding the specified game travel. Floor is the lowest skinned vertex relative to ground. Grip is the gap from gripR to line0. Joint bends are signed. Turn columns show the largest local change per frame, including cloth on the hero and excluding the hit interval on the line.

| Action | s | Slip mm | Floor mm | Grip mm | Knee ° | Elbow ° | Hero ° | Line ° | Peak speed at s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for n,r in records.items():
    vpeak=f"{r['peak']:.3f}" if 'peak' in r else 'hold'
    doc+=f"| plumb-{n} | {r['duration']:.2f} | {r['slip']:.2f} | {r['low']:.2f} | {r['grip']:.2f} | {pair(r['knees'])} | {pair(r['elbows'])} | {r['turn'][0]:.1f} | {r['ropeTurn']:.1f} | {vpeak} |\n"
doc+=f"""
All nine actions are one-shots. End poses and standard starts match the 28 original ready joints within 0.001 mm. Light 2 and 3 match the preceding 0.66 s catch across all 32 joints. The run opens in push-off, the roll with the right knee {knee_gap:.1f} mm above ground and the fall with the feet {air:.1f} mm up. No loop seams apply.

The longest deployed cord measures {max(r['line'] for r in records.values()):.3f} m along the links. Blender triangle tests found contact only at the gripping hand. Cloth centre lines cleared the legs and back beyond the 22 mm attachment zone.

## Contact

Cast distances use the middle of the weight, 120 mm from its suspension ring. Sweeps use the root as centre. Floor and close strikes use the point.

- Light 1, light 3 and run reach {point('light1',.43)[1]:.2f}, {point('light3',.53)[1]:.2f} and {point('run-hit',.39)[1]:.2f} m ahead at 0.43, 0.53 and 0.39 s.
- Light 2 sweeps −80° to +60° at 3.00 m. Heavy sweeps +170° to −170° at 3.20 m. Roll sweeps +70° to −60° at 2.90 m and 0.27 m high.
- Fall reaches {pts[1]:.3f} m ahead and {1000*pts[2]:.1f} mm above ground at 0.05 s. The two held thrusts stay within {maxdrift+.001:.3f} mm of the requested points.

I reviewed three rounds of 12-pose strips from the side, front and rear quarter. I changed the close-strike recovery, the low sweep clearance and the pivot and rewind. The heavy rewind is still the hardest part to read at phone size. Two shrinking turns fit into about eight frames.

Rebuild with `node blender.mjs make.py`. The three-view review sheets are in `tmp/final0.png` through `tmp/final2.png`.
"""
open('out/notes.md','w').write(doc)

"""Rebuild the visual and numeric reports from the finished animation file."""
import os,sys,subprocess
os.makedirs('tmp',exist_ok=True)
def compile_local():
    if not os.path.exists('tmp/proj.so') or os.path.getmtime('tmp/proj.so')<os.path.getmtime('screen.c'):
        subprocess.run(['clang','-shared','-O3','-fPIC','screen.c','-o','tmp/proj.so'],check=True,
                       env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
compile_local()
from report import *
from sheet import make_sheet,strips

def topology(m):
    P,F,W,U=meshes[m]
    ps,j=np.unique(P,axis=0,return_inverse=True)
    f=j.ravel()[F]
    e=np.sort(np.stack([f,np.roll(f,-1,axis=1)],axis=-1).reshape(-1,2),axis=1)
    edges,ct=np.unique(e,axis=0,return_counts=True)
    assert (ct==2).all()
    ids=np.arange(len(ps))
    def root(a):
        while ids[a]!=a:
            ids[a]=ids[ids[a]]
            a=ids[a]
        return a
    for a,b in edges:ids[root(a)]=root(b)
    return len(F),len(set(root(i) for i in range(len(ps))))
def write_report(results):
    link,stats,impacts,loops,ranges=results
    geom=[topology(m) for m in range(2)]
    image=view(g['images'][0]['bufferView'])
    a=image.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',image,a+5)==(1024,1024)
    assert link<1e-5 and max(e[0] for e in loops.values())<.001
    assert min(s[0] for s in stats.values())>=-15 and max(s[1] for s in stats.values())<20
    assert ranges.min()>0 and ranges.max()<150
    for n,(lo,hi) in hits.items():assert lo<=impacts[n][0]*30<=hi
    for n,ts in [('spew',[(24,1.2),(37.5,1.2)]),('shed',[(14,.94)]),('retch',[(21,1),(42,.8),(63,.6),(78,.4)])]:
        times,vals=bank[n]
        for t,s in ts:
            for j in ('belly1','belly2','belly3'):
                assert abs(vals[np.where(times==t)[0][0],J.index(j),7:]-s).max()<.000001
    size=sum(x[0] for x in geom)
    count=sum(int(t*4+1) for t in clips.values())
    rows=['# Swallower of Weights · Heavy','',
        f'15 new clips, 30 fps, linear interpolation with extra samples during fast changes. All 35 joints are keyed. The root retains its bind transform.',
        '',
        f'**Preserved asset** — {geom[0][0]:,} heavy and {geom[1][0]:,} light triangles ({size:,} total). Each shape has {geom[0][1]} closed shells after welding UV splits, one body and {geom[0][1]-1} accessory pieces. One embedded 1024 × 1024 JPEG. Compared the mesh buffers, texture, skin, inverse binds, nodes and materials against the source. All are unchanged.',
        '',
        '**Playback** — Use heavy through frame 77 of `retch`, then switch to light at frame 78 (2.60 s). The engine supplies forward travel, facing, the stream, the loose weight and the hero. The sheet previews a rightward half turn over the three steps in `notice`. The source contains both shapes in one scene. Enable one at a time.',
        '',
        '## Runtime checks','',
        f'Checked {count:,} samples at quarter-frame spacing after reading back the GLB. The worst planted-point displacement was {max(s[1] for s in stats.values()):.2f} mm. The greatest floor penetration was {-min(s[0] for s in stats.values()):.2f} mm. Limits are 20 mm and 15 mm.',
        '',
        'Measured sole points during support, the toe pivot during heel lift and the heel in the seated holds. Added 2.4 m of linear travel at 1.05–1.40 s in `bellyfall` and 1 m at 0.90–1.25 s in `gulp`. In `notice` support is measured in place. The engine’s turn curve is unspecified.',
        '',
        '| Clip | Length (s) | Slip (mm) | Below floor (mm) | Arm / lower leg crossings¹ |',
        '|---|---:|---:|---:|---:|']
    for n,t in clips.items():
        floor,slip,arms,legs=stats[n]
        rows.append(f'| {n} | {t/30:.2f} | {slip:.2f} | {max(0,-floor):.2f} | {arms} / {legs} |')
    rows.extend(['','¹ Number of samples with triangle intersections against the trunk. Tested the upper arms below the shoulder seam, forearms, hands, shins below the knee fold and feet. Excluded shared joint folds and loose accessories.',
        '',
        f'Signed flexion stayed positive. Knees ranged from {ranges[:,0].min():.2f}° to {ranges[:,0].max():.2f}° and elbows from {ranges[:,1].min():.2f}° to {ranges[:,1].max():.2f}°. Neither hinge reversed.',
        '',
        f'All specified junctions, including the sweep branch at frame 37.5, matched within {max(.001,link*1000):.3f} mm. Both loops close with less than 0.001 mm/frame difference in incoming and outgoing vertex velocity. Each pauses briefly at the join.',
        '',
        '## Peak strike speed','',
        'World-space displacement of the striking surface centroid, measured over each quarter frame. Times indicate interval midpoints.',
        '',
        '| Clip | Surface | HIT (s) | Peak (s) | m/s |','|---|---|---:|---:|---:|'])
    for (n,(lo,hi)),label in zip(hits.items(),['Front belly','Right glove','Right glove','Left foot','Mouth','Right glove']):
        t,speed=impacts[n]
        rows.append(f'| {n} | {label} | {lo/30:.2f}–{hi/30:.2f} | {t:.4f} | {speed:.2f} |')
    rows.extend(['','## Art review','',
        'I checked 12 evenly spaced samples per clip from the front, side and above the hero, plus black warning silhouettes. Revisions separated the fingers around the scale, cleared the sweep and seated poses, and let the sleeves drop at the light change.',
        '',
        '**Limitations** — The painted mouth still reads as a small opening, especially at phone size. The rig has a jaw but no cheek or lip controls. The scale, including its needle, tilts as a single piece. The hands brace outside the knees where the heavy belly prevents a flatter grip.',
        '',
        '## Rebuild','','Run `node blender.mjs make.py proof` and then `python3 review.py` from the project folder. The Blender project and larger inspection strips stay in `tmp/`.'])
    with open('out/notes.md','w') as f:f.write('\n'.join(rows)+'\n')
if __name__=='__main__':
    write_report(checkall(strict=True))
    make_sheet()
    strips()

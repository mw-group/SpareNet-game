"""Run with python3 finish.py after node blender.mjs make.py."""
from inspect_set import *
from sheet import deliver
stats=json.loads(Path('tmp/counts.json').read_text())
bands={}
details=[]
summary={}
edge_data={}
limits=[(260,24),(140,20),(150,20),(20,2),(70,24),(60,4),(64,18),(320,40),(130,30),(110,24),(70,16),(40,12)]
assert sorted('sw-'+n+suffix for n in names for suffix in ('','-far'))==sorted(stats)
assert {v.stem for v in out.glob('*.glb')}==set(stats)
for name,cap in zip(names,limits):
    info,bins=report(name)
    bands[name]=bins
    for k,(nt,ns,boundary) in enumerate(info):
        n=name+('-far' if k else '')
        p,u=read(n)
        assert [nt,ns,len(boundary)]==stats['sw-'+n]
        assert not hits(p) and nt<=cap[k]
        edge_data[n]=boundary
        raw=(out/('sw-'+n+'.glb')).read_bytes()
        size=struct.unpack_from('<I',raw,12)[0]
        d=json.loads(raw[20:20+size])
        assert len(d['materials'])==len(d['meshes'])==len(d['nodes'])==len(d['images'])==len(d['textures'])==1
        assert set(d['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert d['meshes'][0]['name']=='hard' and d['materials'][0]['name']=='set'
        assert d['images'][0]['mimeType']=='image/jpeg'
        assert d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
        assert not {'skins','animations','cameras'}&set(d)
        jac=np.linalg.pinv(p[:,1:]-p[:,:1])@(u[:,1:]-u[:,:1])
        sv=np.linalg.svdvals(jac)
        stretch=np.max(sv[:,0]/sv[:,1])
        assert stretch<1.501 and u.min()>0 and u.max()<1024
        summary[n]=dict(image_sha256=hashval,triangles=nt,shells=ns,boundary_edges=len(boundary),
            max_uv_stretch=float(stretch),bounds=[p.min((0,1)).tolist(),p.max((0,1)).tolist()])
    details.append('| sw-%s | %d | %d | %d | %d |'%(name,info[0][0],info[1][0],info[0][1],info[1][1]))
def rim(n,k,val):
    return {frozenset((a[:k]+a[k+1:],b[:k]+b[k+1:])) for a,b in edge_data[n] if a[k]==val and b[k]==val}
for suf in ('','-far'):
    rope='rope'+suf
    assert rim(rope,2,0)==rim(rope,2,10)==rim('knot'+suf,2,5)==rim('rope',2,0)
    assert len(rim(rope,2,0))==9
    assert rim('line'+suf,0,-2)==rim('line'+suf,0,2)==rim('line',0,-2)
    for k in range(2):assert rim('deck'+suf,k,-1)==rim('deck'+suf,k,1)==rim('deck',0,1)
Path('tmp/checked.json').write_text(json.dumps(dict(files=summary,projections=bands),indent=2))
g=bands['gable']
memo=f'''# Dropfields II

Each of the 24 GLBs contains the same {len(jpeg):,}-byte 1024 × 1024 JPEG. I extracted each image buffer and compared its bytes and SHA-256 with `refs/drop.jpg`. All 24 matched.

`{hashval}`

| Stem | Triangles | Far triangles | Shells | Far shells |
|---|---:|---:|---:|---:|
'''+'\n'.join(details)+f'''

Shells count connected pieces after welding identical positions. The deck has separate top and bottom skins. The rope, knot, line and deck rims match exactly at their joins.

The unlit gable averages {g[0][1]} front and {g[1][1]} back. Its far version averages {g[0][2]} and {g[1][2]}. These are mean RGB values over covered pixels on a 0–255 scale.

## Remaining compromises

- At 45 m the gable tapers at the edges and the window becomes a solid shutter panel. The table keeps two supports and the plot becomes mostly string. The mattress seams merge and the mirror arch squares off.
- The 85% silhouette target fails in some views of the table, plot, mirror, growth marks, knot and measuring line. The mat and deck lose edge-on coverage. The far mat has no thickness.
- I treated the table height as including its crockery. Its surface is 0.70 m high and the jug reaches 0.839 m. The crate lid leans out to x = 1.789 m. A tonal seam remains where rope lengths meet.
- Reused atlas crops share UV space. The existing artwork does not leave an independent eight-pixel gutter around every crop.

## Rebuild

Run `node blender.mjs make.py`, then `python3 finish.py` from the project folder. The latter reads only the exported geometry and embedded artwork for the sheet. It also writes per-file measurements to `tmp/checked.json`. Use `node blender.mjs make.py verify` for an independent Blender import and Workbench proof.
'''
(out/'notes.md').write_text(memo)
distance_test()
deliver()

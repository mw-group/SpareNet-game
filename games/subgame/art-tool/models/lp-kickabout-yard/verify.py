"""Check the serialized GLBs, then write the handoff report from the measured data."""
from pathlib import Path
from io import BytesIO
from itertools import combinations
import json
import numpy as np
from PIL import Image
from examine import parse,parts
from checks import overlaps,borders,nn

def bounds(a):
    return np.stack((np.min(a,axis=0),np.max(a,axis=0)))
def describe(bb):
    return ' to '.join('(' + ', '.join(('%0.5f'%v).rstrip('0').rstrip('.') for v in q)+')' for q in bb)
def inspect(folder,name):
    g,b,a=parse(f'{folder}/{name}.glb')
    result={}
    for node in g['nodes']:
        assert not ({'translation','rotation','scale','matrix','children'} & set(node))
        mesh=g['meshes'][node['mesh']]
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0]
        ids=a(p['indices']).reshape(-1,3)
        pos=a(p['attributes']['POSITION']).astype(float)
        mat=g['materials'][p['material']]
        key=(node['name'],mesh['name'],mat['name'])
        result[key]=(pos,ids)
        if folder=='out':
            assert 'targets' not in p and 'weights' not in mesh
            assert p.get('mode',4)==4
            assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
            uv=a(p['attributes']['TEXCOORD_0'])
            normals=a(p['attributes']['NORMAL'])
            assert np.isfinite(pos).all() and uv.min()>=0 and uv.max()<=1
            assert abs(nn(normals)-1).max()<1e-4
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
            assert len(g['textures'])==1 and g['textures'][0]['source']==0
            assert not g.get('extensionsUsed') and not g.get('cameras')
            assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
            jpg=b(g['images'][0]['bufferView'])
            assert jpg==Path('tmp/ClosingTime.jpg').read_bytes()
            assert Image.open(BytesIO(jpg)).size==(2048,2048)
    return result
def goals(pos):
    # Verify four uprights and crossbars against the reference in glTF X,Y,Z.
    found=[]
    x,y,z=pos.T
    for sign in [-1,1]:
        for end in [-1,1]:
            q=pos[(abs(x-sign*11)<.10)&(abs(z-end*1.71)<.08)&(y>1.04)&(y<1.53)]
            found.append(bounds(q[:,[0,2]]).mean(axis=0))
        beam=pos[(abs(x-sign*11)<.10)&(abs(z)<1.56)&(y>1.62)]
        found.append([bounds(beam)[...,1].mean(),0])
    return np.array(found)
def verify():
    limits={'yard':60560,'ball':6660}
    headline=[]
    rows=[]
    for name,limit in limits.items():
        ref,out=(inspect(folder,name) for folder in ['refs','out'])
        assert list(ref)==list(out)
        nt=ns=0
        tri=[]
        for key,(p,f) in out.items():
            q,rf=ref[key]
            n=len(parts(p,f))
            nt+=len(f)
            ns+=n
            tri.append(p[f])
            target=bounds(q)
            actual=bounds(p)
            delta=np.abs(actual-target).max()
            assert delta<.00001, (key,actual,target)
            node,mesh,mat=key
            if node=='ball':
                assert n==1
                assert len(f)==2*(len(np.unique(p,axis=0))-2)
            if node=='ring':
                assert np.allclose(goals(q),goals(p),atol=.001)
            if node=='stones':
                assert sorted(map(tuple,p))==sorted(map(tuple,q))
            rows.append(f'| {node} | {mesh} | {mat} | {len(f):,} | {n} | {describe(actual)} |')
        assert nt<=limit
        tri=np.concatenate(tri)
        assert nn(tri-np.roll(tri,1,axis=1)).min()>.01
        assert not borders(tri)
        hits=list(overlaps(tri))
        assert not hits, hits[:5]
        headline.append(f'| {name}.glb | {nt:,} / {limit:,} | {ns} |')
    charts=json.load(open('tmp/atlas.json'))['uv']
    spacing=min(max(x-X-W,X-x-w,y-Y-H,Y-y-h) for (x,y,w,h),(X,Y,W,H) in combinations(charts.values(),2))
    assert spacing>=8
    assert Image.open('out/sheet.png').width==1600
    notes=f"""# After closing

| Asset | Triangles / limit | Loose shells |
| --- | ---: | ---: |
{chr(10).join(headline)}

One shared 2048 × 2048 base-color JPEG, embedded byte-for-byte in both files under the room allowance. Painted swatches repeat, with {spacing} px between separate atlas regions. Shell counts weld UV and normal splits at coincident positions.

## Export checks

Compared both GLBs with their files in `refs/`. All object, mesh and material names match. Both use identity transforms and the same (0, 0, 0) origin as the originals, at pitch level for the yard and at the center of the ball. Bounds below match both versions within 0.01 mm, in glTF X, Y, Z metres with Y up.

| Object | Mesh | Material | Triangles | Shells | Bounds |
| --- | --- | --- | ---: | ---: | --- |
{chr(10).join(rows)}

The floor corners match exactly. The four goalpost centers and both crossbar heights match within 1 mm. No overlapping near-parallel faces found in the 5 mm test. Normals and UVs are present, with no vertex colors, morphs, cameras, lights or Draco.

## Art notes

The sunset repeats in pairs of windows. The painted fish have less depth than the fruit at low viewing angles. The ball’s baked highlights turn with it.

Rebuild with `node blender.mjs make.py`. The sheet uses unlit renders of the reimported GLBs.
"""
    Path('out/notes.md').write_text(notes)
    print(notes)
if __name__=='__main__':verify()

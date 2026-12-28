"""Read the two separate binaries and verify rig identity and asset limits."""
from inspectrig import read,acc
import json
import numpy as np
from collections import Counter
from pathlib import Path
def components(tris):
    tree={}
    def find(k):
        tree.setdefault(k,k)
        while tree[k]!=k:
            tree[k]=tree[tree[k]]
            k=tree[k]
        return k
    for a,b,c in tris:
        for x,y in [(a,b),(a,c)]:tree[find(x)]=find(y)
    return len(set(find(x) for x in tree))
def summary():
    a,b=read('refs/sp-moves.glb')
    j,blob=read('out/sp-dog.glb')
    def names(j):
        return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    assert names(a)==names(j)
    assert j['nodes']==a['nodes']
    assert np.array_equal(acc(j,blob,j['skins'][0]['inverseBindMatrices']),acc(a,b,a['skins'][0]['inverseBindMatrices']))
    def clips(j,blob):
        d={}
        for clip in j['animations']:
            sam=clip['samplers']
            t=[acc(j,blob,s['input']) for s in sam]
            d[clip['name']]=round(float(max(v.max() for v in t)-min(v.min() for v in t)),5),max(map(len,t))
        return d
    source=clips(a,b); export=clips(j,blob)
    assert source==export
    for act1,act2 in zip(a['animations'],j['animations']):
        assert act1['channels']==act2['channels']
        assert len(act1['samplers'])==len(act2['samplers'])
        for s,t in zip(act1['samplers'],act2['samplers']):
            assert s.get('interpolation')==t.get('interpolation')
            for k in ['input','output']:assert np.array_equal(acc(a,b,s[k]),acc(j,blob,t[k]))
    assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
    offset=j['bufferViews'][j['images'][0]['bufferView']]['byteOffset']
    from PIL import Image
    from io import BytesIO
    atlas=Image.open(BytesIO(blob[offset:]))
    assert atlas.format=='JPEG' and atlas.size==(1024,1024)
    joint={}
    from atlas import raster
    coverage=np.zeros((1024,1024),int)
    assert len(j['meshes'])==2 and j['materials'][1]['name']=='team'
    merged=[];vertices={};counts=[];islands=[]
    for mesh in j['meshes']:
        p=mesh['primitives'][0]
        assert 'targets' not in p
        values={k:acc(j,blob,i) for k,i in p['attributes'].items()}
        assert set(values)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
        assert np.max(abs(values['WEIGHTS_0'].sum(1)-1))<1e-6
        assert np.all((values['TEXCOORD_0']>=0)&(values['TEXCOORD_0']<=1))
        assert np.allclose(np.linalg.norm(values['NORMAL'],axis=1),1,atol=1.e-4)
        lookup=np.array([vertices.setdefault(tuple(pt),len(vertices)) for pt in values['POSITION']])
        for vertex,bones,weight in zip(lookup,values['JOINTS_0'],values['WEIGHTS_0']):
            pair=tuple(bones),tuple(weight)
            assert joint.setdefault(vertex,pair)==pair
        idx=acc(j,blob,p['indices']).reshape(-1,3)
        _,x,y,bary=raster(values['TEXCOORD_0'][idx]*1024,1024)
        interior=bary.min(1)>.00001
        np.add.at(coverage,(y[interior],x[interior]),1)
        assert coverage.max()<=1
        tri=lookup[idx]
        counts.append(len(tri));merged.extend(tri);islands.append(components(tri))
    edges=Counter(tuple(sorted((x,y))) for a,b,c in merged for x,y in [(a,b),(b,c),(c,a)])
    assert set(edges.values())=={2} and len(merged)<=5500
    all_shells=components(merged)
    print('Geometry',counts,'shells',islands,'welded',all_shells,'motions',len(source))
    hits=json.load(open('tmp/depth.json'))
    cases={}
    for key,no,vertex,triangle,normal,depth in hits:
        if depth>20 and depth>cases.get(key,(0,0))[0]:cases[key]=(depth,no)
    examples=", ".join(f"`{k}` F{cases[k][1]:02} (~{cases[k][0]/10:.1f} cm)" for k in ['glad','walk','sad-2'] if k in cases)
    head=f"""# Biscuit · Snowball Fight

{len(merged):,} triangles in total. `body` has {counts[0]:,} and `team` has {counts[1]:,}. Both use the same 1024 × 1024 JPEG with unlit base colour. The atlas has 11 px between chart boxes.

After joining UV splits by position, `body` has {islands[0]} continuous shell and `team` has {islands[1]} (scarf and pompom). Their matching boundaries form {all_shells} closed surface when welded across materials. The leather keeper joins the collar to the back of the neck. No lining is hidden underneath.

The sheet shows the neutral wool multiplied by tomato red and teal. No snowball is included in the character.

## Motion review

I reviewed all 21 actions and checked all {sum(t[1] for t in export.values())} sampled frames for intersections. The rest mesh passes. Some poses exceed the 2 cm limit, including paw contact with the ear, tail and muzzle. Approximate depths from the surface check include {examples}. Elbows and knees pinch in extreme poses, and blinks leave a narrow slit.

## File comparison

I read `refs/sp-moves.glb` and `out/sp-dog.glb`. All {len(names(j))} joint names, their order, rest transforms, hierarchy and inverse bind matrices match. The 21 action names, channel targets, timestamps and sampled values match exactly at 30 fps.

| Action | Reference (s) | Dog (s) | Samples |
| --- | ---: | ---: | ---: |
"""
    for key,(d,n) in source.items():head+=f'| {key} | {d:.1f} | {export[key][0]:.1f} | {n} |\n'
    head+='\n### Matching bones in skin order\n\n'+', '.join('`'+k+'`' for k in names(j))+'.\n'
    head+='\n### Rebuild\n\nRun `python3 make.py` here. It runs `node blender.mjs make.py` for the model, texture, rig and unlit renders, then assembles the sheet with Pillow.\n'
    Path('out/notes.md').write_text(head)
if __name__=='__main__':summary()

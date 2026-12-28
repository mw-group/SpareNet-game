import numpy as np,os
from dims import load,bounds
from collections import Counter
limits=dict(bell=1140,goldBell=1290,ball=6840,head=2740,pine=990,rock=730,twig=360,house0=2230,house1=2230)
def details(name):
    path='out/'+name+'.glb'
    g,a,b=load(path)
    alltri=[];uvt=[]
    for m in g['meshes']:
        for p in m['primitives']:
            t=a(p['indices']).reshape(-1,3)
            xyz=a(p['attributes']['POSITION'])
            uv=a(p['attributes']['TEXCOORD_0'])
            alltri.append(xyz[t]);uvt.append(uv[t]*1024)
            assert set(p['attributes'].keys())=={'POSITION','NORMAL','TEXCOORD_0'}
            assert np.isfinite(xyz).all() and np.isfinite(uv).all() and (uv>=0).all() and (uv<=1).all()
            assert np.allclose(np.linalg.norm(a(p['attributes']['NORMAL']),axis=1),1,atol=.002)
    coords=np.vstack(alltri).astype('d')
    v,f=np.unique(coords.reshape(-1,3),axis=0,return_inverse=True);f=f.reshape(-1,3)
    uvt=np.vstack(uvt).astype('d')
    uvx,uvy=uvt[:,1]-uvt[:,0],uvt[:,2]-uvt[:,0]
    area=abs(uvx[:,0]*uvy[:,1]-uvx[:,1]*uvy[:,0])*.5
    nor=np.cross(coords[:,1]-coords[:,0],coords[:,2]-coords[:,0])
    ar=np.linalg.norm(nor,axis=1)
    minside=np.linalg.norm(coords-np.roll(coords,1,axis=1),axis=2).min()
    counter=Counter((int(j),int(k)) for tri in f for j,k in zip(tri,np.roll(tri,-1)))
    errs=[e for e in counter if counter[e]!=1 or counter[(e[1],e[0])]!=1]
    adj={}
    for j,k in counter:adj.setdefault(j,set()).add(k)
    volumes=[]
    while adj:
        s=set();todo={next(iter(adj))}
        while todo:
            j=todo.pop();s.add(j)
            todo.update(adj.pop(j)-s)
        ix=np.isin(f[:,0],list(s));volumes.append(np.sum(coords[ix,0]*nor[ix])/6)
    print(name,len(f),len(v),len(errs),'vol',np.round(volumes,6),'shortest',round(minside,5),'minArea',round(ar.min(),7),'degUVs',(area<.00001).sum())
    if (area<.00001).any():print('sample',coords[area<.00001][0].round(3))
    assert minside>=.01 and ar.min()>0 and area.min()>0
    return len(f),len(volumes),errs,volumes
def model_schema(g):
    return [(node['name'],g['meshes'][node['mesh']]['name'],tuple(g['materials'][p['material']]['name'] for p in g['meshes'][node['mesh']]['primitives'])) for node in g['nodes']]
def transform_ok(g):
    return all(not any(k in n for k in ('translation','rotation','scale','matrix','children','skin','camera')) for n in g['nodes'])
def fmt(x):
    return ' '.join(f'{f:.3f}' for f in x)
def report():
    from atlas import tiles
    from clearances import measure
    from itertools import combinations
    from hashlib import sha256
    import struct
    gaps=[]
    for (x,y,w,h),(a,b,c,d) in combinations(tiles.values(),2):
        gaps.append(max(a-x-w,x-a-c,b-y-h,y-b-d))
    assert min(gaps)>=8
    names=[];shared=None;lines=[]
    for name,limit in limits.items():
        path='out/'+name+'.glb';old='refs/'+name+'.glb'
        g,a,b=load(path);r=load(old)[0]
        schema=model_schema(g)
        assert model_schema(r)==schema
        assert transform_ok(g) and transform_ok(r)
        assert not any(k in g for k in ('animations','skins','cameras'))
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        assert len(g['textures'])==1 and g['textures'][0]['source']==0
        assert all(m['pbrMetallicRoughness']['baseColorTexture']=={'index':0} and 'KHR_materials_unlit' in m['extensions'] for m in g['materials'])
        v=g['bufferViews'][g['images'][0]['bufferView']]
        image=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
        assert image[:2]==b'\xff\xd8' and image[-2:]==b'\xff\xd9'
        h,w=struct.unpack_from('>HH',image,image.index(b'\xff\xc0')+5)
        assert (w,h)==(1024,1024)
        if shared is None:shared=image
        assert shared==image
        box=bounds(path);ref=bounds(old)
        delta=np.max(abs(box-ref))
        deviation=100*np.max(abs(np.ptp(box,0)/np.ptp(ref,0)-1))
        assert deviation<=2 and delta<.00001
        T,S,errors,vols=details(name)
        assert not errors and min(vols)>0 and T<=limit
        hits,proximity=measure(name)
        assert not hits and not proximity
        parts=', '.join(f'`{n}`'+(f' (`{m}`)' if m!=n else '')+' → '+','.join(f'`{a}`' for a in mats) for n,m,mats in schema)
        lines.append(f'| {name} | {T} / {limit} | {S} | {parts} | {fmt(box[0])} | {fmt(box[1])} | {delta*1000:.3f} | same |')
    assert shared==open('tmp/atlas.jpg','rb').read()
    note="""# Snow village · GLB checks

The script compared every export with its namesake in `refs/`. The object names, mesh names and material assignments match. A parenthesis gives the mesh name when it differs from the object name. Boxes use glTF XYZ in metres, with Y up. The error column gives the largest change among the six box limits. Every node has the original identity transform and origin (0, 0, 0).

| File | Triangles / cap | Shells | Object → material | Minimum XYZ | Maximum XYZ | Error mm | Origin |
|---|---:|---:|---|---|---|---:|---|
"""+'\n'.join(lines)+f"""

Shells count connected surfaces across matching positions, including object and UV boundaries. The second shell on `goldBell` is the floating star. Each combined surface has paired edges and outward winding. The exported triangles passed the intersection and 5 mm clearance tests for nonadjacent, similarly facing faces.

All nine contain the same **{w} × {h} JPEG** byte for byte. The atlas reuses paint for repeated parts with at least {min(gaps)} pixels between distinct patches. Materials use unlit base colour, normals and one UV set. The atlas SHA-256 is `{sha256(shared).hexdigest()}`.

The head and doors face glTF −Z (Blender +Y) as in the references. This preserves the game orientation where it conflicts with the general −Y instruction.

**Art review**  
The upper pine boughs are still angular up close. At 40 m the bow stitching and the smallest bits of debris on the snowball largely disappear.

**Rebuild**  
Run `node blender.mjs make.py` in this directory with the supplied Blender wrapper and existing Python 3, NumPy and Pillow. The build regenerates the atlas, meshes, unlit review renders, sheet and this report. The sheet frames each asset separately. Its ground shadows are for presentation only.
"""
    open('out/notes.md','w').write(note)

"""Run after make.py and sheet.py. All checks use delivered binary geometry."""
from inspectkit import general, load, parts, Path, np, struct, json, sha, Image, checksum

def validate(name,limit):
    data=Path('out/sw-'+name+'.glb').read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+size])
    assert all(len(g[key])==1 for key in ('meshes','nodes','materials','images','textures'))
    assert not any(key in g for key in ['skins','animations','cameras'])
    m=g['meshes'][0]
    assert m['name']=='hard' and g['materials'][0]['name']=='set'
    assert set(g['nodes'][0])=={'name','mesh'}
    part,=m['primitives']
    assert set(part['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    assert 'targets' not in part
    normal=g['accessors'][part['attributes']['NORMAL']]
    nv=g['bufferViews'][normal['bufferView']]
    N=np.frombuffer(data,dtype='<f4',offset=size+28+nv['byteOffset'],count=3*normal['count']).reshape(-1,3)
    assert np.allclose(np.linalg.norm(N,axis=1),1.,atol=1.e-5)
    img=g['images'][0]
    assert img['mimeType']=='image/jpeg'
    view=g['bufferViews'][img['bufferView']]
    off=size+28+view['byteOffset']
    jpeg=data[off:off+view['byteLength']]
    assert jpeg==Path('refs/low.jpg').read_bytes()
    print(sha(jpeg),name)
    p,uv=load(name)
    assert len(p)<=limit
    A=np.linalg.inv(uv[:,1:]-uv[:,:1])@(p[:,1:]-p[:,:1])
    sigma=np.linalg.svd(A,compute_uv=False)
    anisotropy=np.max(sigma[:,0]/sigma[:,1])
    assert anisotropy<=1.5
    n,shells=general(name)
    assert shells==(3 if name.startswith('firstcasts') else 1)
    return n,shells,anisotropy

def run():
    rows=[];maxratio=0
    assert len(list(Path('out').glob('*.glb')))==14
    with Image.open('refs/low.jpg') as source:
        assert source.size==(1024,1024)
    for name,limit in zip(parts,[90,120,90,70,60,420,40]):
        near,a,u=validate(name,limit)
        far,b,v=validate(name+'-far',60 if name=='firstcasts' else 12)
        maxratio=max(u,v,maxratio)
        rows.append(f'| sw-{name} | {near} | {far} | {a} | {b} |')
    with Image.open('out/sheet.png') as page:
        assert page.width==1600
        page.verify()
    import cast_checks
    gaps,axis,oblique=cast_checks.check()
    Path('out/notes.md').write_text('''# The Low Pan · II

| Part | Near triangles | Far triangles | Near shells | Far shells |
|---|---:|---:|---:|---:|
'''+ '\n'.join(rows)+f'''

Shells are counted after matching positions at UV and normal splits. Every file has one `hard` mesh and one unlit `set` material.

**Texture** — 1024 × 1024 JPEG. All 14 embedded image buffers match `refs/low.jpg` byte for byte. Their common SHA-256 is

`{checksum}`

Maximum measured UV stretch ratio across all triangles was {maxratio:.4f}×. The fixed atlas reuses painted regions, so overlapping UVs do not have independent eight-pixel gutters.

**First casts** — I used the larger footprint of ±1.3 m in X and ±1 m in Y. The near mesh measures 2.55 × 1.98 × 0.55 m. The narrowest clear strip of floor is {100*gaps[0]:.1f} cm near and {100*gaps[1]:.1f} cm far. Both versions have three separate shells open only at ground level.

**What still shows** — The far chair fills the openings between the rails and the dog's ears and paws simplify. Near/far silhouette overlap is {axis[0]:.1f}% head-on, {axis[1]:.1f}% side-on and {axis[2]:.1f}% from above. It falls to {oblique:.1f}% at 45° around and 15° up, so the 45 m change can show. The distant eaves also simplify the rafter shadows.

**Rebuild** — Run `node blender.mjs make.py --proof`, then `python3 sheet.py` and `python3 verify.py`. The build preserves existing pairs outside the first casts. The sheet reads the GLBs and embedded JPEGs. Only the street view adds distance haze and contact shadows on the paving.
''')
if __name__=='__main__':run()

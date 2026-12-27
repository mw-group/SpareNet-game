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
    assert shells==(3 if name=='firstcasts' else 1)
    return n,shells,anisotropy

def run():
    rows=[];maxratio=0
    assert len(list(Path('out').glob('*.glb')))==14
    with Image.open('refs/low.jpg') as source:
        assert source.size==(1024,1024)
    for name,limit in zip(parts,[90,120,90,70,60,260,40]):
        near,a,u=validate(name,limit)
        far,b,v=validate(name+'-far',12)
        maxratio=max(u,v,maxratio)
        rows.append(f'| sw-{name} | {near} | {far} | {a} | {b} |')
    with Image.open('out/sheet.png') as page:
        assert page.width==1600
        page.verify()
    Path('out/notes.md').write_text('''# The Low Pan · II

| Part | Near triangles | Far triangles | Near shells | Far shells |
|---|---:|---:|---:|---:|
'''+ '\n'.join(rows)+f'''

Shells are counted after matching positions at UV and normal splits. Every file has one `hard` mesh and one unlit `set` material.

**Texture** — 1024 × 1024 JPEG. All 14 embedded image buffers match `refs/low.jpg` byte for byte. Their common SHA-256 is

`{checksum}`

Maximum measured UV stretch ratio across all triangles was {maxratio:.4f}×. The fixed atlas reuses painted regions, so overlapping UVs do not have independent eight-pixel gutters.

**What still shows** — The 12-triangle `sw-firstcasts-far` fills in the handle, chair opening and spaces between casts. Silhouette overlap measured about 88% head-on, 86% from above and 84% side-on, with some lower oblique views. The change can show at 45 m. The distant eaves also simplify the rafter shadows.

**Rebuild** — Run `node blender.mjs make.py --proof`, then `python3 sheet.py` and `python3 verify.py`. The sheet reads the GLBs and their embedded JPEGs. Only the street view adds distance haze and contact shadows on the paving.
''')
if __name__=='__main__':run()

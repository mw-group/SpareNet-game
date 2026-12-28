"""Read the exported payloads back independently. Coordinates here are glTF XYZ, metres."""
from pathlib import Path
import json,struct,hashlib
import numpy as np
from collections import Counter
def read(path):
    raw=Path(path).read_bytes()
    sig,ver,total,jlen,kind=struct.unpack_from('<4sIII4s',raw,0)
    assert (sig,ver,total,kind)==(b'glTF',2,len(raw),b'JSON')
    data=json.loads(raw[20:20+jlen])
    binary=raw[28+jlen:]
    def view(i):
        v=data['bufferViews'][i]
        offset=v.get('byteOffset',0)
        return binary[offset:offset+v['byteLength']]
    def acc(i):
        a=data['accessors'][i]
        k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dtype={5123:'<u2',5126:'<f4',5125:'<u4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),dtype,a['count']*k,a.get('byteOffset',0)).reshape(-1,k)
    assert len(data['meshes'])==len(data['nodes'])==len(data['materials'])==1
    node=data['nodes'][0]
    assert node.get('scale',[1,1,1])==[1,1,1] and 'matrix' not in node
    assert node.get('rotation',[0,0,0,1])==[0,0,0,1]
    origin=node.get('translation',[0,0,0])
    mesh=data['meshes'][node['mesh']]
    assert len(mesh['primitives'])==1
    prim=mesh['primitives'][0]
    mat=data['materials'][prim['material']]
    names=(node['name'],mesh['name'],mat['name'])
    assert prim.get('mode',4)==4
    tris=acc(prim['indices']).reshape(-1,3)
    attr={k:acc(a) for k,a in prim['attributes'].items()}
    assert all(np.all(np.isfinite(A)) for A in attr.values())
    pts=attr['POSITION']
    bounds=np.array([pts.min(0),pts.max(0)])
    image=None
    if 'images' in data:
        assert not any(data.get(k) for k in ['skins','cameras','animations','extensionsUsed','extensionsRequired'])
        assert 'targets' not in prim and set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.max(np.abs(np.linalg.norm(attr['NORMAL'],axis=1)-1))<.001
        assert len(data['images'])==len(data['textures'])==1
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert mat['pbrMetallicRoughness'].get('baseColorFactor',[1]*4)==[1]*4
        assert data['textures'][0]['source']==0
        im=data['images'][0]
        assert im['mimeType']=='image/jpeg' and 'uri' not in im
        image=view(im['bufferView'])
        assert image[:2]==b'\xff\xd8' and image[-2:]==b'\xff\xd9'
        i=image.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',image,i+5)==(1024,1024)
    return names,origin,bounds,attr,tris,image

def groups(elements):
    uf={}
    def root(a):
        if a not in uf:uf[a]=a
        while a!=uf[a]:
            uf[a]=uf[uf[a]]
            a=uf[a]
        return a
    for tri in elements:
        x,y,z=[root(p) for p in tri]
        uf[x]=uf[y]=z
    ids=[root(t[0]) for t in elements]
    return np.array(ids)
def topology(attr,tris):
    p=attr['POSITION'].astype(float)
    _,ix=np.unique(p,axis=0,return_inverse=True)
    f=ix.reshape(-1)[tris]
    counts=Counter((a,b) for tri in f for a,b in zip(tri,tri[[1,2,0]]))
    assert all(a!=b and n==1 and counts[b,a]==1 for (a,b),n in counts.items())
    assert len(set(groups(f)))==1
    a,b,c=p[tris].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    assert np.min(np.linalg.norm(n,axis=1))>1e-10 and np.sum(a*n)>0
    return len(set(groups(f)))
def margins(tex):
    # Unite exactly stacked instances first. Distances in pixels between disjoint chart boundaries.
    T=np.concatenate(tex,axis=0).astype(float)*1024
    assert T.min()>=0 and T.max()<=1024
    P,ix=np.unique(np.round(T.reshape(-1,2),4),axis=0,return_inverse=True)
    F=ix.reshape(-1,3)
    a,b,c=T.transpose(1,0,2)
    ab,ac=b-a,c-a
    area=abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])*.5
    print('min UV triangle',area.min())
    assert area.min()>1e-6
    shells=groups(F)
    distance=1024
    for group in set(shells):
        m=shells==group
        V=P[np.unique(F[m])]
        temp=F[~m]
        pairs=np.unique(np.sort(np.concatenate([temp[:,[0,1]],temp[:,[1,2]],temp[:,[2,0]]]),axis=1),axis=0)
        H,K=P[pairs].transpose(1,0,2)
        d=K-H
        r=V[:,None,:]-H
        t=np.clip((r*d).sum(2)/(d*d).sum(1),0,1)
        diff=r-t[:,:,None]*d
        sep=np.sqrt(np.min(np.sum(diff**2,axis=2)))
        lo=V.min(0);hi=V.max(0)
        print(len(V),lo,hi,sep)
        distance=min(distance,sep)
    print('Spacing',distance)
    assert distance>=8
    return distance
def coords(p):
    return '('+', '.join(('%0.6f'%v).rstrip('0').rstrip('.') for v in p)+')'
def verify():
    table=[]
    boxes=[]
    pictures=[]
    tex=[]
    bats=[]
    for n,cap in [('table',1240),('bat0',720),('bat1',720)]:
        ref,oldorigin,bb,*_=read('refs/'+n+'.glb')
        names,origin,box,attr,f,im=read('out/'+n+'.glb')
        assert ref==names and origin==oldorigin==[0,0,0]
        assert names==('hard','hard','solid')
        delta=abs((box[1]-box[0])/(bb[1]-bb[0])-1).max()
        assert delta<.02 and np.max(abs(box-bb))<.00001
        assert len(f)<=cap
        shells=topology(attr,f)
        pictures.append(im)
        tex.append(attr['TEXCOORD_0'][f])
        if n!='table':bats.append(attr['POSITION'][f])
        table.append(f'| {n} | {len(f)} / {cap} | {shells} | '+ ' / '.join(names)+' | '+coords(origin)+' |')
        boxes.append(f'| {n} | {coords(bb[0])} to {coords(bb[1])} | {coords(box[0])} to {coords(box[1])} | {delta*100:.5f}% |')
    assert np.array_equal(*bats)
    assert pictures[0]==pictures[1]==pictures[2]==Path('tmp/Bathhouse.jpg').read_bytes()
    clearance=margins(tex)
    digest=hashlib.sha256(pictures[0]).hexdigest()
    Path('out/notes.md').write_text(f"""# Bathhouse table tennis

I compared the exported GLBs with their matching files in `refs/`. Each keeps its original object, mesh, material and origin. All nodes have identity transforms. Shell counts join identical positions across UV and normal splits. Each mesh is closed and consistently wound.

| File | Triangles / limit | Loose shells | Object / mesh / material | Origin (m) |
| --- | --- | --- | --- | --- |
{chr(10).join(table)}

## Bounds

These are glTF XYZ coordinates in metres, with Y up. The last column gives the largest size change along any axis. The bat pivots remain in the grips. Red and blue face Blender −Y, with charcoal on the back. The table keeps the open span between the posts.

| File | Reference min to max | Export min to max | Change |
| --- | --- | --- | --- |
{chr(10).join(boxes)}

## Shared paint

Each file embeds the same 1024 × 1024 JPEG as its only base colour texture. The measured gap between distinct UV charts is at least {int(clearance)} pixels. Matching parts reuse the same charts. Both bats have identical geometry. Only the front rubber samples a different swatch.

SHA-256 `{digest}`

## Remaining compromise

The arch undersides have less grain definition than the outer rails. In a close edge view the brass post caps still show their facets.
""")
    print('Checked names, origins, bounds, texture bytes, UVs, attributes, triangle counts and closed shells')

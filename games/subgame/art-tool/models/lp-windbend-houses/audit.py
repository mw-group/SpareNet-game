"""Check exported streams on disk, including the position seams shared by different materials."""
import numpy as np,json,struct,collections,hashlib
from inspect_refs import glb
limits=dict(house=480,farm=250,cabin=290,hut=340,shed=450,shrine=230,lighthouse=580,pump=250)
def read(file):
    j,get=glb(file)
    assert all({*n}=={'name','mesh'} for n in j['nodes'])
    parts=[]
    for n in j['nodes']:
        m=j['meshes'][n['mesh']]
        p=m['primitives'][0]; attrs=p['attributes']
        assert m['name']==n['name'] and len(m['primitives'])==1
        xyz=get(attrs['POSITION']).astype(float)
        pos=xyz[:,[0,2,1]]*[1,-1,1]
        ids=get(p['indices']).reshape(-1,3)
        pts=pos[ids]
        uvs=None
        if 'NORMAL' in attrs:
            assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
            normal=get(attrs['NORMAL'])[ids]
            uvs=get(attrs['TEXCOORD_0'])[ids].astype(float)*1024
            assert uvs.min()>0 and uvs.max()<1024
            assert abs(np.linalg.norm(normal,axis=2)-1).max()<.0001
            true=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
            true/=np.linalg.norm(true,axis=1)[:,None]
            assert np.min(np.sum(normal[:,0]*true[:,[0,2,1]]*[1,1,-1],axis=1))>.9999
        parts.append((n['name'],j['materials'][p['material']]['name'],pts,uvs))
    return j,parts
def imagefile(file,j):
    dat=open(file,'rb').read()
    assert len(j['images'])==len(j['textures'])==1 and j['images'][0]['mimeType']=='image/jpeg'
    assert all(m['pbrMetallicRoughness']['baseColorTexture']==dict(index=0) for m in j['materials'])
    b=j['bufferViews'][j['images'][0]['bufferView']]
    i=struct.unpack_from('<I',dat,12)[0]+28+b['byteOffset']
    im=dat[i:i+b['byteLength']]
    start=max(im.find(b'\xff\xc0'),im.find(b'\xff\xc2'))
    assert start>0
    h,w=struct.unpack_from('>HH',im,start+5)
    assert w==h==1024
    return hashlib.sha256(im).hexdigest()
def bbox(a):
    return np.array([a.reshape(-1,3).min(0),a.reshape(-1,3).max(0)])
def names(parts):return [(n,mat) for n,mat,*_ in parts]
def inspect(key,parts):
    from mathutils.bvhtree import BVHTree
    T=np.concatenate([p[2] for p in parts])
    UV=np.concatenate([p[3] for p in parts])
    v,tr=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
    tr=tr.reshape(-1,3)
    edge=collections.defaultdict(list)
    links=[set() for _ in T]
    for i,t in enumerate(tr):
        for a,b in zip(t,np.roll(t,-1)):
            edge[tuple(sorted((a,b)))].append((i,a<b))
    openedges=[];issues=[]
    for e,l in edge.items():
        if len(l)==1:openedges.append(e);continue
        if len(l)!=2 or l[0][1]==l[1][1]:issues.append(('winding/manifold',e))
        a=l[0][0];b=l[1][0];links[a].add(b);links[b].add(a)
    for a,b in openedges:
        if max(v[a,2],v[b,2])>.001:issues.append(('open seam',v[[a,b]]))
    todo=set(range(len(T)));shells=[]
    while todo:
        part=[todo.pop()]
        for x in part:
            for other in links[x]&todo:
                todo.remove(other);part.append(other)
        shells.append(len(part))
    tree=BVHTree.FromPolygons(v.tolist(),tr.tolist(),all_triangles=True)
    for i,j in tree.overlap(tree):
        if i<j and not set(tr[i]).intersection(tr[j]):issues.append(('cross',i,j,T[i],T[j]))
    for i,uv in enumerate(UV):
        det=abs(np.linalg.det(uv[1:]-uv[0]))
        if det<.0001:issues.append(('UV',i,T[i],uv))
    lengths=np.linalg.norm(T-np.roll(T,1,axis=1),axis=2)
    shortest=lengths.min()
    heights=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/lengths.max(axis=1)
    assert heights.min()>.01
    from proximity import compare_surfaces
    issues.extend([('surface clearance',e) for e in compare_surfaces(T)])
    from atlas import boxes
    # Every triangle must stay within one padded chart.
    counts=np.zeros(len(UV))
    for x,y,w,h in boxes.values():
        counts+=(((UV>=[x,y])&(UV<=[x+w,y+h])).all(axis=2).all(axis=1))
    assert (counts==1).all()
    assert shortest>.01
    print(key,len(T),shells,'faults',collections.Counter(e[0] for e in issues))
    with open('tmp/'+key+'-test.txt','w') as f:
        for e in issues:print(*e,file=f)
    return len(shells),len(issues),shortest
def components(part):
    groups=[]
    for tri in part[2]:
        edges={tuple(sorted((tuple(tri[i-1]),tuple(tri[i])))) for i in range(3)}
        for old in list(groups):
            if old&edges:
                groups.remove(old)
                edges|=old
        groups.append(edges)
    return len(groups)
def check():
    from atlas import boxes
    for key,(x,y,w,h) in boxes.items():
        for key2,(l,t,a,b) in boxes.items():
            if key!=key2:assert max(l-x-w,x-l-a,t-y-h,y-t-b)>=8
    md=[];sha=set();faults=0
    for key,limit in limits.items():
        ref,orig=read('refs/'+key+'.glb')
        name='out/'+key+'.glb'
        j,parts=read(name)
        sha.add(imagefile(name,j))
        assert names(parts)==names(orig)
        assert [m['name'] for m in ref['materials']]==[m['name'] for m in j['materials']]
        assert j['nodes']==ref['nodes']
        assert len(j['meshes'])==len(parts)==len(j['nodes'])
        assert not any(k in j for k in ('cameras','extensions','animations','skins'))
        assert not any('targets' in pr for m in j['meshes'] for pr in m['primitives'])
        if len(parts)>1:
            assert components(parts[1])==components(orig[1])
        T=np.concatenate([p[2] for p in parts])
        b0=bbox(np.concatenate([p[2] for p in orig]))
        b1=bbox(T)
        delta=np.abs((b1[1]-b1[0])/(b0[1]-b0[0])-1)*100
        assert delta.max()<2 and len(T)<=limit
        shells,issues,small=inspect(key,parts)
        faults+=issues
        def box(b):return ' → '.join('('+', '.join('%.3f'%x for x in row)+')' for row in b)
        md.append([key,len(T),limit,shells,box(b0),box(b1),'%.3f%%'%delta.max(),len(parts),round(small,3),[components(p) for p in parts]])
    assert len(sha)==1
    json.dump(md,open('tmp/measures.json','w'),indent=2)
    return md,sha.pop(),faults

def report():
    data,digest,issues=check()
    assert issues==0
    with open('out/notes.md','w') as f:
        f.write("""# Windbend roadside set

All eight GLBs passed comparison with their matching files in `refs/`. Every origin is unchanged at (0, 0, 0). Each mesh and node name matches, as does its material assignment. All transforms are identity.

| Model | Triangles / limit | Shells | hard / hard-light shells | Meshes and materials | Largest axis change |
|---|---:|---:|---:|---|---:|
""")
        for key,n,limit,ns,a,b,change,parts,shortest,counts in data:
            labels='`hard` → `solid`'
            if parts==2:labels+=' · `hard-light` → `lit_shine`'
            f.write(f"| {key} | {n} / {limit} | {ns} | {counts[0]} / {counts[1] if parts==2 else '–'} | {labels} | {change} |\n")
        f.write("""
Shells count edge-connected surfaces after joining matching positions across UV and material seams. The two orange trees in pots and the cabin barrel stand separately. Glazing fills openings. The lantern joins the lighthouse cap to the tower. Ground-contact bottoms are open.

## Bounds

Blender XYZ in metres, minimum → maximum, rounded to 1 mm. Changes above use the unrounded dimensions. The house retains its +Y awning. The other fronts face −Y. All files use glTF +Y up.

| Model | Reference | Export |
|---|---|---|
""")
        for key,n,limit,ns,a,b,*_ in data:f.write(f"| {key} | {a} | {b} |\n")
        f.write(f"""
## Texture and checks

All files embed the same 1024 × 1024 base-colour JPEG at quality 98. The atlas has 10 px between painted regions. SHA-256 of the embedded bytes is `{digest}`.

Checked triangle limits, normal direction, UV area and padding, surface intersections and spacing. No vertex colours, compression extensions, lights, cameras or shape keys. The sheet uses emission renders of the exported GLBs. Contact shadows belong to the sheet.

## Trade-offs

The pump uses eight vanes in place of ten. Its legs still get faint at 150 m. I used four porch posts on the cabin to keep the doorway clear. The repeating shutters and vents are easiest to spot close to the back walls.

Rebuild with `node blender.mjs make.py` from this directory. Source paintings and the prompts used with the built-in image tool are in `paint/`. Run `node blender.mjs make.py look skip angles` for the extra inspection views.
""")

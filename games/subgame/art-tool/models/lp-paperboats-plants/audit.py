from studio import *
from collections import Counter,defaultdict
from mathutils.geometry import closest_point_on_tri,intersect_line_line,intersect_point_line
from mathutils.bvhtree import BVHTree
def tri_distance(p,q):
    best=1e6
    for a,b in [(p,q),(q,p)]:
        for u in a: best=min(best,(closest_point_on_tri(u,*b)-u).length)
    for u,v in zip(p,p[1:]+p[:1]):
        for a,b in zip(q,q[1:]+q[:1]):
            hit=intersect_line_line(u,v,a,b)
            if hit and 0<=intersect_point_line(hit[0],u,v)[1]<=1 and 0<=intersect_point_line(hit[1],a,b)[1]<=1:
                best=min(best,(hit[0]-hit[1]).length)
    return best
def geometry(d,f):
    # match seams using exact positions. A UV split is not a loose shell.
    mapping={}
    vid=[mapping.setdefault(tuple(p),len(mapping)) for p in d['POSITION']]
    v=[Vector(p) for p in mapping]
    faces=np.asarray(vid)[f].tolist()
    edges=Counter()
    adj=defaultdict(set)
    normals=[]
    tri=[]
    for t in faces:
        p,q,r=[v[i] for i in t]
        tri.append([p,q,r])
        n=(q-p).cross(r-p)
        assert n.length>1e-8
        normals.append(n.normalized())
        for a,b in zip(t,t[1:]+t[:1]):
            edges[(a,b)]+=1
            adj[a].add(b)
    assert all(c==1 and edges[(b,a)]==1 for (a,b),c in edges.items())
    components=[]
    while adj:
        cc=set()
        todo=[next(iter(adj))]
        while todo:
            i=todo.pop()
            if i not in cc:
                cc.add(i)
                todo.extend(adj.pop(i))
        components.append(cc)
    tree=BVHTree.FromPolygons(v,faces,all_triangles=True)
    intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j])]
    bad=[]
    x=np.array(tri)
    lo=x.min(1)-.005001
    hi=x.max(1)
    for i,p in enumerate(tri):
        candidates=np.where(np.all((lo[i]<hi)&(lo<hi[i]),1))[0]
        for j in candidates:
            if i>=j or not set(faces[i]).isdisjoint(faces[j]):continue
            ds=tri_distance(p,tri[j])
            if ds<.004999:bad.append((faces[i],faces[j],round(ds,6),round(normals[i].dot(normals[j]),4)))
    uv=d['TEXCOORD_0'][f]
    u=(uv[:,1]-uv[:,0])*1024
    w=(uv[:,2]-uv[:,0])*1024
    print('shells',len(components),'min edge',round(min((v[a]-v[b]).length for a,b in edges),5),'min uv area', round(float(abs(u[:,0]*w[:,1]-u[:,1]*w[:,0]).min()/2),2), 'intersections',intersections[:2],'closer than 5mm',len(bad),bad[:3])
    return len(components),intersections,bad
def check():
    import hashlib
    import atlas
    jpeg=Path('tmp/garden.jpg').read_bytes()
    digest=hashlib.sha256(jpeg).hexdigest()
    assert jpeg[:2]==b'\xff\xd8'
    regions=atlas.rect
    for k,(x,y,w,h) in regions.items():
        assert x>=0 and y>=0 and x+w<=1024 and y+h<=1024
        for l,(a,b,c,r) in regions.items():
            if k!=l:assert x+w<=a or a+c<=x or y+h<=b or b+r<=y
    lines=['# Paperboats · Garden pond','',
        'All nine exports use the same 1024 × 1024 base colour JPEG. Repeated petals, blades and leaflets reuse painted regions. Distinct regions have 11 px of UV clearance. The GLBs use unlit colour, with no vertex colours.','',
        '## Export checks','',
        'Each row compares a decoded GLB with its matching reference. Bounds are in metres in glTF X, Y, Z order with Y up. Box error is the largest absolute difference across all six limits. Shells count closed surfaces after welding UV seams at identical positions.','',
        '| File | Tris / max | Shells | Object and mesh | Materials | Min | Max | Box error | Origin |',
        '|---|---:|---:|---|---|---|---|---:|---|']
    def fmt(a):return ', '.join(f'{v:.4f}' for v in a)
    for k in names:
        ref,_,rd,rf=readglb('refs/'+k+'.glb')
        out,buf,d,f=readglb('out/'+k+'.glb')
        assert out['nodes']==ref['nodes'] and len(out['nodes'])==1
        node=out['nodes'][0]
        assert set(node)=={'name','mesh'}
        assert len(out['meshes'])==1
        mesh=out['meshes'][0]
        assert mesh['name']==ref['meshes'][0]['name']==node['name']
        assert [m['name'] for m in out['materials']]==[m['name'] for m in ref['materials']]
        assert len(mesh['primitives'])==1 and mesh['primitives'][0]['material']==ref['meshes'][0]['primitives'][0]['material']==0
        assert len(f)<=limits[k] and set(d)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.allclose(np.linalg.norm(d['NORMAL'],axis=1),1,atol=1e-5)
        assert len(out['images'])==len(out['textures'])==1 and out['images'][0]['mimeType']=='image/jpeg'
        view=out['bufferViews'][out['images'][0]['bufferView']]
        off=view['byteOffset']
        assert buf[off:off+view['byteLength']]==jpeg
        p=d['POSITION']
        assert len(np.unique(f))==len(p)
        if k=='flower0':basev=p;basef=f
        if k.startswith('flower'):assert np.array_equal(p,basev) and np.array_equal(f,basef)
        lo,hi=p.min(0),p.max(0)
        delta=max(abs(lo-rd['POSITION'].min(0)).max(),abs(hi-rd['POSITION'].max(0)).max())
        assert delta<1e-6
        # Every texture triangle must fit a single padded rectangle.
        xy=d['TEXCOORD_0'][f]*1024
        bb0,bb1=xy.min(1),xy.max(1)
        good=np.zeros(len(f),dtype=bool)
        for x,y,w,h in regions.values():
            good|=np.all(bb0>=[x+5.49,y+5.49],1)&np.all(bb1<=[x+w-5.49,y+h-5.49],1)
        assert good.all()
        print(k,end=' ')
        shells,hits,bad=geometry(d,f)
        assert not hits and not bad
        # Independent round trip with Blender's glTF importer
        clear()
        result=bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+k+'.glb'))
        assert 'FINISHED' in result
        ob,=bpy.context.scene.objects
        assert ob.type=='MESH' and ob.name==node['name'] and not ob.data.shape_keys
        assert len(ob.data.polygons)==len(f) and ob.matrix_world==Matrix.Identity(4)
        assert ob.data.materials[0].name==ref['materials'][0]['name']
        assert ob.data.uv_layers.active and not ob.data.color_attributes
        imgs=[n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(imgs)==1 and tuple(imgs[0].size)==(1024,1024)
        mats=', '.join(m['name'] for m in out['materials'])
        lines.append(f"| {k}.glb | {len(f)} / {limits[k]} | {shells} | {node['name']} ✓ | {mats} ✓ | {fmt(lo)} | {fmt(hi)} | {delta:.6f} | 0, 0, 0 ✓ |")
    lines+=['','All nine files passed reimport in Blender. Object and mesh names, material names and face assignments match. The reference flowers and clover list an unused `solid` slot. Every face on those plants uses `wax`. All node transforms are identity. No intersections or gaps below 5 mm were found between triangles without a shared vertex.','',
        'The JPEG bytes match in every file. SHA-256 `'+digest+'`.','',
        '## Art review','',
        'The daisy petals share a brush pattern that repeats up close. Some grass tips still show facets in profile. The small mushroom sits higher at the root, as in the reference.','',
        'Rebuild with `node blender.mjs make.py`.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')

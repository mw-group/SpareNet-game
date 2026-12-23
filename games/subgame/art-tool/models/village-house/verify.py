"""Check the actual game files on disk, including welds across UV seams."""
import struct, json, math, collections
def verify(filename, distant):
    with open(filename,'rb') as f:raw=f.read()
    magic,version,total,n=struct.unpack_from('<4sIII',raw)
    assert (magic,version,total)==(b'glTF',2,len(raw))
    g=json.loads(raw[20:20+n])
    assert not any(k in g for k in ('animations','cameras','skins'))
    assert g.get('extensionsUsed',[])==['KHR_materials_unlit']
    nodes=g['nodes']
    assert len(nodes)==(1 if distant else 2)
    assert set(x['name'] for x in nodes)==({'hard'} if distant else {'hard','hard-light'})
    assert len(g['textures'])==len(g['images'])==1
    assert g['images'][0]['mimeType']=='image/png'
    def buf(i):
        bv=g['bufferViews'][i]
        return 28+n+bv.get('byteOffset',0),bv
    off,_=buf(g['images'][0]['bufferView'])
    assert struct.unpack_from('>II',raw,off+16)==((256,256) if distant else (1024,1024))
    def read(i):
        a=g['accessors'][i]
        start,v=buf(a['bufferView'])
        fmt='<'+{'VEC3':'fff','VEC2':'ff'}.get(a['type'],{5123:'H',5125:'I',5121:'B'}.get(a['componentType'],''))
        stride=v.get('byteStride',struct.calcsize(fmt))
        return [struct.unpack_from(fmt,raw,start+a.get('byteOffset',0)+j*stride) for j in range(a['count'])]
    def shells(ts):
        nbr=collections.defaultdict(set)
        for tri in ts:
            for i,p in enumerate(tri):
                nbr[p].add(tri[i-1]);nbr[tri[i-1]].add(p)
        left=set(nbr)
        count=0
        while left:
            count+=1
            todo={left.pop()}
            while todo:
                more=nbr[todo.pop()]&left
                left-=more;todo.update(more)
        return count
    all_faces=[]
    for nd in nodes:
        assert set(nd)=={'mesh','name'}
        mesh=g['meshes'][nd['mesh']]
        assert mesh['name']==nd['name']
        assert len(mesh['primitives'])==1
        pr=mesh['primitives'][0]
        assert 'targets' not in pr and pr.get('mode',4)==4
        mat=g['materials'][pr['material']]
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert (mat['name']=='lit_shine')==(nd['name']=='hard-light')
        attrib=pr['attributes']
        assert set(attrib)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert all(abs(math.sqrt(sum(t*t for t in normal))-1)<.001 for normal in read(attrib['NORMAL']))
        assert all(0<u<1 and 0<v<1 for u,v in read(attrib['TEXCOORD_0']))
        pts=read(attrib['POSITION'])
        if nd['name']=='hard-light':
            reference=set([(x,y,2.8) for x in (1.07,1.87) for y in (1.05,1.95)]+[(x,y,-2.8) for x in (-.4,.4) for y in (1.05,1.95)]+[(3.6,y,z) for z in (-.4,.4) for y in (1.05,1.95)])
            assert set(tuple(round(a,4) for a in p) for p in pts)==reference
        ids=[i[0] for i in read(pr['indices'])]
        tris=[tuple(pts[idx] for idx in ids[i:i+3]) for i in range(0,len(ids),3)]
        assert len(set(frozenset(t) for t in tris))==len(tris)
        all_faces+=tris
        print(filename,nd['name'],len(tris),'triangles',shells(tris),'loose shells')
        assert shells(tris)==(3 if nd['name']=='hard-light' else 1)
    assert len(all_faces)<=(165 if distant else 2500)
    assert shells(all_faces)==1
    edges=collections.Counter((t[i-1],p) for t in all_faces for i,p in enumerate(t))
    assert max(edges.values())==1
    boundary=[(a,b) for a,b in edges if (b,a) not in edges]
    assert (not boundary) if distant else (boundary and all(a[1]==b[1]==-1 for a,b in boundary))
    shortest=min(math.dist(a,b) for a,b in edges)
    assert shortest>=.06
    print(filename,len(all_faces),'total triangles,',len(boundary),'open edges, min edge',round(shortest,5))
for far_lod in (False,True):verify('out/village-house'+('-far' if far_lod else '')+'.glb',far_lod)

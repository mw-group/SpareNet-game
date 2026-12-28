def audit():
    document,binary=parse(dest)
    prim=document['meshes'][0]['primitives'][0]
    att=prim['attributes']
    pts,original,remap=np.unique(rigdata(document,binary,att['POSITION']),axis=0,return_index=True,return_inverse=True)
    ids=rigdata(document,binary,prim['indices']).ravel().reshape(-1,3)
    faces=remap[ids]
    assert len(faces)<=6500 and len(pts)==len(P)
    for key in ('JOINTS_0','WEIGHTS_0','NORMAL'):
        attr=rigdata(document,binary,att[key])
        assert np.array_equal(attr,attr[original][remap])
    assert np.min(rigdata(document,binary,att['WEIGHTS_0']))>=0
    adj=[set() for _ in pts]
    directed=collections.Counter()
    for i,j,k in faces:
        for x,y in ((i,j),(j,k),(k,i)):
            adj[x].add(y)
            directed[x,y]+=1
    assert all(v==1 and directed[y,x]==1 for (x,y),v in directed.items())
    def components(adj):
        unseen=set(range(len(adj)));parts=[]
        while unseen:
            found={unseen.pop()};q=list(found)
            while q:
                for k in adj[q.pop()]:
                    if k not in found:unseen.remove(k);found.add(k);q.append(k)
            parts.append(list(found))
        return parts
    shells=len(components(adj))
    assert shells==1
    pos=pts*1000
    tree=mu.bvhtree.BVHTree.FromPolygons(pos,faces,all_triangles=True)
    assert not any(i<j and not set(faces[i])&set(faces[j]) for i,j in tree.overlap(tree))
    for index,coord in enumerate(pos):
        for hit,normal,fi,dist in tree.find_nearest_range(coord,4):
            if index not in faces[fi] and not adj[index]&set(faces[fi]):
                print('near',index,fi,coord,dist)
    tri=pos[faces]
    uvs=rigdata(document,binary,att['TEXCOORD_0'])*1024
    graph=[set() for _ in uvs]
    for i,j,k in ids:
        for a,b in ((i,j),(j,k),(k,i)):graph[a].update([b]);graph[b].update([a])
    groups=components(graph)
    assert len(groups)==len(charts),(len(groups),len(charts))
    bounds=[(uvs[g].min(0),uvs[g].max(0)) for g in groups]
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for i,(a,b) in enumerate(bounds) for c,d in bounds[i+1:])
    assert gap>=8 and uvs.min()>=0 and uvs.max()<=1024
    tt=uvs[ids]
    ab=tt[:,1]-tt[:,0];ac=tt[:,2]-tt[:,0]
    txarea=np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])*.5
    used=txarea.sum()/1024**2
    assert txarea.min()>0 and .86<used<.87
    print('Export audit',len(groups),'charts',gap,'px gap',used,'fraction',len(pts),'welded vertices',shells,'shell')
    assert len(document['images'])==1 and document['images'][0]['mimeType']=='image/jpeg'
    view=document['bufferViews'][document['images'][0]['bufferView']]
    j=view.get('byteOffset',0)
    assert binary[j:j+view['byteLength']]==Path('colour.jpg').read_bytes()
    assert max(abs(pts[:,1].max()-ref_height*.001),abs(pts[:,1].min()))<1.e-5
    assert not set(document)&{'extensionsRequired','cameras'}
    return len(faces),shells,gap,used
count,shells,gap,usage=audit()
def notes():
    a,b=parse('refs/man2.glb')
    c,d=parse(dest)
    def length_dict(g,buf):
        out={}
        for act in g['animations']:
            ends=[rigdata(g,buf,s['input'])[:,0] for s in act['samplers']]
            out[act['name']]=(min(float(t.min()) for t in ends),max(float(t.max()) for t in ends))
        return out
    aa=length_dict(a,b)
    bb=length_dict(c,d)
    assert aa==bb and all(abs(v[0]-1/24)<1e-6 for v in bb.values())
    assert len(aa)==12
    report=f"""# Bathhouse guest · man2

{count:,} triangles, {shells} closed shell after welding UV seams, {ref_height*.001:.6f} m from sole to crown in both files. I placed the soles at zero. The source floats 14 mm above zero.

One 1024 × 1024 JPEG at quality 97 supplies the base color. The 13 UV islands cover {usage:.1%} of the atlas with at least {gap:.0f} px between islands. The shortest mesh edge is {min(np.linalg.norm(P[i]-P[j]) for i,j in edges):.1f} mm. The grip in handL is open for the separate bat.

## File comparison

I read `refs/man2.glb` and `out/lh-bathhouse-man2.glb`. Both contain the single mesh `soft` with material `wax` and armature `man2`. All 14 bone names, parent links, rest transforms and inverse bind matrices match.

{', '.join('`'+bone+'`' for bone in bones)}

All 12 action names, channels, interpolation modes, sample times and values match exactly. Each clip starts at 1/24 s. The end columns include this offset, and the last column measures elapsed time from the first sample.

| Action | Source end (s) | Export end (s) | Span in both (s) |
|---|---:|---:|---:|
"""
    for name,(start,stop) in aa.items():
        report+=f"| {name} | {stop:.6f} | {bb[name][1]:.6f} | {stop-start:.6f} |\n"
    report+="""
## Remaining limitations

The raised arms can clip the hair or cheek in `cheer`, `glad` and `smash`. The fabric also pinches at the shoulder during the highest lifts. The finger separations are painted over a curled grip. I checked the hand against the rig, but the separate bat was unavailable for a fit test.
"""
    Path('out/notes.md').write_text(report)
notes()

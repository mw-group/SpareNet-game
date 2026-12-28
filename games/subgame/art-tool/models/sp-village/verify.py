"""Verify the binary delivery by decoding its GLB streams and welding UV splits by position."""
import json,struct,numpy as np
LIMITS={'hut':(2200,5,4,4.5),'hut-tall':(2200,4,4,6.5),'stall':(1600,2.6,2,2.6),'fence':(300,2.5,None,.8),'bridge':(900,4,1.6,1)}
def inspect(name):
    file=open('out/'+name+'.glb','rb').read()
    head,version,n,length,kind=struct.unpack_from('<4sIII4s',file)
    assert (head,version,n,kind)==(b'glTF',2,len(file),b'JSON')
    g=json.loads(file[20:20+length])
    data=file[28+length:]
    assert len(g['images'])==len(g['textures'])==len(g['nodes'])==len(g['meshes'])==1
    assert g['nodes'][0]==dict(mesh=0,name=name)
    assert g['images'][0]['mimeType']=='image/jpeg'
    assert len(data)==g['buffers'][0]['byteLength']
    def raw(i):
        desc=g['bufferViews'][i]
        at=desc['byteOffset']
        return data[at:at+desc['byteLength']]
    image=raw(g['images'][0]['bufferView'])
    assert image==open('fair.jpg','rb').read()
    assert image[:2]==b'\xff\xd8' and image[-2:]==b'\xff\xd9'
    def unpack(i):
        a=g['accessors'][i]
        return np.frombuffer(raw(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    graph={};triangles=0;edges={}
    for part in g['meshes'][0]['primitives']:
        assert set(part['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        xyz,nor,uv=[unpack(part['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0']]
        idx=unpack(part['indices']).reshape(-1,3)
        assert idx.max()<len(xyz)==len(nor)==len(uv)
        assert np.allclose(np.linalg.norm(nor,axis=1),1,atol=.0001) and 0<uv.min()<=uv.max()<1
        triangles+=len(idx)
        for tri in idx:
            t=[tuple(xyz[j]) for j in tri]
            for a,b in zip(t,t[1:]+t[:1]):
                assert a!=b and (a,b) not in edges
                graph.setdefault(a,set()).add(b)
                graph.setdefault(b,set()).add(a)
                edges[a,b]=1
    boundary=[(a,b) for a,b in edges if (b,a) not in edges and max(a[1],b[1])>-.099]
    if name=='fence':
        left={(a[1:],b[1:]) for a,b in boundary if a[0]==b[0]==-1.25}
        right={(b[1:],a[1:]) for a,b in boundary if a[0]==b[0]==1.25}
        assert len(left)==14 and left==right and len(boundary)==28
    else:assert not boundary
    pos=np.array(list(graph))
    assert abs(pos[:,1].min()+.1)<1e-5
    remaining=set(graph)
    count=0
    while remaining:
        pending={remaining.pop()}
        while pending:
            new=graph[pending.pop()]&remaining
            pending.update(new);remaining-=new
        count+=1
    assert count==1
    xyz=np.ptp(pos,axis=0)[[0,2,1]]
    limit,*dims=LIMITS[name]
    assert triangles<=limit
    for a,b in zip(xyz,dims):
        if b:assert abs(a/b-1)<=.05
    print('Verified',name,xyz,triangles,count,'shell,',len(image),'identical JPEG bytes')
    return '| '+name+' | '+str(triangles)+' / '+str(limit)+' | '+' × '.join('%.3f'%x for x in xyz)+' | '+str(count)+' |'
def verify():
    rows=[inspect(n) for n in LIMITS]
    notes="""# Snowdrop Fair

| Model | Triangles / limit | Width × depth × height (m) | Connected shells |
|---|---:|---:|---:|
"""+'\n'.join(rows)+"""

All five share the same embedded 1024 × 1024 RGB JPEG at quality 98. The unlit colour includes the light and shadows. The window areas use Honey_shine.

The bounds include the open 10 cm buried skirt. Length runs along X for the bridge and fence. Place fence origins 2.5 m apart on X to join both rail ends. Shell counts use welded positions across UV and material seams.

The steam is a solid, static curl. I would soften the roof scallops further and give the small house’s shutters more depth for close-ups.
"""
    open('out/notes.md','w').write(notes)
if __name__=='__main__':verify()

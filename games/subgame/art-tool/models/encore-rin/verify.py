# Read back the actual exported bytes; compare seams by welded positions.
import struct,json,numpy as np
from collections import Counter,defaultdict
def inspect_asset():
    raw=open('out/encore-rin.glb','rb').read()
    magic,version,total,n,j=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and total==len(raw)
    gl=json.loads(raw[20:n+20])
    def access(i):
        a=gl['accessors'][i]; b=gl['bufferViews'][a['bufferView']]
        ofs=28+n+b.get('byteOffset',0)+a.get('byteOffset',0)
        m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(raw,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=m*a['count'],offset=ofs).reshape(-1,m)
    nodes=gl['nodes'];skin=gl['skins'][0]
    names=[nodes[i]['name'] for i in skin['joints']]
    print(names)
    assert len(names)==28
    seen={};tris=[];verts=[];sums=[];uvs=[]
    for p in gl['meshes'][0]['primitives']:
        a=p['attributes']
        print(gl['materials'][p['material']]['name'],list(a),gl['accessors'][p['indices']]['count']//3)
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        w=access(a['WEIGHTS_0']);joints=access(a['JOINTS_0'])
        assert not np.any((joints==names.index('root'))&(w>0))
        assert abs(w.sum(axis=1)-1).max()<1e-4
        coords=access(a['POSITION'])
        uv=access(a['TEXCOORD_0'])
        assert np.min(uv)>0 and np.max(uv)<1
        labels=[]
        for v in coords:
            if tuple(v) not in seen:
                seen[tuple(v)]=len(verts);verts.append(v)
            labels.append(seen[tuple(v)])
        ind=access(p['indices']).reshape(-1,3)
        tris.extend(np.array(labels)[ind]);uvs.extend(uv[ind])
    print('triangles',len(tris),'seam welded vertices',len(verts))
    assert len(tris)<=9500
    durations=[access(s['input']).ravel() for s in gl['animations'][0]['samplers']]
    print('action',gl['animations'][0]['name'],min(min(i) for i in durations),max(max(i) for i in durations))
    points=np.array(verts);faces=np.array(tris)
    print('extent',points.min(0),points.max(0))
    edges=Counter();adj=defaultdict(set)
    for a,b,c in tris:
        for i,j in [(a,b),(b,c),(c,a)]:
            edges[min(i,j),max(i,j)]+=1;adj[i].add(j);adj[j].add(i)
    print('edge valence',Counter(edges.values()))
    remaining=set(adj);sizes=[]
    while remaining:
        current={remaining.pop()};count=0
        while current:
            count+=len(current)
            current=set.union(*(adj[v] for v in current))&remaining
            remaining-=current
        sizes.append(count)
    print('components',sizes)
    a,b,c=points[faces].transpose(1,0,2)
    areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    print('min area mm²',areas.min()*1e6,'degen',sum(areas<1e-12))
    a,b,c=np.asarray(uvs).transpose(1,0,2);e=b-a;f=c-a
    uvArea=abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])*.5
    print('uv',uvArea.sum(),'zero',sum(uvArea==0))
    print('jpeg bytes',gl['bufferViews'][gl['images'][0]['bufferView']]['byteLength'])
    return len(tris),len(sizes)
if __name__=='__main__':inspect_asset()

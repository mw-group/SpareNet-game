# Independent checks on the bytes in the delivery GLB
import json, struct
from collections import defaultdict
def metadata(src):
    data=Path(src).read_bytes()
    magic,version,size,jsz,kind=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and size==len(data) and kind==b'JSON' and version==2
    return json.loads(data[20:20+jsz]),data[28+jsz:]
ref,_=metadata('refs/table.glb')
glb,payload=metadata('out/lh-billiards.glb')
assert glb['nodes']==ref['nodes'] and len(glb['meshes'])==1 and glb['meshes'][0]['name']=='frame'
assert len(glb['materials'])==1 and glb['materials'][0]['name']=='frame_shine'
assert not any(k in glb for k in ('cameras','animations','extensionsUsed','skins'))
assert len(glb['textures'])==len(glb['images'])==1
assert len(glb['meshes'][0]['primitives'])==1
pr=glb['meshes'][0]['primitives'][0]
assert set(pr['attributes'])=={'TEXCOORD_0','POSITION','NORMAL'} and 'targets' not in pr
def rawview(k):
    data=glb['bufferViews'][k]
    i=data.get('byteOffset',0)
    return payload[i:i+data['byteLength']]
def access(idx):
    a=glb['accessors'][idx]
    return np.frombuffer(rawview(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape((a['count'],-1))
im=glb['images'][0]
assert im['mimeType']=='image/jpeg' and rawview(im['bufferView'])==Path('tmp/polish.jpg').read_bytes()
xyz=access(pr['attributes']['POSITION'])
norms=access(pr['attributes']['NORMAL'])
assert abs(np.linalg.norm(norms,axis=1)-1).max()<1e-5
print('glTF bounds',xyz.min(0),xyz.max(0))
assert np.allclose(xyz.min(0),ref['accessors'][0]['min']) and np.allclose(xyz.max(0),ref['accessors'][0]['max'])
tri=access(pr['indices']).reshape((-1,3))
assert len(tri)<=12000
def components(t):
    neighbors=defaultdict(set)
    for a,b,c in t:
        neighbors[a].update((b,c))
        neighbors[b].update((a,c))
        neighbors[c].update((b,a))
    seen=set(neighbors)
    parts=[]
    while seen:
        group=set([seen.pop()])
        work=list(group)
        while work:
            nxt=neighbors[work.pop()] & seen
            work.extend(nxt)
            group.update(nxt)
            seen-=nxt
        parts.append(list(group))
    return parts
welded,remap=np.unique(xyz,axis=0,return_inverse=True)
tr=remap.reshape(-1)[tri]
assert len(components(tr))==1
border=Counter((i,j) for row in tr for i,j in zip(row,row[[1,2,0]]))
assert set(border.values())=={1} and all((v,u) in border for u,v in border)
assert len(welded)-len(border)//2+len(tr)==0
print('Closed orientable shell, vertices',len(welded),'faces',len(tr))
collision=BVHTree.FromPolygons(welded.tolist(),tr.tolist(),all_triangles=True)
assert not any(i<j and set(tr[i]).isdisjoint(tr[j]) for i,j in collision.overlap(collision))
uv=access(pr['attributes']['TEXCOORD_0']).astype('d')*1024
assert uv.min()>=0 and uv.max()<=1024
coord,reindex=np.unique(uv,axis=0,return_inverse=True)
uvtri=reindex.reshape(-1)[tri]
islands=components(uvtri)
print(len(islands),'UV islands')
assert len(islands)==len(atlas)
boxes=[(coord[s].min(0),coord[s].max(0)) for s in islands]
gap=min(np.linalg.norm(np.maximum(0,np.maximum(c-b,a-d))) for i,(a,b) in enumerate(boxes) for c,d in boxes[i+1:])
assert gap>=8
a,b,c=coord[uvtri].transpose((1,0,2))
area=((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])*.5
assert min(abs(area))>0
for group in islands:
    ar=area[np.isin(uvtri[:,0],group)]
    assert min(ar)*max(ar)>0
print('minimum island gap',gap,'texels, occupancy',abs(area).sum()/1024**2)
# Check that every opening retains its specified centre, entrance radii and depth.
mm=xyz.astype(float)*1000
for sx0,sz0 in [(sgn*1292,t*657) for sgn in [-1,1] for t in [-1,1]]+[(0,701),(0,-701)]:
    dist=np.hypot(mm[:,0]-sx0,mm[:,2]-sz0)
    r0=62 if sx0 else 60
    for high,radius,count in [(-160,0,1),(-40,r0,26),(0,r0,14),(44,r0+4,14)]:
        assert ((abs(dist-radius)<.001)&(abs(mm[:,1]-high)<.001)).sum()>=count
print('All six cup centres, mouth radii and depths verified')

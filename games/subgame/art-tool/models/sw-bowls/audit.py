"""Run python3 audit.py [path-to-accepted.glb] after make.py."""
from pathlib import Path
import numpy as np
import struct,json,io,sys
from PIL import Image
def read(path):
    b=Path(path).read_bytes()
    magic,version,size,length=struct.unpack_from('<4sIII',b)
    assert magic==b'glTF' and version==2 and len(b)==size
    return json.loads(b[20:20+length]),b[length+28:]
def get_view(g,b,i):
    v=g['bufferViews'][i]
    o=v.get('byteOffset',0)
    return b[o:o+v['byteLength']]
def read_array(g,b,i):
    a=g['accessors'][i]
    return np.frombuffer(get_view(g,b,a['bufferView']),dtype={5121:'B',5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
g,b=read('out/sw-bowls.glb')
r,hero=read('refs/sw-hero.glb')
def hierarchy(g):
    skin=g['skins'][0]
    return {n['name']:{**n,'children':[g['nodes'][c]['name'] for c in n.get('children',[])]} for n in [g['nodes'][k] for k in skin['joints']]}
assert hierarchy(g)==hierarchy(r)
assert np.array_equal(read_array(g,b,g['skins'][0]['inverseBindMatrices']),read_array(r,hero,r['skins'][0]['inverseBindMatrices']))
print('Hero hierarchy, joint transforms and inverse bind matrices identical')
assert len(g['images'])==len(g['textures'])==len(g['materials'])==1 and 'cameras' not in g
im=Image.open(io.BytesIO(get_view(g,b,g['images'][0]['bufferView'])))
assert im.format=='JPEG' and im.size==(1024,1024)
assert Image.open('out/sheet.png').width==1600
assert [m['name'] for m in g['meshes']]==['body','table']
triangles=0
for mesh in g['meshes']:
    assert len(mesh['primitives'])==1
    p=mesh['primitives'][0]
    assert 'targets' not in p
    a={k:read_array(g,b,i) for k,i in p['attributes'].items()}
    assert set(a)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
    assert np.isfinite(a['POSITION']).all()
    assert np.max(abs(np.linalg.norm(a['NORMAL'],axis=1)-1))<.0001
    assert np.max(abs(a['WEIGHTS_0'].sum(1)-1))<.00001
    assert a['TEXCOORD_0'].max()<=1 and a['TEXCOORD_0'].min()>=0
    f=read_array(g,b,p['indices']).reshape(-1,3)
    # Weld only UV splits, then check the directed incidence of every edge.
    _,weld=np.unique(a['POSITION'],axis=0,return_inverse=True)
    faces=weld[f]
    edges=np.stack([faces,np.roll(faces,1,axis=1)],axis=2).reshape(-1,2)
    assert len(np.unique(edges,axis=0))==len(edges)
    assert np.array_equal(np.unique(edges,axis=0),np.unique(edges[:,::-1],axis=0))
    parent=np.arange(weld.max()+1)
    for i,j in edges:
        if parent[i]!=parent[j]:parent[parent==parent[j]]=parent[i]
    _,sizes=np.unique(parent[faces[:,0]],return_counts=True)
    print('Closed shells in',mesh['name'],sorted(sizes.tolist()))
    if mesh['name']=='body':
        assert len(sizes)==2
    else:
        assert len(sizes)==11
        bowls=0
        for shell in set(parent):
            vtx=parent[weld]==shell
            points=np.unique(a['POSITION'][vtx],axis=0)
            if not np.isclose(points[:,1].max(),.433):continue
            bowls+=1
            assert (parent[faces[:,0]]==shell).sum()==50
            lip=points[points[:,1]==points[:,1].max()]
            assert len(lip)==8 and np.isclose(np.ptp(lip[:,0]),.14)
        assert bowls==7
    triangles+=len(f)
    print(mesh['name'],len(f),'triangles, maximum weights',np.count_nonzero(a['WEIGHTS_0'],axis=1).max())
    if mesh['name']=='table':
        j=a['JOINTS_0'][:,0]
        print('Table joint names',[g['nodes'][i]['name'] for i in np.unique(j)])
assert 3300<=triangles<=3500
print('Total',triangles,'triangles')
ends=[]
for a in g['animations']:
    n=a['name'];frames={'stay':180,'talk':120,'give':72,'flinch':36}[n]
    assert len(a['channels'])==32*3
    pose={}
    for c in a['channels']:
        s=a['samplers'][c['sampler']]
        times=read_array(g,b,s['input']).ravel()
        values=read_array(g,b,s['output'])
        assert s['interpolation']=='LINEAR' and np.allclose(times,np.arange(frames+1)/30)
        assert np.isfinite(values).all()
        assert np.max(np.abs(values[0]-values[-1]))<1e-6
        key=(c['target']['node'],c['target']['path'])
        if key[0]==0:assert (values==values[:1]).all()
        if n in ('talk','stay'):assert np.max(np.abs((values[1]-values[0])-(values[-1]-values[-2])))<1e-6
        pose[key]=values[0]
    print(n,len(pose),'tracks',times[-1],'seconds')
    ends.append(pose)
for pose in ends:
    for key in pose:assert np.allclose(pose[key],ends[0][key],atol=1e-7,rtol=0)
print('Clips share a common stationary seam')
if len(sys.argv)>1:
    old,buf=read(sys.argv[1])
    for key in ('nodes','skins','materials','textures','animations'):
        assert g[key]==old[key],key
    assert get_view(g,b,g['images'][0]['bufferView'])==get_view(old,buf,old['images'][0]['bufferView'])
    for clip in g['animations']:
        for sampler in clip['samplers']:
            for key in ('input','output'):
                idx=sampler[key]
                assert np.array_equal(read_array(g,b,idx),read_array(old,buf,idx))
    def samples(doc,data):
        attrs=doc['meshes'][0]['primitives'][0]['attributes']
        rows=np.column_stack([read_array(doc,data,attrs[k]) for k in
                              ('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')])
        return set(map(bytes,rows))
    assert samples(g,b)<=samples(old,buf)
    print('Matched prior skeleton, all animation tracks and JPEG. Every surviving body sample retains its position, UV and skinning.')


"""Read-only shipping checks on the encoded buffers, run with python3 verify.py."""
from pathlib import Path
import io,struct,json
from PIL import Image,JpegPresets
import numpy as np
def glb(file):
    raw=Path(file).read_bytes()
    magic,v,size,h,k=struct.unpack_from('<4s4I',raw)
    assert (magic,v,size,k)==(b'glTF',2,len(raw),0x4E4F534A)
    doc=json.loads(raw[20:20+h])
    def view(i):
        v=doc['bufferViews'][i]
        a=28+h+v.get('byteOffset',0)
        return memoryview(raw)[a:a+v['byteLength']]
    def acc(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5123:'H',5125:'I',5126:'f'}[a['componentType']]).reshape(a['count'],-1)
    return doc,view,acc
old,_,_=glb('out-low/cv-map-north.glb')
g,view,read=glb('out/cv-map-north.glb')
assert all(x not in g for x in ['skins','animations','cameras','extensionsUsed'])
assert old['nodes']==g['nodes']
assert [t['name'] for t in old['materials']]==[t['name'] for t in g['materials'][:len(old['materials'])]]
assert len(g['images'])==3*len(g['materials']) and len(g['materials'])<=14
# Reference quantization tables for 95 from the local JPEG encoder
file=io.BytesIO();Image.new('RGB',(8,8)).save(file,'JPEG',quality=95);ref=Image.open(file).quantization
for m in g['materials']:
    surf=m['pbrMetallicRoughness']
    assert m['occlusionTexture']==surf['metallicRoughnessTexture']
    keys=[surf['baseColorTexture'],m['normalTexture'],m['occlusionTexture']]
    for k,p in enumerate(keys):
        src=g['images'][g['textures'][p['index']]['source']]
        im=Image.open(io.BytesIO(view(src['bufferView'])))
        assert im.mode=='RGB' and im.size==(2048,2048) and im.format=='JPEG'
        assert im.quantization==ref,src
        im.load()
        if k==1:
            src=np.asarray(im)[::16,::16,:].astype(float)
            assert abs(src[:,:,0:2].mean((0,1))-127.5).max()<5 and src[:,:,2].mean()>215
print('JPEG 95',len(g['images']),'images validated. Original object names and transforms match.')
for m in g['meshes']:
    pts=[];total=0;lum=[]
    for p in m['primitives']:
        a={k:read(i) for k,i in p['attributes'].items()}
        P=a['POSITION'];T=a['TANGENT'];N=a['NORMAL'];C=a['COLOR_0']
        assert all(len(x)==len(P) and np.isfinite(x).all() for x in a.values())
        assert abs(np.linalg.norm(N,axis=1)-1).max()<1e-4
        assert abs(np.linalg.norm(T[:,:3],axis=1)-1).max()<1e-4
        assert abs((T[:,:3]*N).sum(1)).max()<.001
        assert (abs(T[:,3])==1).all()
        assert C.min()>=.22 and C.max()<=1 and (C[:,3]==1).all()
        lum.extend(C[:,:3].mean(1))
        ids=read(p['indices']).reshape(-1,3)
        assert ids.max()<len(P) and len(np.unique(ids))==len(P)
        f=P[ids];area=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
        assert (np.linalg.norm(area,axis=1)>0).all()
        if g['materials'][p['material']]['name'] in ('north_enamel','north_floor','north_paving'):
            uv=a['TEXCOORD_0'][ids]
            x,y=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
            d=(2048*(np.abs(x[:,0]*y[:,1]-y[:,0]*x[:,1])/np.linalg.norm(area,axis=1))**.5)
            assert abs(np.median(d)-512)<.5
        total+=len(ids);pts.extend(P)
    print(m['name'],total,np.min(pts,axis=0),np.max(pts,axis=0),np.percentile(lum,[0,25,50,75,100]))
assert json.load(open('out-low/places.json'))==json.load(open('out/places.json'))
print('Placement schedule preserved.')

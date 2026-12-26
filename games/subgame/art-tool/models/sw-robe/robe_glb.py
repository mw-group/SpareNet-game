"""Read the accepted, tightly packed GLBs. Keep all coordinates in glTF space."""
import hashlib, io, json, struct
from pathlib import Path
import numpy as np
from PIL import Image

ACCEPTED = Path('accepted.glb')
SOURCE = Path('refs/sw-hero.glb')
OUTPUT = Path('out/sw-robe.glb')
ORIGINAL_SHA = 'e3739391c9be8b262ac9804a358cd39e477b7387ae0c5d42b09bfe7d393a8e3f'
def sha(raw):
    return hashlib.sha256(raw).hexdigest()

class GLB:
    def __init__(self, path):
        self.raw = data = Path(path).read_bytes()
        magic, ver, size, n, tag = struct.unpack_from('<4sIII4s',data)
        assert (magic,ver,size,tag)==(b'glTF',2,len(data),b'JSON')
        self.g = g = json.loads(data[20:20+n])
        self.bin = data[28+n:]
        assert struct.unpack_from('<I4s',data,20+n)==(len(self.bin),b'BIN\0')
        self.views=g['bufferViews']
        self.image_index,= [im['bufferView'] for im in g['images']]
        self.jpg=self.block(self.image_index)
        self.pic=Image.open(io.BytesIO(self.jpg))
        self.tex=np.array(self.pic.convert('RGB'))
        self.nodes=g['nodes']
        self.skin,=g['skins']
        self.joints=[self.nodes[i]['name'] for i in self.skin['joints']]
        self.ibm=self.fetch(self.skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
        self.models=[]
        for m in g['meshes']:
            prim,=m['primitives']
            part={k:self.fetch(i) for k,i in prim['attributes'].items()}
            part['f']=self.fetch(prim['indices']).reshape(-1,3).astype(int)
            part['name']=m['name']
            self.models.append(part)

    def block(self,i):
        view=self.views[i]
        start=view.get('byteOffset',0)
        return self.bin[start:start+view['byteLength']]

    def fetch(self,i):
        a=self.g['accessors'][i]
        dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
        w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
        assert 'byteStride' not in self.views[a['bufferView']]
        return np.frombuffer(self.block(a['bufferView']),dtype,count=a['count']*w,offset=a.get('byteOffset',0)).reshape(-1,w)

def replace(atlas):
    # Image is the second view, between the inverse binds and the vertices.
    # Splice on 4-byte boundaries. Only length/offset fields change in JSON.
    original=GLB(ACCEPTED)
    assert sha(original.raw)==ORIGINAL_SHA
    g=original.g
    view=original.views[original.image_index]
    offset=view['byteOffset']
    end=offset+view['byteLength']
    padded=end+(-end)%4
    blob=original.bin[:offset]+atlas+bytes(-len(atlas)%4)+original.bin[padded:]
    shift=len(blob)-len(original.bin)
    for v in original.views:
        if v['byteOffset']>=padded:
            v['byteOffset']+=shift
    view['byteLength']=len(atlas)
    g['buffers'][0]['byteLength']+=shift
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    header=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')
    OUTPUT.write_bytes(header+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)

def check():
    before,after=GLB(ACCEPTED),GLB(OUTPUT)
    assert sha(before.raw)==ORIGINAL_SHA
    assert after.pic.size==(768,768) and after.pic.format=='JPEG' and len(after.jpg)<230000
    assert after.jpg != before.jpg
    assert after.image_index==before.image_index==1
    def layout_free(file):
        g=json.loads(json.dumps(file.g))
        g['buffers'][0].pop('byteLength')
        for i,v in enumerate(g['bufferViews']):
            del v['byteOffset']
            if i==file.image_index: del v['byteLength']
        return g
    assert layout_free(before)==layout_free(after)
    def payload(file):
        v=file.views[file.image_index]
        start=v['byteOffset']
        end=start+v['byteLength']
        return file.bin[:start]+file.bin[end+(-end)%4:]
    assert payload(before)==payload(after)
    for i,v in enumerate(before.views):
        if i!=before.image_index:
            assert before.block(i)==after.block(i)
    for i in range(len(before.g['accessors'])):
        assert before.fetch(i).tobytes()==after.fetch(i).tobytes()
    assert not after.g.get('animations')
    print('Verified JSON except packing offsets and lengths. Equal non-image binary:',len(payload(before)),'bytes, SHA-256',sha(payload(before)))
    print('JPEG:',len(before.jpg),'->',len(after.jpg),'bytes. File:',len(after.raw),'bytes')
    return sha(payload(before))

"""Compare the glTF description and every protected byte with the approved rig."""
import hashlib,json,struct,sys
from pathlib import Path

def read(path):
    f=Path(path).read_bytes()
    magic,version,total,n=struct.unpack_from('<4sIII',f)
    assert magic==b'glTF' and version==2 and total==len(f)
    g=json.loads(f[20:20+n])
    data=f[n+28:]
    blocks=[data[v['byteOffset']:v['byteOffset']+v['byteLength']] for v in g['bufferViews']]
    return g,blocks

def fixed_content(path):
    g,blocks=read(path)
    # Relocating the embedded JPEG also relocates the buffer views.
    del g['buffers'][0]['byteLength']
    for view in g['bufferViews']:
        del view['byteOffset']
    i=g['images'][0]['bufferView']
    del g['bufferViews'][i]['byteLength']
    blocks[i]=b''
    for mesh in g['meshes']:
        if mesh['name'] in ('rope','end'):
            uv=mesh['primitives'][0]['attributes']['TEXCOORD_0']
            blocks[g['accessors'][uv]['bufferView']]=b''
    digest=hashlib.sha256(json.dumps(g,sort_keys=True).encode())
    for b in blocks:digest.update(b)
    return digest.hexdigest()

def apply_paint(approved,bake,dst):
    """Repack the approved glTF with just Blender's JPEG and cord UVs.

    Different NumPy versions make slightly different choices when two
    diagonals tie or an IK rotation component is nearly zero.
    """
    assert fixed_content(approved)==ACCEPTED
    g,blocks=read(approved)
    fresh,new=read(bake)
    assert fresh['meshes']==g['meshes'] and fresh['images']==g['images']
    i=g['images'][0]['bufferView']
    blocks[i]=new[i]
    for mesh in g['meshes']:
        if mesh['name'] in ('rope','end'):
            uv=mesh['primitives'][0]['attributes']['TEXCOORD_0']
            i=g['accessors'][uv]['bufferView']
            assert len(blocks[i])==len(new[i])
            blocks[i]=new[i]
    data=bytearray()
    for view,chunk in zip(g['bufferViews'],blocks):
        data.extend(b'\0'*(-len(data)%4))
        view.update(byteOffset=len(data),byteLength=len(chunk))
        data.extend(chunk)
    g['buffers'][0]['byteLength']=len(data)
    data.extend(b'\0'*(-len(data)%4))
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    header=struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(data),len(doc),b'JSON')
    Path(dst).write_bytes(header+doc+struct.pack('<I4s',len(data),b'BIN\0')+data)
    verify(dst)

def verify(path):
    size=Path(path).stat().st_size
    g,blocks=read(path)
    assert size<700000
    assert len(g['images'])==len(g['materials'])==len(g['textures'])==1
    jpg=blocks[g['images'][0]['bufferView']]
    assert jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9'
    offset=jpg.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',jpg,offset+5)==(1024,1024)
    print('JPEG bytes',len(jpg),'GLB bytes',size)
    actual=fixed_content(path)
    print('Fixed glTF data',actual)
    assert actual==ACCEPTED,'Geometry, non-rope UVs, materials or rig differ from accepted GLB'

# Hash of the supplied sw-recarver.glb, omitting the image and two UV arrays.
ACCEPTED='08ad6e865a09ca22757e313dee27208c05b98ede570da028616295e955569409'
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else 'out/sw-recarver.glb')

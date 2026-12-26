"""Repaint the accepted Straightener without running Blender.

Run with python3 retouch.py in the project folder. The original embedded
JPEG is retained at tmp/ink.jpg, and the previous export at
tmp/matte/accepted.glb. All proofs read back the new packaged asset.
"""
import copy
import io
import json
from pathlib import Path
import struct
import numpy as np
from PIL import Image
from matte import repaint
from verify import File

OUT = Path('out')
WORK = Path('tmp/matte')
GLB = 'sw-straightener.glb'

def replace_texture(source, jpg, path):
    doc = copy.deepcopy(source.g)
    assert len(doc['images']) == 1 and doc['images'][0]['mimeType']=='image/jpeg'
    i = doc['images'][0]['bufferView']
    image = doc['bufferViews'][i]
    start = image['byteOffset']
    old_end = start + ((image['byteLength']+3)//4)*4
    blob = jpg + bytes(-len(jpg)%4)
    buf = source.buf[:start] + blob + source.buf[old_end:]
    delta = len(buf) - len(source.buf)
    image['byteLength'] = len(jpg)
    for view in doc['bufferViews']:
        if view.get('byteOffset',0) >= old_end:
            view['byteOffset'] += delta
    doc['buffers'][0]['byteLength'] += delta
    text = json.dumps(doc,separators=(',',':')).encode()
    text += b' '*(-len(text)%4)
    head = struct.pack('<4sIII4s',b'glTF',2,len(text)+len(buf)+28,len(text),b'JSON')
    path.write_bytes(head+text+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def verify(source, final, original_jpeg):
    # Compare every byte of all non-image buffer views. Also compare the
    # entire JSON tree after accounting for the change of image extent.
    old = source.g
    new = copy.deepcopy(final.g)
    img = old['images'][0]['bufferView']
    a,b = old['bufferViews'][img], new['bufferViews'][img]
    assert a['byteOffset']==b['byteOffset']
    after = a['byteOffset']+a['byteLength']
    delta = ((b['byteLength']+3)//4 - (a['byteLength']+3)//4)*4
    assert len(source.buf)+delta == len(final.buf)
    assert source.buf[:a['byteOffset']]==final.buf[:b['byteOffset']]
    tail = (after+3)//4*4
    assert source.buf[tail:]==final.buf[tail+delta:]
    for i,v in enumerate(new['bufferViews']):
        if i==img: continue
        assert source.b(i)==final.b(i), i
        if old['bufferViews'][i].get('byteOffset',0)>=after:
            v['byteOffset'] -= delta
    b['byteLength']=a['byteLength']
    new['buffers'][0]['byteLength'] -= delta
    assert old==new
    assert len(final.b(img))<300000
    assert final.tex.format=='JPEG' and final.tex.size==(1024,1024)
    print('Identical non-image views:',len(new['bufferViews'])-1,
          'Mesh, armature, UVs, skin, animations and material unchanged.')
    # Compare decoded RGB as well as block coverage, including fingertips,
    # the very fine lines of the scales and the neck attachment of the bob.
    before = np.asarray(Image.open(io.BytesIO(original_jpeg)))
    after = np.asarray(final.tex)
    protected = {'instruments':np.s_[:,:215], 'hands':np.s_[810:,220:672],
                 'face':np.s_[40:265,760:936], 'ears':np.s_[80:265,720:976]}
    for name,sl in protected.items():
        assert np.array_equal(before[sl],after[sl]), name
        print(name, 'decoded identically')
    for name,sl in [('chest',np.s_[53:269,386:506]),('skirt',np.s_[345:637,224:441]),
                    ('sleeve',np.s_[729:950,678:842]),('shin',np.s_[516:597,866:997]),
                    ('boots',np.s_[602:655,862:1006])]:
        print(name,'greys at 10/50/90 percent',np.percentile(after[sl][:,:,1],[10,50,90]))

def build():
    WORK.mkdir(exist_ok=True,parents=True)
    accepted = WORK/'accepted.glb'
    if not accepted.exists():
        accepted.write_bytes((OUT/GLB).read_bytes())
    source = File(accepted)
    original = source.b(source.g['images'][0]['bufferView'])
    saved_jpeg = Path('tmp/ink.jpg')
    if saved_jpeg.exists() and original != saved_jpeg.read_bytes():
        original = saved_jpeg.read_bytes()
    jpg = repaint(original)
    (WORK/'paint.jpg').write_bytes(jpg)
    staging = WORK/'repaint.glb'
    replace_texture(source,jpg,staging)
    final = File(staging)
    verify(source,final,original)
    return staging,len(jpg)

if __name__=='__main__':
    from proofs import Proof, board
    path,n = build()
    board(Proof(path), WORK/'sheet.png')
    path.replace(OUT/GLB)
    (WORK/'sheet.png').replace(OUT/'sheet.png')
    (OUT/'notes.md').write_text(f"""# The Straightener

5,628 triangles. The body uses 5,568 and the ruler uses 60. Four closed shells form the figure, the stone measuring staff, the cord with its weight and the Long Rule.

One embedded 1024 × 1024 unlit Base Color JPEG, {n:,} bytes. All non-image data matches the accepted export byte for byte, apart from the file lengths and offsets needed to hold the smaller JPEG.

The distance proofs use a 1.8 m eye height and the same lens for both rows. The outline is 1.8 m tall.

At 16 m the small dial marks merge and the closed eyelid is hard to see. The coat lining still forms a stiff wedge in the kneel.
""",encoding='utf-8')

"""Review the final package and the lossless placement handoff with python3 inspect_glb.py."""
from pathlib import Path
from io import BytesIO
import struct,json
from PIL import Image
import numpy as np
from paths import g,b,n,read,faces,plan
from geo import art,rooms
assert len(faces)<=220000
assert not set(g)&{'animations','skins','cameras','extensionsRequired','extensionsUsed'}
assert len(g['nodes'])==len(g['meshes'])==5
assert {m['name'] for m in g['meshes']}==set('room-'+r for r in rooms)
assert all(set(item)=={'mesh','name'} for item in g['nodes'])
assert len(art)==len(g['materials'])==14
assert len(g['images'])==len(g['textures'])==42
for i,m in enumerate(g['materials']):
 assert m['name']==art[i]
 p=m['pbrMetallicRoughness']
 assert m['normalTexture']=={'index':3*i+1}
 assert m['occlusionTexture']==p['metallicRoughnessTexture']=={'index':3*i+2}
 assert p['baseColorTexture']=={'index':3*i}
for image in g['images']:
 v=g['bufferViews'][image['bufferView']]
 offset=v['byteOffset']+n+28
 im=Image.open(BytesIO(b[offset:offset+v['byteLength']]))
 assert im.format=='JPEG' and im.size==(2048,2048)
 assert im.quantization[0][:8]==[2,1,1,2,2,4,5,6]
 im.load()
assert Image.open('out/sheet.png').size==(1600,2726)
rows=json.loads(Path('out/places.json').read_text())
assert all(set(row)=={'model','x','y','z','yaw','note'} for row in rows)
assert len(rows)==59
for row in rows:
 if not row['note'].startswith('cover-'):continue
 s=next(item for item in plan['solids'] if item['object']==row['note'].split('.')[0])
 expected=(np.array(s['min'])+s['max'])/2;expected[1]=s['min'][1]
 assert np.allclose(expected,[row['x'],row['y'],row['z']])
assert len([r for r in rows if r['note'].startswith('cover-')])==11
print('Checked 42 full-size Q95 JPEGs, all PBR bindings and placements')

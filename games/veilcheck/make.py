# Makes the check's hero from the game's: python3 games/veilcheck/make.py <hero.glb of soulwork> games/veilcheck/assets/hero.glb
# The game's file has every part twice more, see-through (~1 and ~2, materials *_clear). Here ~1 stays as it is (the old
# way), ~2 gets the same strength but is painted as _veil, and a third set ~3 is the same again as _veilnear.
import json, struct, sys

src, out = sys.argv[1], sys.argv[2]
f = open(src, 'rb').read()
n = struct.unpack('<I', f[12:16])[0]
g, rest = json.loads(f[20:20 + n]), f[20 + n:]
mats, nodes, meshes = g['materials'], g['nodes'], g['meshes']
alpha = {m['name'].split('~')[0]: m['pbrMetallicRoughness']['baseColorFactor'][3] for m in mats if m['name'].endswith('~1_clear')}
third = {}
for i, m in enumerate(list(mats)):
    if not m['name'].endswith('~2_clear'): continue
    base = m['name'].split('~')[0]
    m['pbrMetallicRoughness']['baseColorFactor'][3] = alpha[base]
    m['name'] = base + '~2_veil'
    mats.append({**m, 'name': base + '~3_veilnear'}); third[i] = len(mats) - 1
for i, node in enumerate(list(nodes)):
    if 'mesh' not in node or not node['name'].endswith('~2'): continue
    m = meshes[node['mesh']]
    meshes.append({**m, 'name': m.get('name', '') + '3', 'primitives': [{**p, 'material': third[p['material']]} for p in m['primitives']]})
    nodes.append({**node, 'name': node['name'][:-1] + '3', 'mesh': len(meshes) - 1})
    for parent in nodes:
        if i in parent.get('children', []): parent['children'].append(len(nodes) - 1)
text = json.dumps(g, separators=(',', ':')).encode()
text += b' ' * ((4 - len(text) % 4) % 4)
open(out, 'wb').write(f[:8] + struct.pack('<I', 20 + len(text) + len(rest)) + struct.pack('<I', len(text)) + f[16:20] + text + rest)
print(out, [m['name'] for m in mats])

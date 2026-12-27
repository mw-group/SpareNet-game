# Fewer triangles for the bottle on his belt (full-cord, dry-cord); the one in his hand stays. Run after game.py, before art/faint.mjs:
#   Blender -b --python-exit-code 1 -P thin.py -- <flask.glb of the game> <most triangles>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh; from g import *
path, most = sys.argv[-2], int(sys.argv[-1]); j, b = load(path)
def put(a, t, ct, target):
    while len(b) % 4: b.append(0)
    j['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': a.nbytes, 'target': target}); b.extend(a.tobytes())
    x = {'bufferView': len(j['bufferViews']) - 1, 'componentType': ct, 'count': len(a), 'type': t}
    if t == 'VEC3': x['min'] = [float(q) for q in a.min(0)]; x['max'] = [float(q) for q in a.max(0)]
    j['accessors'].append(x); return len(j['accessors']) - 1
for m in j['meshes']:
    if m['name'] not in ('full-cord', 'dry-cord'): continue
    p = m['primitives'][0]; A = p['attributes']; P, N, T = (acc(j, b, A[k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); I = acc(j, b, p['indices'])[:, 0].astype(int)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); V = [bm.verts.new(q) for q in P]
    for t in I.reshape(-1, 3):
        try: f = bm.faces.new([V[k] for k in t])
        except ValueError: continue
        f.smooth = True
        for l, k in zip(f.loops, t): l[uv].uv = T[k]
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    me = bpy.data.meshes.new(m['name']); had = len(bm.faces); bm.to_mesh(me); o = bpy.data.objects.new(m['name'], me); bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new('thin', 'DECIMATE'); d.ratio = most / had; d.use_collapse_triangulate = True
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); U = q.uv_layers[0].data; seen = {}; out = []; idx = []
    for t in q.loop_triangles:
        for l, v in zip(t.loops, t.vertices):
            c = tuple(round(x, 6) for x in (*q.vertices[v].co, *U[l].uv)); 
            if c not in seen: seen[c] = len(out); out.append((*q.vertices[v].co, *q.vertices[v].normal, *U[l].uv))
            idx.append(seen[c])
    a = np.array(out, '<f4'); A.update(POSITION=put(a[:, :3].copy(), 'VEC3', 5126, 34962), NORMAL=put(a[:, 3:6].copy(), 'VEC3', 5126, 34962), TEXCOORD_0=put(a[:, 6:].copy(), 'VEC2', 5126, 34962)); p['indices'] = put(np.array(idx, '<u2'), 'SCALAR', 5123, 34963)
    print('THIN', m['name'], had, '->', len(idx) // 3, 'corners', len(P), '->', len(out))
save(path, j, b)

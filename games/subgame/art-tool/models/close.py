# Small repair of accepted parts: closes openings one can look into, gives a hanging cloth its other side. Run once after such a set was built anew:
#   python3 art-tool/models/close.py            (from games/subgame; a file that is closed already stays as it is)
# The new face takes its paint from the side next to it, as if that side were folded over the edge.
import array
import collections
import json
import math
import struct

SETS = 'art-tool/models/'
JOBS = [  # file, which openings (area above, height, way they look), how far the lid is moved inwards
    ('sw-walls/out/sw-corner.glb', lambda a, y, n: n[1] > 0.9, 0),
    ('sw-walls/out/sw-corner-far.glb', lambda a, y, n: n[1] > 0.9, 0),
    ('sw-gate-2/out/sw-crates.glb', lambda a, y, n: n[1] < -0.9 and y < 0.1, 0.012),
]
SHEETS = ['sw-gate-2/out/sw-gallery.glb']  # open sheets with a border of more than 20 points

sub = lambda a, b: [a[i] - b[i] for i in range(3)]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
unit = lambda a: [x / (math.sqrt(dot(a, a)) or 1) for x in a]
add = lambda a, b, k=1: [a[i] + b[i] * k for i in range(3)]


def read(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def view(g, blob, i):
    v = g['bufferViews'][i]
    o = v.get('byteOffset', 0)
    return blob[o:o + v['byteLength']]


def points(g, blob, i, wide):
    a = g['accessors'][i]
    kind = {5126: 'f', 5123: 'H', 5125: 'I'}[a['componentType']]
    v = g['bufferViews'][a['bufferView']]
    assert 'byteStride' not in v or v['byteStride'] == wide * struct.calcsize(kind)
    d = array.array(kind)
    s = a.get('byteOffset', 0)
    d.frombytes(view(g, blob, a['bufferView'])[s:s + a['count'] * wide * struct.calcsize(kind)])
    return [list(d[k:k + wide]) for k in range(0, len(d), wide)]


def write(path, g, blob, new):
    """`new`: accessor -> rows. Every other piece of the file stays byte for byte."""
    out, views = bytearray(), []
    owner = {g['accessors'][a]['bufferView']: a for a in new}
    for i, v in enumerate(g['bufferViews']):
        data = bytes(view(g, blob, i))
        if i in owner:
            a = g['accessors'][owner[i]]
            rows = new[owner[i]]
            assert sum(q['bufferView'] == i for q in g['accessors']) == 1
            kind = {5126: 'f', 5123: 'H', 5125: 'I'}[a['componentType']]
            data = array.array(kind, [x for r in rows for x in r]).tobytes()
            a['count'] = len(rows)
            a.pop('byteOffset', None)
            if 'min' in a:
                a['min'] = [min(r[k] for r in rows) for k in range(len(rows[0]))]
                a['max'] = [max(r[k] for r in rows) for k in range(len(rows[0]))]
        views.append({**v, 'byteOffset': len(out), 'byteLength': len(data)})
        out += data + bytes(-len(data) % 4)
    g['bufferViews'] = views
    g['buffers'] = [{'byteLength': len(out)}]
    head = json.dumps(g, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    open(path, 'wb').write(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(head) + len(out), len(head), b'JSON') + head + struct.pack('<I4s', len(out), b'BIN\0') + out)


def rings(P, T):
    name, ids = {}, [0] * len(P)
    for i, p in enumerate(P):
        ids[i] = name.setdefault(tuple(round(x, 3) for x in p), len(name))
    where = list(name)
    count, tri = collections.Counter(), {}
    for t in T:
        for k in range(3):
            e = (ids[t[k]], ids[t[(k + 1) % 3]])
            count[e] += 1
            tri[e] = t
    nxt = collections.defaultdict(list)
    for (a, b), n in count.items():
        for _ in range(n - count.get((b, a), 0)):
            nxt[b].append(a)
    found = []
    while any(nxt.values()):
        s = next(k for k, v in nxt.items() if v)
        ring, c = [s], s
        while nxt[c]:
            c = nxt[c].pop()
            if c == s:
                break
            ring.append(c)
        found.append(ring)
    return ids, where, tri, found


def look(q):
    n = [0, 0, 0]
    for i in range(len(q)):
        n = add(n, cross(sub(q[i], q[0]), sub(q[(i + 1) % len(q)], q[0])), 0.5)
    return math.sqrt(dot(n, n)), unit(n)


def load(path):
    g, blob = read(path)
    prim = g['meshes'][0]['primitives'][0]
    at = prim['attributes']
    keys = [at['POSITION'], at['NORMAL'], at['TEXCOORD_0'], prim['indices']]
    P, N, U = (points(g, blob, k, w) for k, w in zip(keys, (3, 3, 2)))
    flat = [r[0] for r in points(g, blob, keys[3], 1)]
    return g, blob, keys, P, N, U, [flat[i:i + 3] for i in range(0, len(flat), 3)]


def save(path, g, blob, keys, P, N, U, T, before):
    g['asset']['extras'] = {'closed': True}
    write(path, g, blob, {keys[0]: P, keys[1]: N, keys[2]: U, keys[3]: [[i] for t in T for i in t]})
    print(path, before, '->', len(T))


for path, wanted, inwards in JOBS:
    g, blob, keys, P, N, U, T = load(SETS + path)
    if g['asset'].get('extras', {}).get('closed'):
        continue
    before = len(T)
    ids, where, tri, found = rings(P, T)
    for ring in found:
        q = [list(where[i]) for i in ring]
        area, n = look(q)
        if not wanted(area, q[0][1], n):
            continue
        # The longest edge and the side that hangs on it: that side is folded over.
        k = max(range(len(q)), key=lambda i: dot(sub(q[(i + 1) % len(q)], q[i]), sub(q[(i + 1) % len(q)], q[i])))
        a, e = q[k], unit(sub(q[(k + 1) % len(q)], q[k]))
        t = tri[(ring[(k + 1) % len(ring)], ring[k])]
        A, B, C = (P[i] for i in t)
        m = unit(cross(sub(B, A), sub(C, A)))
        down, across = cross(e, m), cross(n, e)
        if dot(down, sub(add(add(A, B), C), [3 * x for x in a])) < 0:
            down = [-x for x in down]
        if dot(across, [sum(p[i] - a[i] for p in q) for i in range(3)]) < 0:
            across = [-x for x in across]

        # A side that is lower than the opening is deep is stretched a little, so that the paint never leaves its own field.
        fit = min(1, max(dot(sub(v, a), down) for v in (A, B, C)) / max(dot(sub(p, a), across) for p in q))

        def paint(p):
            d = sub(p, a)
            s = add(add(a, e, dot(d, e)), down, dot(d, across) * fit)
            v0, v1, v2 = sub(B, A), sub(C, A), sub(s, A)
            d00, d01, d11, d20, d21 = dot(v0, v0), dot(v0, v1), dot(v1, v1), dot(v2, v0), dot(v2, v1)
            z = d00 * d11 - d01 * d01
            u, w = (d11 * d20 - d01 * d21) / z, (d00 * d21 - d01 * d20) / z
            return [U[t[0]][i] * (1 - u - w) + U[t[1]][i] * u + U[t[2]][i] * w for i in range(2)]

        first = len(P)
        for p in q:
            U.append(paint(p))
            P.append(add(p, n, -inwards))
            N.append(n)
        T += [[first, first + i, first + i + 1] for i in range(1, len(q) - 1)]
        print('  lid', len(q) - 2, 'triangles, paint', [round(x, 3) for r in (min(U[first:]), max(U[first:])) for x in r])
    if len(T) > before:
        save(SETS + path, g, blob, keys, P, N, U, T, before)

for path in SHEETS:
    g, blob, keys, P, N, U, T = load(SETS + path)
    if g['asset'].get('extras', {}).get('closed'):
        continue
    before = len(T)
    ids, where, tri, found = rings(P, T)
    for ring in (r for r in found if len(r) > 20):
        sheet, edge = [], set(ring)
        while True:  # everything that hangs together with this border
            more = [t for t in T if t not in sheet and any(ids[i] in edge for i in t)]
            if not more:
                break
            sheet += more
            edge |= {ids[i] for t in more for i in t}
        turned = {}
        for t in sheet:
            for i in t:
                if i not in turned:
                    turned[i] = len(P)
                    P.append(add(P[i], N[i], -0.012))
                    N.append([-x for x in N[i]])
                    U.append(U[i])
        T += [[turned[t[0]], turned[t[2]], turned[t[1]]] for t in sheet]
        print('  other side of a sheet', len(sheet), 'triangles')
    if len(T) > before:
        save(SETS + path, g, blob, keys, P, N, U, T, before)

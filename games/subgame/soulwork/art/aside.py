# Takes an arm out of the body it goes through, in a figure's own motion: python3 art/aside.py <in.glb> <out.glb> <motion>:<bone>:<x,y,z>:<degrees>:<from>:<to>[:<ease>] ...
# The bone and all that hangs on it turn about that axis (of the figure, not of the bone) between the two moments, easing in and out over `ease` seconds; from 0 or to the end of the
# motion it is held without easing. No key is added or moved in time, so a blow lands when it did.
import sys
import numpy as np
from sideways import Figure, quat, save, turn, values

def aside(f, name, bone, axis, degrees, start, end, ease=0.25):
    a, tracks = f.clip(name); i = f.at[bone]; long = max(T[-1] for _, _, T, _ in tracks); axis = np.array(axis, float) / np.linalg.norm(axis)
    c = next(c for c in a['channels'] if c['target'] == {'node': i, 'path': 'rotation'}); s = a['samplers'][c['sampler']]; T = values(f.j, f.raw, s['input'])[:, 0]; V = []
    for t in T:
        L = f.pose(tracks, t); _, R = f.world(L); u = 1.0
        if start > 0: u = min(u, np.clip((t - start + ease) / ease, 0, 1))
        if end < long: u = min(u, np.clip((end + ease - t) / ease, 0, 1))
        w = np.radians(degrees) * u * u * (3 - 2 * u) / 2; up = R[f.up[i]]; V.append(quat(up.T @ turn(np.r_[axis * np.sin(w), np.cos(w)]) @ R[i]))
    for k in range(1, len(V)):
        if V[k] @ V[k - 1] < 0: V[k] = -V[k]
    while len(f.raw) % 4: f.raw.append(0)
    x = np.array(V, '<f4'); f.j['bufferViews'].append({'buffer': 0, 'byteOffset': len(f.raw), 'byteLength': x.nbytes}); f.raw.extend(x.tobytes()); f.j['accessors'].append({'bufferView': len(f.j['bufferViews']) - 1, 'componentType': 5126, 'count': len(x), 'type': 'VEC4'})
    a['samplers'].append({'input': s['input'], 'interpolation': 'LINEAR', 'output': len(f.j['accessors']) - 1}); c['sampler'] = len(a['samplers']) - 1

if __name__ == '__main__':
    f = Figure(sys.argv[1])
    for w in sys.argv[3:]: n, b, x, d, t0, t1, e = (w.split(':') + ['0.25'])[:7]; aside(f, n, b, [float(v) for v in x.split(',')], float(d), float(t0), float(t1), float(e))
    save(sys.argv[2], f.j, f.raw)

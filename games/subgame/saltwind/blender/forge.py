"""Hard things for Blender without a window: blocks, turned shapes, plates and pipes with worn edges.

Like sculpt.py it keeps shade and colour in the corners, so nothing needs a picture. Coordinates are those of the game:
metres, x to the side, y up, z to the front.
"""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from sculpt import linear, material, rgb, to_blender, turn as turned


class Forge:
    """Collects pieces and makes one object of them (and a second one of what gives light)."""

    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed)
        self.pieces = []

    def _keep(self, bm, color, at, turn, color2, shine, smooth, edge, vary, worn=None):
        bm.normal_update()
        r = turned(*turn)
        v = np.array([p.co[:] for p in bm.verts]) @ r.T + np.array(at, float)
        worn = worn or set()
        faces = [([p.index for p in f.verts], f.index in worn) for f in bm.faces]
        tone = 1 + vary * self.rng.uniform(-1, 1)
        self.pieces.append(dict(v=v, f=faces, a=rgb(color) * tone, b=rgb(color2) * tone if color2 else None, shine=shine, smooth=smooth, edge=edge))
        bm.free()
        return self

    def block(self, at, size, color, bevel=0.01, turn=(0, 0, 0), color2=None, taper=1.0, shine=False, edge=1.28, vary=0.06, rough=0.0):
        """A box; `taper` narrows its top, `rough` moves the corners a little as if cut by hand."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = taper if v.co.y > 0 else 1
            v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1], v.co.z * size[2] * k)) + Vector(self.rng.uniform(-rough, rough, 3))
        return self._bevel(bm, bevel, color, at, turn, color2, shine, edge, vary)

    def _bevel(self, bm, bevel, color, at, turn, color2, shine, edge, vary):
        worn = set()
        if bevel:
            sharp = [e for e in bm.edges if e.calc_face_angle(0) > 0.6]
            r = bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
            bm.faces.index_update()
            worn = {f.index for f in r['faces']}
        bm.verts.index_update()
        bm.faces.index_update()
        return self._keep(bm, color, at, turn, color2, shine, False, edge, vary, worn)

    def plate(self, at, points, depth, color, bevel=0.006, turn=(0, 0, 0), color2=None, shine=False, edge=1.28, vary=0.05):
        """An outline in x and y made `depth` thick along z."""
        bm = bmesh.new()
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        points = points if area > 0 else points[::-1]
        front = [bm.verts.new((x, y, depth / 2)) for x, y in points]
        back = [bm.verts.new((x, y, -depth / 2)) for x, y in points]
        bm.faces.new(front)
        bm.faces.new(back[::-1])
        n = len(points)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((front[i], back[i], back[j], front[j]))
        bm.normal_update()
        return self._bevel(bm, bevel, color, at, turn, color2, shine, edge, vary)

    def lathe(self, at, profile, color, sides=12, turn=(0, 0, 0), color2=None, shine=False, smooth=True, vary=0.04, squash=1.0, part=360):
        """Turned round y: profile is [(radius, y), ...] from below to above."""
        bm = bmesh.new()
        full = part >= 360
        count = sides if full else sides + 1
        rings = []
        for r, y in profile:
            if r < 1e-5:
                rings.append([bm.verts.new((0, y, 0))])
            else:
                rings.append([bm.verts.new((math.sin(a) * r, y, math.cos(a) * r * squash)) for a in (math.radians(part) * i / sides for i in range(count))])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % count
                q = [a[i], a[j], b[j], b[i]] if len(a) > 1 and len(b) > 1 else [a[0], b[j], b[i]] if len(a) == 1 and len(b) > 1 else [a[i], a[j], b[0]] if len(b) == 1 and len(a) > 1 else None
                if q:
                    bm.faces.new(q)
        for ring, down in ((rings[0], True), (rings[-1], False)):
            if len(ring) > 2 and full:
                bm.faces.new(ring[::-1] if down else ring)
        bm.verts.index_update()
        bm.faces.index_update()
        return self._keep(bm, color, at, turn, color2, shine, smooth, 1, vary)

    def pipe(self, points, radius, color, sides=8, color2=None, shine=False, vary=0.04, closed=False):
        """A round bar along points; radius is one number or one for every point."""
        p = np.array(points, float)
        n = len(p)
        rad = [radius] * n if isinstance(radius, (int, float)) else radius
        bm = bmesh.new()
        rings = []
        side = None
        for i in range(n):
            if closed:
                d = p[(i + 1) % n] - p[i - 1]
            else:
                d = p[min(i + 1, n - 1)] - p[max(i - 1, 0)]
            d = d / np.linalg.norm(d)
            if side is None:
                side = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.9 else [1, 0, 0])
            side = side - d * (side @ d)
            side /= np.linalg.norm(side)
            up = np.cross(d, side)
            rings.append([bm.verts.new(p[i] + (side * math.cos(a) + up * math.sin(a)) * rad[i]) for a in (2 * math.pi * k / sides for k in range(sides))])
        pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
        for a, b in pairs:
            for i in range(sides):
                j = (i + 1) % sides
                bm.faces.new((a[i], a[j], b[j], b[i]))
        if not closed:
            bm.faces.new(rings[0][::-1])
            bm.faces.new(rings[-1])
        bm.verts.index_update()
        bm.faces.index_update()
        return self._keep(bm, color, (0, 0, 0), (0, 0, 0), color2, shine, True, 1, vary)

    def loft(self, sections, color, sides=14, belly=None, line=None, line_color=None, vary=0.02, caps=True):
        """A hull along z: sections are (z, y, half width, half height, squareness) from tail to nose. Below `line`
        (a share of the height, -1 to 1) it takes the colour `belly`, and a stripe may run along that line."""
        rows = []
        for z, y, w, h, sq in sections:
            row = []
            for i in range(sides):
                a = 2 * math.pi * i / sides
                c, s_ = math.cos(a), math.sin(a)
                e = 2 / sq
                row.append((math.copysign(abs(c) ** e, c) * w, y + math.copysign(abs(s_) ** e, s_) * h, z, s_))
            rows.append(row)
        groups = {}
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                q = [a[j], b[j], b[i], a[i]]
                up = sum(p[3] for p in q) / 4
                c = color
                if belly and up < (line if line is not None else 0):
                    c = belly
                if line_color and line is not None and line <= up < line + 0.34:
                    c = line_color
                groups.setdefault(c, []).append([p[:3] for p in q])
        if caps:
            for row, back in ((rows[0], False), (rows[-1], True)):
                groups.setdefault(color, []).append([p[:3] for p in (row if back else row[::-1])])
        # Welded into one skin per colour, so that the shading runs smoothly round it.
        for c, quads in groups.items():
            bm = bmesh.new()
            known = {}
            for q in quads:
                vs = []
                for p in q:
                    k = tuple(round(v, 4) for v in p)
                    if k not in known:
                        known[k] = bm.verts.new(p)
                    if known[k] not in vs:
                        vs.append(known[k])
                if len(vs) > 2:
                    try:
                        bm.faces.new(vs)
                    except ValueError:
                        pass
            bm.verts.index_update()
            bm.faces.index_update()
            self._keep(bm, c, (0, 0, 0), (0, 0, 0), None, False, True, 1, vary)
        return self

    def wing(self, root, tip, chord, thick, color, tip_color=None, share=0.78, both=True, vary=0.02):
        """A wing (or a tail plane) from root to tip, points at the middle of the chord; chord = (root, tip)."""
        prof = [(0.5, 0.0), (0.42, 0.55), (0.2, 1.0), (-0.1, 0.8), (-0.5, 0.06), (-0.5, -0.06), (-0.1, -0.35), (0.25, -0.45), (0.44, -0.3)]
        root, tip = np.array(root, float), np.array(tip, float)
        d = tip - root
        flat = abs(d[0]) >= abs(d[1])  # lies level, or stands like a fin
        stops = [0, share, share, 0.96, 1.0] if tip_color else [0, 0.5, 0.96, 1.0]
        for side in ((1, -1) if both else (1,)):
            rows = []
            for k, t in enumerate(stops):
                c = chord[0] + (chord[1] - chord[0]) * t
                if t == 1.0:
                    c *= 0.72
                h = thick * c * (0.35 if t == 1.0 else 1)
                m = root + d * t
                rows.append([((m[0]) * side, m[1] + v * h, m[2] + u * c) if flat else ((m[0] + v * h * 0.8) * side, m[1], m[2] + u * c) for u, v in prof])
            for k in range(len(rows) - 1):
                if stops[k] == stops[k + 1]:
                    continue
                bm = bmesh.new()
                a = [bm.verts.new(p) for p in rows[k]]
                b = [bm.verts.new(p) for p in rows[k + 1]]
                n = len(prof)
                for i in range(n):
                    j = (i + 1) % n
                    q = [a[i], a[j], b[j], b[i]]
                    bm.faces.new(q)
                if k == len(rows) - 2:
                    bm.faces.new(b)
                if k == 0:
                    bm.faces.new(a[::-1])
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                bm.verts.index_update()
                bm.faces.index_update()
                self._keep(bm, tip_color if tip_color and stops[k] >= share else color, (0, 0, 0), (0, 0, 0), None, False, True, 1, vary)
        return self

    def hoop(self, at, radius, thick, color, turn=(0, 0, 0), around=14, sides=6, **k):
        r = turned(*turn)
        pts = [np.array(at) + r @ np.array([math.sin(a) * radius, 0, math.cos(a) * radius]) for a in (2 * math.pi * i / around for i in range(around))]
        return self.pipe(pts, thick, color, sides, closed=True, **k)

    def bake(self, name, shade=0.8, sun=0.16, reach=0.5, floor=False, others=()):
        """Makes the objects. `sun` is how much lighter the upper sides are; `floor` darkens the foot; `others` also throw shade."""
        out = []
        every_v, every_f, base = [], [], 0
        for o in others:
            m = o.data
            m.calc_loop_triangles()
            every_v += [tuple(v.co) for v in m.vertices]
            every_f += [tuple(base + i for i in t.vertices) for t in m.loop_triangles]
            base = len(every_v)
        for q in self.pieces:
            if q['shine']:
                continue
            b = to_blender(q['v'])
            every_v += [tuple(x) for x in b]
            every_f += [tuple(base + i for i in f) for f, _ in q['f']]
            base = len(every_v)
        tree = BVHTree.FromPolygons(every_v, every_f) if every_f else None
        rays = np.random.default_rng(7).normal(size=(30, 3))
        rays /= np.linalg.norm(rays, axis=1)[:, None]
        for shine in (False, True):
            group = [q for q in self.pieces if q['shine'] == shine]
            if not group:
                continue
            verts, faces, colors = [], [], []
            for q in group:
                v, start = q['v'], len(verts)
                verts += to_blender(v).tolist()
                low, high = v[:, 1].min(), v[:, 1].max()
                normals = []
                at = {}
                for k, (f, _) in enumerate(q['f']):
                    p = v[f]
                    nrm = np.zeros(3)
                    for i in range(len(f)):  # Newell
                        a, b = p[i], p[(i + 1) % len(f)]
                        nrm += np.cross(a, b)
                    nrm /= max(np.linalg.norm(nrm), 1e-12)
                    normals.append(nrm)
                    for i in f:
                        at.setdefault(i, []).append(k)
                known = {}
                for k, (f, worn) in enumerate(q['f']):
                    faces.append([start + i for i in f])
                    mid = v[f].mean(0)
                    for i in f:
                        if q['smooth']:
                            m = sum(normals[j] for j in at[i] if normals[j] @ normals[k] > 0.55)
                            m = m / max(np.linalg.norm(m), 1e-9)
                        else:
                            m = normals[k]
                        t = (v[i][1] - low) / max(high - low, 1e-6)
                        c = q['a'] if q['b'] is None else q['a'] * t + q['b'] * (1 - t)
                        if not shine:
                            key = (i, tuple(np.round(m, 2)))
                            if key not in known:
                                # Looked at from a little inside the face, so that a corner against a wall is not black.
                                o = to_blender((v[i] * 0.88 + mid * 0.12 + normals[k] * 0.004)[None])[0]
                                nb = to_blender(m[None])[0]
                                hid = 0.0
                                for r in rays:
                                    d = r if r @ nb > 0 else -r
                                    hit = tree.ray_cast(Vector(o), Vector(d), reach)
                                    if hit[0] is not None:
                                        # Inside another piece the corner is never seen: only a little dark, or the whole face turns black.
                                        hid += (1 - hit[3] / reach) * (0.25 if hit[1].dot(Vector(d)) > 0 else 1)
                                known[key] = min(1, hid / len(rays) * 1.3)
                            c = c * (1 - shade * known[key]) * (1 + sun * m[1] + sun * 0.35 * m[2])
                            if worn:
                                c = c * q['edge']
                            if floor:
                                c = c * (0.62 + 0.38 * min(1, v[i][1] / 0.35))
                        colors.append(c)
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(verts, [], faces)
            ob = bpy.data.objects.new(name + ('-light' if shine else ''), mesh)
            bpy.context.collection.objects.link(ob)
            layer = mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
            col = np.concatenate([linear(np.clip(np.array(colors), 0, 1)), np.ones((len(colors), 1))], 1)
            layer.data.foreach_set('color', col.ravel())
            mesh.color_attributes.active_color = layer
            mesh.materials.append(material('lit_shine' if shine else 'solid'))
            i = 0
            for q in group:
                for _ in q['f']:
                    mesh.polygons[i].use_smooth = q['smooth']
                    i += 1
            out.append(ob)
        return out


def count(objects):
    n = 0
    for o in objects:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n

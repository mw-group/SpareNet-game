import bmesh
from mathutils.bvhtree import BVHTree
def check(mesh):
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    def fmt(f):
        return [v.index for v in f.verts]
    def separate(x,y):
        a,b=bm.faces[x],bm.faces[y]
        return x<y and not (set(a.verts)&set(b.verts))
    intersects=[(fmt(bm.faces[x]),fmt(bm.faces[y])) for x,y in tree.overlap(tree) if separate(x,y)]
    print('Intersections:',len(intersects),intersects[:30])
    assert not intersects
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert all(f.calc_area()>1e-7 for f in bm.faces)
    badfaces=[]
    for f in bm.faces:
        assert len(f.verts)==3
        p0,p1,p2=[l[bm.loops.layers.uv.active].uv for l in f.loops]
        if abs((p1-p0).cross(p2-p0))<1e-9:badfaces.append(fmt(f))
    print('collapsed UVs',badfaces)
    assert not badfaces
    ids=set(bm.verts)
    vol=[]
    while ids:
        start=ids.pop()
        vs={start};fs=set()
        while vs:
            v=vs.pop()
            fs.update(v.link_faces)
            for e in v.link_edges:
                u=e.other_vert(v)
                if u in ids:
                    ids.remove(u);vs.add(u)
        vol.append((sum(f.normal.dot(f.verts[0].co)*f.calc_area() for f in fs)/3,len(fs)))
    print('volumes',vol)
    assert len(vol)==3 and all(v>0 for v,n in vol)
    bm.free()

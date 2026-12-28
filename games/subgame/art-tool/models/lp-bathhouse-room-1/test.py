"""Audit the unlit room with its pane boundaries joined to the stone frames."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict

def check(*objects):
    pos,ids,tris=[],{},[]
    for ob in objects:
        me=ob.data
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            f=[]
            for i in t.vertices:
                co=tuple(me.vertices[i].co)
                if co not in ids:
                    ids[co]=len(pos)
                    pos.append(Vector(co))
                f.append(ids[co])
            tris.append(tuple(f))
    ed=defaultdict(list)
    for t in tris:
        for i,j in zip(t,t[1:]+t[:1]):
            ed[tuple(sorted((i,j)))].append((i,j))
    assert all(len(e)==2 and e[0]==e[1][::-1] or
               len(e)==1 and all(pos[i].z<-.099 for i in e[0]) for e in ed.values())
    shortest=min((pos[i]-pos[j]).length for i,j in ed)
    assert shortest>=.01
    print(f'Minimum edge {shortest*1000:.2f} mm. Consistent winding, open only under stage.')
    # Exclude edge neighbours. Tangency at a tipped tub is allowed if the
    # entire tub triangle remains on or above the flat playing surface.
    bvh=BVHTree.FromPolygons(pos,tris,all_triangles=True)
    for i,j in bvh.overlap(bvh):
        if i>=j or set(tris[i]).intersection(tris[j]):continue
        def plane(f):return all(pos[k].z==0 for k in f)
        def rests(f):
            return all(pos[k].z>=0 and 1.68<abs(pos[k].x)<2.13 and 4.39<abs(pos[k].y)<4.8 for k in f) and not plane(f)
        assert (plane(tris[i]) and rests(tris[j])) or (plane(tris[j]) and rests(tris[i])),(i,j)
    print('Triangle intersection audit passed.')

from mathutils.bvhtree import BVHTree
def audit(m):
    me=m.me
    triangles=[tuple(t.vertices) for t in me.loop_triangles]
    tags=[m.parts[t.polygon_index] for t in me.loop_triangles]
    tree=BVHTree.FromPolygons(m.verts,triangles,all_triangles=True)
    overlaps=[(a,b,tags[a],tags[b]) for a,b in tree.overlap(tree) if a<b and not set(triangles[a])&set(triangles[b])]
    degenerate=[];tiny=[];bad_uv=[]
    for i,t in enumerate(me.loop_triangles):
        a,b,c=[Vector(m.verts[j]) for j in t.vertices]
        if t.area<.000001:degenerate.append((tags[i],i))
        if min((a-b).length,(a-c).length,(b-c).length)<.02999:tiny.append((tags[i],i))
        uv=[Vector(m.tex[j]) for j in t.loops]
        if abs((uv[1]-uv[0]).cross(uv[2]-uv[0]))<1.e-9:bad_uv.append((tags[i],i))
    print(m.name,'triangle overlaps',len(overlaps),overlaps[:12],'DEGENERATE',degenerate[:10],'short edges',len(tiny),tiny[:10],'flat UV',len(bad_uv),bad_uv[:10])
    if tiny:print([(tags[a],m.verts[k],m.verts[j],round((Vector(m.verts[k])-Vector(m.verts[j])).length,4)) for _,a in tiny for k,j in zip(triangles[a],triangles[a][1:]+triangles[a][:1]) if (Vector(m.verts[k])-Vector(m.verts[j])).length < .02999][:18])
    if overlaps:
        for a,b,_,_ in overlaps[:3]:
            print([m.verts[j] for j in triangles[a]],[m.verts[j] for j in triangles[b]])
    assert not overlaps and not degenerate and not tiny and not bad_uv
import clearance
for m in models.values():
    audit(m)
    assert not clearance.pairs(m)

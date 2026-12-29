# Test the closed game components in bind space and through the working cycles.
from mathutils.bvhtree import BVHTree
def testmesh(objs,model,check_self=False):
    trees=[]
    for p in objs:
        me=p.me
        pts=[model[p.bone]@(V(v)*.001) for v in p.v]
        tree=BVHTree.FromPolygons(pts,[i.vertices[:] for i in me.polygons],all_triangles=True)
        if check_self:
            for i,j in tree.overlap(tree):
                if "report" in argv and not set(me.polygons[i].vertices[:])&set(me.polygons[j].vertices[:]): print("self",p.name,[vec(p.v[v]) for v in me.polygons[i].vertices],[vec(p.v[v]) for v in me.polygons[j].vertices]);break
                assert set(me.polygons[i].vertices[:])&set(me.polygons[j].vertices[:]),(p.name,i,j)
            uv=np.array([l.uv[:] for l in me.uv_layers.active.data]).reshape(-1,3,2)
            ab=uv[:,1]-uv[:,0];ac=uv[:,2]-uv[:,0]
            area=np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])*4096**2
            assert area.min()>.001,(p.name,area.min())
        for q,other in trees:
            if "report" in argv:
                hit=tree.overlap(other)
                if hit:
                    i,j=hit[0];print("collision",p.name,q.name,len(hit),[vec(p.v[v]) for v in me.polygons[i].vertices],[vec(q.v[v]) for v in q.me.polygons[j].vertices])
            else:assert not tree.overlap(other),(p.name,q.name)
        trees.append((p,tree))
testmesh(vm,solve('idle',0)[1],True)
testmesh(wm,{j:B for j in range(38,49)},True)
if 'report' in argv:sys.exit(0)
for act in ['fire','aim-fire','reload-shell']:
    for frame in range(animations[act]+1):testmesh(vm,solve(act,frame)[1])
print('No mesh intersections in sampled working cycles')

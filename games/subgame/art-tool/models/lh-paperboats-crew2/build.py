exec(open('fileio.py').read())
exec(open('geometry.py').read())
import bmesh
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
oldmat=old.data.materials[0]
mesh=bpy.data.meshes.new('bee')
mesh.from_pydata(P*.001,[],F)
mesh.update()
lay=mesh.uv_layers.new()
for f,uv in zip(mesh.polygons,UV):
    for i,(x,y) in zip(f.loop_indices,uv):lay.data[i].uv=(x/1024,1-y/1024)
bm=bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
print('volume',bm.calc_volume(signed=True))
assert min(e.calc_length() for e in bm.edges)>.008
bm.to_mesh(mesh)
bm.free()
old.data=mesh
obj=old
mesh.materials.append(oldmat)
for p in mesh.polygons:p.use_smooth=True
obj.vertex_groups.clear()
for n,weights in zip(names,W.T):
    group=obj.vertex_groups.new(name=n)
    for i,w in enumerate(weights):
        if w>0:group.add([i],w,'REPLACE')
mesh.calc_loop_triangles()
tri=np.array([t.vertices[:] for t in mesh.loop_triangles])
triloop=np.array([t.loops[:] for t in mesh.loop_triangles])
ttag=np.array([tags[t.polygon_index] for t in mesh.loop_triangles])
def deformed(act,t):
    M=poses(act,t)
    return np.einsum('ji,ikl,jl->jk',W,M,np.c_[P*.001,np.ones(len(P))])[:,:3]
def intersections(p):
    b=BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True)
    return [(i,j) for i,j in b.overlap(b) if i<j and not (set(tri[i])&set(tri[j]))]
assert not intersections(P)
for stage in ('atlas','surface','save'):
    filename=stage+'.py'
    exec(compile(open(filename).read(),filename,'exec'))

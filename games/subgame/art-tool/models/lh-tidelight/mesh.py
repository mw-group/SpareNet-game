import bpy,bmesh,mathutils,sculpt as sc, numpy as np
from collections import Counter,defaultdict
def build():
    # orient continuous manifold then split into original draw objects
    mesh=bpy.data.meshes.new('control')
    groups=[(key,*p) for key in sc.F for p in sc.F[key]]
    mesh.from_pydata(sc.P,[],[p[2] for p in groups])
    mesh.update()
    m=bmesh.new();m.from_mesh(mesh)
    print('nonmanifold',len([e for e in m.edges if not e.is_manifold]),'unused',len([v for v in m.verts if not v.link_edges]))
    bmesh.ops.recalc_face_normals(m,faces=list(m.faces))
    m.to_mesh(mesh)
    m.free()
    mesh.update()
    groups2=[]
    for tri in mesh.loop_triangles:
        key,t,ids,u=groups[tri.polygon_index]
        l=list(tri.vertices);coords=[u[ids.index(i)] for i in l]
        groups2.append((key,t,l,coords))
    return groups2
def diagnose(groups,P=None,verbose=False):
    if P is None:P=sc.P
    ids=[l for k,t,l,u in groups]
    tree=mathutils.bvhtree.BVHTree.FromPolygons(P,ids,all_triangles=True)
    result=Counter()
    for a,b in tree.overlap(tree):
        if b<a or set(ids[a])&set(ids[b]):continue
        tag=tuple(sorted((groups[a][1],groups[b][1])))
        result[tag]+=1
        if verbose and result[tag]<3:
            print(tag,' '.join(str((np.mean([P[i] for i in ids[k]],axis=0)).astype(int)) for k in (a,b)))
    print('intersections',sum(result.values()),result)
    return sum(result.values())
def objects(groups,arm,tex):
    objs=[]
    for name in ['wax','solid']:
        old=bpy.data.materials.get(name)
        if old:old.name='previous'+name
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=tex
        mat.node_tree.nodes.active=node
        mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
    for name in sc.F:
        bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
        m=bpy.data.meshes.get(name)
        if m:m.name='previous'+name
        faces=[];uvs=[];vs={}
        for key,t,l,uv in groups:
            if name!=key:continue
            faces.append([vs.setdefault(idx,len(vs)) for idx in l])
            x,y,w,h,r,rot=sc.tiles[t]
            for a,b in uv:
                a,b=(b/r,a) if rot else (a,b/r)
                uvs.append(((x+w*a)/1024,1-(y+h*b)/1024))
        me=bpy.data.meshes.new(name);me.from_pydata([sc.P[k]*.001 for k in vs],[],faces)
        me.update()
        for p in me.polygons:p.use_smooth=True
        u=me.uv_layers.new(name='Paint')
        for loop,uv in zip(u.data,uvs):loop.uv=uv
        ob=bpy.data.objects.new(name,me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(bpy.data.materials['solid' if name=='frame' else 'wax'])
        ob.parent=arm
        mod=ob.modifiers.new('Deform','ARMATURE');mod.object=arm
        for bone in arm.data.bones:ob.vertex_groups.new(name=bone.name)
        for j,i in vs.items():
            for bone,w in sc.W[j].items():ob.vertex_groups[bone].add([i],w,'REPLACE')
        objs.append(ob)
    return objs

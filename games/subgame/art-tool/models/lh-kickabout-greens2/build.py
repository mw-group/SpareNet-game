import json
from sculpt import *
import bpy,bmesh
from mathutils.bvhtree import BVHTree
def build(body):
    surface=bpy.data.meshes.new("market")
    # remove unused control points around the ear and arm attachments
    used=sorted({i for pts,u,c in F for i in pts})
    new={p:i for i,p in enumerate(used)}
    surface.from_pydata([np.array(P[i])*.001 for i in used],[],[[new[p] for p in pts] for pts,u,c in F])
    mat=body.data.materials[0]
    body.data=surface
    surface.materials.append(mat)
    for bone in body.parent.data.bones:body.vertex_groups.new(name=bone.name)
    for i,p in enumerate(used):
        assert abs(sum(W[p].values())-1)<.001
        for name,value in W[p].items():
            body.vertex_groups[name].add([i],value,'REPLACE')
    uv=surface.uv_layers.new(name='Atlas')
    # independent paint coordinates survive triangulation and normal propagation
    paint=surface.uv_layers.new(name='Brush')
    names=list(charts)
    facepiece=surface.attributes.new('chart','INT','FACE')
    for face,(_,values,c) in zip(surface.polygons,F):
        facepiece.data[face.index].value=names.index(c)
        for i,coord in zip(face.loop_indices,values):
            uv.data[i].uv=coord[:2]
            paint.data[i].uv=coord[2:]
    b=bmesh.new()
    b.from_mesh(surface)
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    if b.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(b,faces=b.faces[:])
    bmesh.ops.triangulate(b,faces=b.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    b.to_mesh(surface); b.free()
    surface.update()
    print('used',len(used),len(surface.polygons))
    surface.shade_smooth()
    inspect(surface,True)
    return surface
def inspect(surface,verbose=False):
    b=bmesh.new()
    b.from_mesh(surface)
    print('manifold', all(e.is_manifold and e.is_contiguous for e in b.edges),'signed vol',b.calc_volume(signed=True),'minedge',min(e.calc_length() for e in b.edges), 'bounds',np.array([v.co for v in b.verts]).min(0),np.array([v.co for v in b.verts]).max(0))
    b.free()
    tree=BVHTree.FromPolygons([v.co for v in surface.vertices],[p.vertices for p in surface.polygons],all_triangles=True)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(surface.polygons[a].vertices).intersection(surface.polygons[b].vertices)]
    print('intersections',len(pairs))
    for x,y in pairs[:30] if verbose else []:
        print('  ',*[str(p.index)+str([round(t*1000) for t in p.center]) for p in [surface.polygons[x],surface.polygons[y]]])
def bake(surface):
    import os,subprocess,sys
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    # Visibility under a warm sky, integrated over the hemisphere of every vertex.
    tree=BVHTree.FromPolygons([v.co for v in surface.vertices],[p.vertices for p in surface.polygons],all_triangles=True)
    rays=92
    ao=[]
    for v in surface.vertices:
        n=v.normal
        u=n.orthogonal().normalized()
        b=n.cross(u)
        tot=0
        for i in range(rays):
            a=2.39996*i; h=sqrt((i+.5)/rays)
            d=(u*cos(a)+b*sin(a))*sqrt(1-h*h)+n*h
            dist=tree.ray_cast(v.co+n*.002,d,.24)[3]
            if dist!=None:tot+=1-min(dist/.24,1)**.72
        ao.append(tot/rays)
    uv=surface.uv_layers['Atlas']
    brush=surface.uv_layers['Brush']
    attrs=surface.attributes['chart'].data
    names=list(charts)
    batch={}
    for poly in surface.polygons:
        name=names[attrs[poly.index].value]
        batch.setdefault(name,[]).append([[*uv.data[i].uv,*brush.data[i].uv,*[1000*x for x in surface.vertices[j].co],*surface.vertices[j].normal,ao[j]] for i,j in zip(poly.loop_indices,poly.vertices)])
    out={k:dict(tris=batch[k],size=charts[k]) for k in names}
    json.dump(out,open('tmp/patches.json','w'))
    subprocess.run(['/opt/homebrew/bin/python3','-B','paint.py'],check=True)
    packing=json.load(open('tmp/rects.json'))
    for poly in surface.polygons:
        x,y,w,h,swap=packing[names[attrs[poly.index].value]]
        for i in poly.loop_indices:
            a,b=uv.data[i].uv
            if swap:a,b=b,a
            uv.data[i].uv=((x+a*w)/1024,1-(y+b*h)/1024)
    surface.uv_layers.remove(brush); surface.attributes.remove(surface.attributes['chart'])

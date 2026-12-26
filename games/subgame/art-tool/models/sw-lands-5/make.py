"""Build the six distance meshes, then read them back for the proof.

    node blender.mjs make.py
    python3 sheet.py             # only the GLB checks, notes and sheet
    python3 make.py --portable   # headless fallback if macOS cannot start Blender

Patterns are expressed as (right, up, towards player) in metres. All atlas
landmarks are pixels from the upper left of the original JPEG.
"""
import sys
from pathlib import Path
import subprocess
import shutil
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import numpy as np
from glb_io import write, limits
from patterns import build

def blender_mesh(name, matname, atlas, pts, faces):
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = bpy.data.materials.new(matname)
    material.use_nodes=True
    nodes=material.node_tree.nodes
    nodes.clear()
    paint = nodes.new('ShaderNodeTexImage')
    paint.image=bpy.data.images.load(str(atlas))
    emit = nodes.new('ShaderNodeEmission')
    output = nodes.new('ShaderNodeOutputMaterial')
    material.node_tree.links.new(paint.outputs[0],emit.inputs[0])
    material.node_tree.links.new(emit.outputs[0],output.inputs[0])
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x,-z,y) for x,y,z in pts],[],[f for f,t in faces])
    mesh.materials.append(material)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    uv=mesh.uv_layers.new()
    for face, (verts, coords) in zip(mesh.polygons,faces):
        for j,(u,v) in zip(face.loop_indices,coords):
            uv.data[j].uv=(u/1024,1-v/1024)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_contiguous for e in bm.edges)
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    # Read evaluated loop data, including any corners flipped by bmesh.
    verts=[(v.co.x,v.co.z,-v.co.y) for v in mesh.vertices]
    faces=[]
    uv=mesh.uv_layers.active.data
    for f in mesh.polygons:
        assert f.area > 0.00001 and len(f.vertices)==3
        faces.append((list(f.vertices), [(uv[k].uv.x,1-uv[k].uv.y) for k in f.loop_indices]))
    return verts,faces

def portable_mesh(pts, faces):
    # The same hand-built mesh and corner UVs. Use shared edges to orient
    # the faces when Blender cannot initialize IOSurface on a busy host.
    links={}
    for i,(tri,uv) in enumerate(faces):
        for a,b in zip(tri,tri[1:]+tri[:1]):
            links.setdefault(tuple(sorted((a,b))),[]).append((i,a<b))
    flip={0:False}
    while len(flip)!=len(faces):
        count=len(flip)
        for (a,sa),(b,sb) in links.values():
            if a in flip:flip[b]=flip[a]^(sa==sb)
            if b in flip:flip[a]=flip[b]^(sa==sb)
        assert count<len(flip)
    volume=sum((-1 if flip[i] else 1)*np.linalg.det(np.array(pts)[tri])
               for i,(tri,uv) in enumerate(faces))
    result=[]
    for i,(tri,uv) in enumerate(faces):
        if flip[i]!=(volume<0):
            tri,uv=tri[::-1],uv[::-1]
        result.append((tri, [(x/1024,y/1024) for x,y in uv]))
    return pts,result

def make(key,portable):
    shut = key=='wardrobe-shut'
    name = 'wardrobe' if shut else 'hard'
    material = 'Linen & walnut' if shut else 'set'
    atlas = root/'refs'/('shutin.jpg' if shut else 'drop.jpg')
    points,pattern=build(key)
    if portable:
        verts,faces=portable_mesh(points,pattern)
    else:
        verts,faces=blender_mesh(name,material,atlas,points,pattern)
    print(key,len(verts),'points',len(faces),'triangles')
    assert len(faces)<=limits[key]
    # Interchange stores a different index for each UV or normal split.
    # Pack the source bytes directly to avoid any JPEG conversion.
    verts=np.array(verts,dtype='<f4')
    pos,norm,tex,ids=[],[],[],[]
    remap={}
    for indices,uv in faces:
        a,b,c=verts[indices].astype(float)
        normal=np.cross(b-a,c-a)
        normal=tuple(np.round(normal/np.linalg.norm(normal),7))
        for vi,(u,v) in zip(indices,uv):
            corner=(vi,normal,u,v)
            if corner not in remap:
                remap[corner]=len(pos)
                pos.append(verts[vi])
                norm.append(normal)
                tex.append((u,v))
            ids.append(remap[corner])
    write(root/'out'/('sw-'+key+'-far.glb'),name,material,pos,norm,tex,ids,atlas.read_bytes())

if __name__=='__main__':
    (root/'out').mkdir(exist_ok=True)
    portable='--portable' in sys.argv
    for key in limits: make(key,portable)
    if '--models-only' not in sys.argv:
        python=sys.executable if portable else (shutil.which('python3') or '/opt/homebrew/bin/python3')
        subprocess.run([python,str(root/'sheet.py')],check=True,cwd=root,timeout=75)

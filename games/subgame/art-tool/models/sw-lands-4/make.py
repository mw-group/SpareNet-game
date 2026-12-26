"""Run with node blender.mjs make.py, then python3 sheet.py.
Blender does the mesh construction. The encoder copies the original atlas verbatim.
"""
from pathlib import Path
import sys, os, time, json, struct, hashlib
import bpy,bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
from forms import crest_a,crest_b,bracing
def glb(obj,image,path):
    mesh=obj.data
    arrays=[[],[],[],[]]
    uv=mesh.uv_layers.active.data
    indices={}
    def y_up(v):return (float(v.x),float(v.z),float(-v.y))
    for f in mesh.polygons:
        for k in f.loop_indices:
            pt=mesh.vertices[mesh.loops[k].vertex_index].co
            tex=uv[k].uv
            key=(y_up(pt),y_up(f.normal),(tex.x,1-tex.y))
            if key not in indices:
                indices[key]=len(indices)
                for row,values in zip(arrays,key):row.append(values)
            arrays[3].append(indices[key])
    views=[];data=bytearray(); acc=[]
    def add(b,target=None):
        view=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:view['target']=target
        views.append(view)
        data.extend(b);data.extend(b'\0'*(-len(b)%4))
    for j,a in enumerate(arrays):
        x=np.array(a,dtype='<f4' if j!=3 else '<u2')
        add(x.tobytes(),34963 if j==3 else 34962)
        entry=dict(bufferView=j,count=len(x),type=['VEC3','VEC3','VEC2','SCALAR'][j],componentType=5123 if j==3 else 5126)
        if j==0:entry.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        acc.append(entry)
    add(image.read_bytes())
    attrib=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2)
    mat=dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})
    g=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / cut timber'),
      scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],
      meshes=[dict(name=mesh.name,primitives=[dict(attributes=attrib,indices=3,material=0,mode=4)])],
      extensionsUsed=['KHR_materials_unlit'],materials=[mat],textures=[dict(source=0)],
      images=[dict(bufferView=4,mimeType='image/jpeg')],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc)
    j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\x00')+data)
def build(pattern,atlas):
    pattern.check()
    mesh=bpy.data.meshes.new('hard')
    obj=bpy.data.objects.new('hard',mesh)
    bpy.context.collection.objects.link(obj)
    mesh.from_pydata(pattern.pts,[],pattern.tris)
    mesh.update()
    assert not mesh.validate(verbose=True)
    tex=mesh.uv_layers.new(name='UVMap')
    for f,uv in zip(mesh.polygons,pattern.uvs):
        for lid,(u,v) in zip(f.loop_indices,uv):
            tex.data[lid].uv=(u/1024,1-v/1024)
    mat=bpy.data.materials.new('set');mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear()
    tx=nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(atlas.resolve()),check_existing=True)
    shader=nodes.new('ShaderNodeEmission')
    out=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tx.outputs[0],shader.inputs[0]);mat.node_tree.links.new(shader.outputs[0],out.inputs[0])
    mesh.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(x.is_manifold for x in bm.verts)
    tree=BVHTree.FromBMesh(bm)
    pairs=tree.overlap(tree)
    bm.faces.ensure_lookup_table()
    bad=[(i,j,pattern.tags[i],pattern.tags[j]) for i,j in pairs if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    print('Non-adjacent intersections:',len(bad),bad[:14])
    print('Volume',round(bm.calc_volume(signed=True),4))
    bm.to_mesh(mesh);bm.free();mesh.update()
    glb(obj,atlas,base/'out'/(pattern.name+'.glb'))
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.data.materials.remove(mat)
    return len(bad)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    (base/'out').mkdir(exist_ok=True)
    bad=0
    for factory in (crest_a,crest_b,bracing):
        for lod in (False,True):
            bad+=build(factory(lod),base/'refs'/('shaft.jpg' if factory==bracing else 'drop.jpg'))
    print('Total intersections',bad)
    assert not bad
if __name__=='__main__':main()

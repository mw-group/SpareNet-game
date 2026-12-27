"""Build The High Pan in Blender 5.1. All dimensions here are in metres, Z up.
node blender.mjs make.py -- build
for pass in near far street room distance review; do node blender.mjs make.py -- "$pass"; done
python3 audit.py
python3 sheet.py
"""
import sys, time, math, os, json, hashlib, struct
from pathlib import Path
from math import pi,cos,sin,sqrt,radians,atan2
import bpy, bmesh
from mathutils import Vector, Matrix
import numpy as np
root=Path.cwd()
sys.path.insert(0,str(root))
from forms import *
from validation import intersects
from lay import relax
args=sys.argv[sys.argv.index('--')+1:]
args=[a for a in args if a!='--']
out=root/'out'
out.mkdir(exist_ok=True)
(root/'tmp').mkdir(exist_ok=True)
tex=(root/'refs/high.jpg').read_bytes()

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mesh_object(form):
    # Keep control polygons and shared loops all the way through the Blender build.
    m=bpy.data.meshes.new('hard')
    m.from_pydata(form.v,[],[f for f,uv in form.faces])
    m.update()
    uv=m.uv_layers.new(name='UVMap')
    for p,(_,coords) in zip(m.polygons,form.faces):
        assert len(p.loop_indices)==len(coords)
        for l,(u,v) in zip(p.loop_indices,coords):
            uv.data[l].uv=(u/1024,1-v/1024)
    if m.validate(verbose=True): raise ValueError('invalid mesh')
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    print('  open',sum(e.is_boundary for e in bm.edges),'bad',sum(not e.is_manifold and not e.is_boundary for e in bm.edges),'min area',round(min(f.calc_area() for f in bm.faces),7))
    assert all(e.is_boundary or e.is_manifold for e in bm.edges)
    bm.to_mesh(m)
    bm.free()
    m.update()
    ob=bpy.data.objects.new('hard',m)
    bpy.context.collection.objects.link(ob)
    return ob

def glb(ob,dst):
    # Export the triangulated Blender result, with a byte-for-byte JPEG bufferView.
    m=ob.data
    pos=[];norm=[];uv=[];idx=[]; lookup={}
    for p in m.polygons:
        for k in p.loop_indices:
            i=m.loops[k].vertex_index
            x,y,z=m.vertices[i].co
            nx,ny,nz=p.normal
            u,v=m.uv_layers.active.data[k].uv
            key=(i,nx,ny,nz,u,v)
            if key not in lookup:
                lookup[key]=len(pos)
                pos.append([x,z,-y]);norm.append([nx,nz,-ny]);uv.append([u,1-v])
            idx.append(lookup[key])
    data=bytearray();views=[];accessors=[]
    def view(b):
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
        data.extend(b);data.extend(bytes(-len(data)%4))
        return len(views)-1
    for array,ty in [(pos,'VEC3'),(norm,'VEC3'),(uv,'VEC2'),(idx,'SCALAR')]:
        a=np.asarray(array,dtype='<u2' if ty=='SCALAR' else '<f4')
        ac=dict(bufferView=view(a.tobytes()),componentType=5123 if ty=='SCALAR' else 5126,count=len(a),type=ty)
        if not accessors:
            ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(ac)
    j=dict(asset=dict(version='2.0',generator='Blender 5.1 / High Pan'),extensionsUsed=['KHR_materials_unlit'],
        scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[dict(attributes={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},indices=3,material=0)])],
        materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.0),extensions={'KHR_materials_unlit':{}})],
        textures=[dict(source=0)],images=[dict(bufferView=view(tex),mimeType='image/jpeg',name='high')],accessors=accessors,
        bufferViews=views,buffers=[dict(byteLength=len(data))])
    meta=json.dumps(j,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    dst.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON')+meta+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(dst.stem,len(idx)//3,'tr',len(m.vertices),'v',np.round(np.min([v.co[:] for v in m.vertices],axis=0),3),np.round(np.max([v.co[:] for v in m.vertices],axis=0),3))
def build():
    clear()
    for name,fn,near,far in models:
        for lod in [False,True]:
            form=fn(lod)
            ob=mesh_object(form)
            if not lod and "base" not in args and (root/"refine.json").exists():
                tune=json.loads((root/"refine.json").read_text())
                if name in tune:
                    for v,q in zip(sorted(ob.data.vertices,key=lambda p:p.co[:]),tune[name],strict=True): v.co=q
                    ob.data.update()
            if lod and "raw" not in args and (root/"cages.json").exists():
                cages=json.loads((root/"cages.json").read_text())
                if name in cages:
                    for v,q in zip(sorted(ob.data.vertices,key=lambda p:p.co[:]),cages[name],strict=True): v.co=q
                    ob.data.update()
            intersects(ob.data,"verbose" in args)
            relax(ob,form)
            glb(ob,out/('sw-'+name+('-far' if lod else '')+'.glb'))
            assert len(ob.data.polygons)<=(far if lod else near)
            bpy.data.objects.remove(ob,do_unlink=True)
if not args or 'build' in args:build()
if 'review' in args or 'detail' in args:exec((root/'review.py').read_text())
if any(p in args for p in ('near','far','street','room','distance')):exec((root/'stage.py').read_text())

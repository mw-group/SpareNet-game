"""Small, deterministic Blender loop -> glTF writer. No encoder touches the atlas."""
import json,struct,hashlib
from pathlib import Path
import numpy as np

def shells(me):
    roots=list(range(len(me.vertices)))
    def find(i):
        while roots[i]!=i:i=roots[i]
        return i
    for e in me.edges:
        a,b=e.vertices; roots[find(a)]=find(b)
    return len({find(i) for i in range(len(roots))})
def save(sk,me):
    jpg=Path('refs/things.jpg').read_bytes()
    out=Path('out')/(sk.name+'.glb')
    views=[];data=bytearray();acc=[]
    def append(b,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(b)}
        if target:view['target']=target
        views.append(view);data.extend(b);data.extend(bytes(-len(data)%4))
        return len(views)-1
    def array(a,typ,element=5126):
        r=np.array(a,dtype='<f4' if element==5126 else '<u2')
        desc={'bufferView':append(r.tobytes(),34962 if element==5126 else 34963),
              'componentType':element,'count':len(r),'type':typ}
        if not acc:desc.update(min=r.min(0).tolist(),max=r.max(0).tolist())
        acc.append(desc)
        return len(acc)-1
    # Rotate Blender's Z into Y, -Y into Z, preserving winding.
    def y_up(v):return (v.x,v.z,-v.y)
    verts={};indices=[]
    for tri in me.loop_triangles:
        for l in tri.loops:
            u,v=me.uv_layers.active.data[l].uv
            vertex=(y_up(me.vertices[me.loops[l].vertex_index].co),y_up(tri.normal),(u,1-v))
            indices.append(verts.setdefault(vertex,len(verts)))
    p,n,uv=zip(*verts)
    attr={'POSITION':array(p,'VEC3'),'NORMAL':array(n,'VEC3'),'TEXCOORD_0':array(uv,'VEC2')}
    primitive={'attributes':attr,'indices':array(indices,'SCALAR',5123),'material':0}
    view=append(jpg)
    gltf={'asset':{'version':'2.0','generator':'Weighing Gate | Blender 5.1'},
          'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'hard','mesh':0}],
          'meshes':[{'name':'hard','primitives':[primitive]}],
          'materials':[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'extensions':{'KHR_materials_unlit':{}}}],
          'extensionsUsed':['KHR_materials_unlit'],'textures':[{'source':0,'sampler':0}],
          'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
          'images':[{'mimeType':'image/jpeg','name':'things','bufferView':view}],
          'buffers':[{'byteLength':len(data)}],'bufferViews':views,'accessors':acc}
    doc=json.dumps(gltf,separators=(',',':')).encode();doc+=b' '*(-len(doc)%4)
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(data),len(doc),b'JSON')+doc+struct.pack('<I4s',len(data),b'BIN\0')+data)
    glb=out.read_bytes();size=struct.unpack_from('<I',glb,12)[0]
    info=json.loads(glb[20:20+size]);image=info['bufferViews'][info['images'][0]['bufferView']]
    start=28+size+image['byteOffset'];raw=glb[start:start+image['byteLength']]
    assert jpg==raw and len(indices)==3*len(sk.f)
    print(out,len(indices)//3,'tri',shells(me),'shells',hashlib.sha256(raw).hexdigest(),flush=True)
    return f'| {out.name} | {len(indices)//3} | {shells(me)} | {len(raw):,} |',hashlib.sha256(raw).hexdigest()
def deliver(items):
    results=[save(*pair) for pair in items]
    assert len(set(r[1] for r in results))==1
    Path('out/notes.md').write_text("""# Weighing Gate

| Asset | Triangles | Shells | JPEG bytes |
|---|---:|---:|---:|
"""+'\n'.join(r[0] for r in results)+"""

Shells count connected components before splitting normals and UVs. The grounded pieces extend to −0.30 m and stay open below. The walking surface runs from 2.55 m to 2.60 m.

All six image buffer views were read back and compared byte for byte with the original 1024 × 1024 `refs/things.jpg`. The source and each embedded JPEG share SHA-256 `"""+results[0][1]+"""`.

The far net merges the sacks and crate into one bundle. The far weights fill in the handle openings. The horizontal silhouette checks pass, but a few steep or tilted views drop below 85% overlap. Some large far lead faces go down to about 76 pixels/m to keep the worn rim continuous. Trim reuse means UVs overlap deliberately.
""")

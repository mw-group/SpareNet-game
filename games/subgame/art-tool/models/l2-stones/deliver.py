"""Small deterministic binary glTF writer for the Blender meshes. The image
payload is embedded verbatim so that all sixteen assets have the same texture."""
import bpy,os,json,struct
from pathlib import Path
import numpy as np
from stone import limits
out=Path('out')
def glb(mesh,name,payload):
    # Split at UV seams only. The vertex normals come from the welded skin.
    data=bytearray();views=[];accessors=[]
    def align():
        data.extend(b'\0'*(-len(data)%4))
    def view(blob,target=None):
        align()
        v=dict(buffer=0,byteOffset=len(data),byteLength=len(blob))
        if target:v['target']=target
        views.append(v);data.extend(blob);return len(views)-1
    def acc(a,k):
        a=np.array(a,dtype='<u2' if k=='SCALAR' else '<f4')
        at=dict(bufferView=view(a.tobytes(),34963 if k=='SCALAR' else 34962),
                count=len(a),componentType=5123 if k=='SCALAR' else 5126,type=k)
        if not accessors:at.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(at)
        return len(accessors)-1
    def up(p):return p.x,p.z,-p.y
    positions=[];normals=[];tex=[];idx=[];table={}
    for l,t in zip(mesh.loops,mesh.uv_layers[0].data):
        u,v=t.uv
        key=(l.vertex_index,u,v)
        if key not in table:
            table[key]=len(table)
            p=mesh.vertices[key[0]]
            positions.append(up(p.co));normals.append(up(p.normal));tex.append([u,1-v])
        idx.append(table[key])
    assert len(idx)%3==0 and len(idx)//3<=limits[name]
    assert np.min(tex)>0 and np.max(tex)<1
    at=dict(POSITION=acc(positions,'VEC3'),NORMAL=acc(normals,'VEC3'),TEXCOORD_0=acc(tex,'VEC2'))
    prim=dict(attributes=at,indices=acc(idx,'SCALAR'),material=0,mode=4)
    jpeg=view(payload)
    mat=dict(name='set',pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})
    gl=dict(asset={'version':'2.0','generator':'Slatemoor | Blender '+bpy.app.version_string},
            extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[{'nodes':[0]}],nodes=[dict(name='hard',mesh=0)],
            meshes=[dict(name='hard',primitives=[prim])],materials=[mat],
            images=[dict(name='set',mimeType='image/jpeg',bufferView=jpeg)],textures=[{'source':0}],
            accessors=accessors,bufferViews=views,buffers=[{'byteLength':len(data)}])
    j=json.dumps(gl,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);align()
    path=out/('m2-'+name+'.glb')
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(data),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
def write(group,models):
    out.mkdir(exist_ok=True)
    payload=Path('tmp/colour.jpg').read_bytes()
    for S in group:glb(models[S.name],S.name,payload)
    c={s.name:len(s.f) for s in group}
    rows=['# Slatemoor','',
          'All 16 models share one embedded 1024 × 1024 JPEG. Each model has one connected shell and no loose pieces. Grounded meshes are open below. All six distance meshes are closed.',
          '', '| Model | Triangles | Far model | Triangles |','| --- | ---: | --- | ---: |']
    for name in ['arch','wall-long','wall-low','wall-end','pier','slab-a','slab-b','slab-c','heap','peat']:
        k=name+'-far'
        rows.append(f"| m2-{name} | {c[name]} | {('m2-'+k) if k in c else '—'} | {c.get(k,'—')} |")
    rows.extend(['','The sheet uses the 512 × 512 game texture and hides buried roots. The bridge is shown down to its springings. The wall end has a blocked pointed arch to preserve its solid footprint.','',
        'The slab crowns lose some notches at the distance switch, especially in profile. A few repeats in the quarry rubble are visible up close.',''])
    (out/'notes.md').write_text('\n'.join(rows))

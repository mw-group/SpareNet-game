"""From this folder use node blender.mjs make.py
Optional end stages: --build, --proof, --stage. The full run renders the plate.
"""
import sys, struct, json, hashlib, time
from pathlib import Path
from collections import Counter
import bpy
import numpy as np
T0=time.monotonic()
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from forms import Surface, timbers, horizon, lamp
OUT=ROOT/'out'; TMP=ROOT/'tmp'
for directory in [OUT,TMP]: directory.mkdir(exist_ok=True)
TEX=ROOT/'refs'/'shaft.jpg'
SOURCE=TEX.read_bytes()
DIGEST=hashlib.sha256(SOURCE).hexdigest()
assert DIGEST=='2f8c481a012239e89f0e4453152889262af59b539a10776d6257548ea759ecd5'
models={'sw-splinters':(timbers,170),'sw-splinters-far':(horizon,28),
        'sw-lamp-hang':(lamp,90),'sw-lamp-hang-far':(lambda m:lamp(m,True),12)}

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def meshdata(s):
    me=bpy.data.meshes.new('hard')
    me.from_pydata(s.points,[],s.polys)
    me.update()
    coords=me.uv_layers.new(name='UVMap')
    for face,uv in zip(me.polygons,s.uv):
        for li,(u,v) in zip(face.loop_indices,uv):
            coords.data[li].uv=(u/1024,1-v/1024)
    return me

def export(me,path):
    # Write Blender's evaluated loop triangles directly. An explicit bufferView
    # avoids any image conversion, metadata stripping or JPEG recompression.
    me.calc_loop_triangles()
    coords=me.uv_layers.active.data
    verts={}
    index=[]
    for f in me.loop_triangles:
        for li in f.loops:
            x,y,z=me.vertices[me.loops[li].vertex_index].co
            a,b,c=f.normal
            u,v=coords[li].uv
            key=(x,z,-y,a,c,-b,u,1-v)
            index.append(verts.setdefault(key,len(verts)))
    packed=np.array(list(verts.keys()),dtype='<f4')
    data=bytearray()
    views=[]; access=[]
    def append(raw,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target: view['target']=target
        views.append(view)
        data.extend(raw); data.extend(b'\0'*(-len(data)%4))
        return len(views)-1
    for ar,kind in zip((packed[:,:3],packed[:,3:6],packed[:,6:],np.array(index,dtype='<u2')),
                       ('VEC3','VEC3','VEC2','SCALAR')):
        ix=kind=='SCALAR'
        acc={'bufferView':append(ar.tobytes(),34963 if ix else 34962),'componentType':5123 if ix else 5126,
             'count':len(ar),'type':kind}
        if not access:
            acc.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        access.append(acc)
    blob=append(SOURCE)
    doc={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Pillar'},
         'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'hard','mesh':0}],
         'meshes':[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},
                                                'material':0,'indices':3}]}],
         'materials':[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},
                      'extensions':{'KHR_materials_unlit':{}}}],
         'extensionsUsed':['KHR_materials_unlit'],'textures':[{'source':0,'sampler':0}],
         'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
         'images':[{'bufferView':blob,'mimeType':'image/jpeg','name':'shaft'}],
         'buffers':[{'byteLength':len(data)}],'bufferViews':views,'accessors':access}
    raw=json.dumps(doc,separators=(',',':')).encode('ascii')
    raw+=b' '*(-len(raw)%4)
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(raw)+len(data),len(raw),0x4e4f534a)+raw+
                     struct.pack('<II',len(data),0x004e4942)+data)

def verify(path):
    glb=path.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4s4I',glb)
    assert magic==b'glTF' and version==2 and total==len(glb)
    doc=json.loads(glb[20:20+n])
    def buf(idx):
        v=doc['bufferViews'][idx]; p=28+n+v['byteOffset']
        return glb[p:p+v['byteLength']]
    jpg=buf(doc['images'][0]['bufferView'])
    sha=hashlib.sha256(jpg).hexdigest()
    assert jpg==SOURCE
    def array(idx,w):
        return np.frombuffer(buf(doc['accessors'][idx]['bufferView']),'<u2' if idx==3 else '<f4').reshape(-1,w)
    vs=array(0,3); normals=array(1,3); uv=array(2,2); ix=array(3,3)
    assert len(ix)<=models[path.stem][1]
    # Rejoin normal and UV splits for the topological tests.
    p,inv=np.unique(vs,axis=0,return_inverse=True)
    f=inv.reshape(-1)[ix]
    edges=Counter((a,b) for face in f for a,b in zip(face,np.roll(face,-1)))
    assert all(count==1 for count in edges.values())
    rim=[(a,b) for a,b in edges if (b,a) not in edges]
    assert len(rim)==(3 if path.stem=='sw-lamp-hang' else 0)
    assert all(p[a,1]>2.1999 and p[b,1]>2.1999 for a,b in rim)
    sets=[{i} for i in range(len(p))]
    for a,b in edges:
        if sets[a] is not sets[b]:
            union=sets[a]|sets[b]
            for x in union: sets[x]=union
    parts=set(tuple(sorted(s)) for s in sets)
    pos=vs[ix].astype(float)
    E=pos[:,1:]-pos[:,:1]; cr=np.cross(E[:,0],E[:,1])
    assert (np.linalg.norm(cr,axis=1)>1e-6).all()
    for part in parts:
        mask=np.isin(f[:,0],part)
        assert (pos[mask,0]*cr[mask]).sum()>0
    assert np.min((normals[ix[:,0]]*cr).sum(1)/np.linalg.norm(cr,axis=1))>.9999
    t=uv[ix]*1024.
    U=t[:,1:]-t[:,:1]
    D=np.linalg.svd(np.linalg.pinv(E)@U,compute_uv=False)
    ratio=D[:,0]/D[:,1]
    print(path.stem,len(ix),'triangles',len(parts),'shells',len(rim),'boundary edges',
          'max UV ratio %.3f'%ratio.max(),'bounds',vs.min(0),vs.max(0),'sha256',sha)
    # Test non-adjacent triangles, also across the separate pieces of timber.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    collisions=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(f[a]).intersection(f[b])]
    print('  intersections',collisions)
    assert uv.max()<1 and uv.min()>0
    for j in np.flatnonzero(ratio>1.4999):
        print('  check projection',j,round(ratio[j],3),t[j].round(1).tolist())
    assert not collisions and ratio.max()<=1.5
    # Four pixels inside each painting on both sides of a shared border.
    # Overlapping reuses of a single painting are intentional.
    regions=[(355,0,885,63),(355,63,885,125),(355,125,885,187),
        (355,187,885,249),(526,249,696,301),(859,249,1024,301),
        (263,80,355,389),(931,301,1024,391),(0,887,823,1024),
        (0,389,188,527),(927,603,958,887),(355,559,653,603)]
    for face in t:
        x,y=face.min(0); u,v=face.max(0)
        pad=max(min(x-l,y-b,r-u,d-v) for l,b,r,d in regions)
        assert pad>=3.999,(face,pad)
    return len(ix),len(parts),sha

def build():
    clear()
    info={}
    for name,(buildmesh,limit) in models.items():
        s=Surface(); buildmesh(s)
        me=meshdata(s)
        assert not me.validate()
        path=OUT/(name+'.glb')
        export(me,path)
        info[name]=verify(path)
        bpy.data.meshes.remove(me)
    return info

def notes(info):
    lines=['# Pillar · gallery fittings','',
           '| GLB | Triangles | Shells | JPEG |',
           '| --- | ---: | ---: | --- |']
    for name,(count,shells,sha) in info.items():
        assert sha==DIGEST
        lines.append(f'| {name}.glb | {count} | {shells} | 1024 × 1024 |')
    lines+=['',
            'Five split timbers and two wedges form the fence. The close lamp is open only at the cord’s upper end. Both distance meshes are closed.',
            '',
            '## Texture check',
            '',
            f'All four embedded images match the {len(SOURCE):,} bytes of `refs/shaft.jpg`. The build extracts each JPEG and checks it against the source.',
            '',
            f'**SHA-256** `{DIGEST}`',
            '',
            '## At 45 m',
            '',
            'The far fence closes the narrow gaps. Its grain looks broader and the ends lose some sharpness. The lamp loses the rim studs and its cord narrows from one diagonal.',
            '',
            'Rebuild with `node blender.mjs make.py`. Run `python3 assess.py` for the silhouette and brightness comparison.']
    (OUT/'notes.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':
    info=build()
    notes(info)
    if '--build' not in sys.argv:
        from plate import compose
        compose(ROOT,models,sys.argv)
    print('Elapsed seconds %.2f'%(time.monotonic()-T0))

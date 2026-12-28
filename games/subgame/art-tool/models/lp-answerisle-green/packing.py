"""Pack the evaluated Blender mesh. One primitive, one image and no external data."""
import json, struct, hashlib, math
from pathlib import Path
import bpy, numpy as np
from collections import Counter
from grove import overlaps
from mathutils import Vector

def export(obj,path,image):
    mesh=obj.data
    layer=mesh.uv_layers.active
    def gl(p):return p.x,p.z,-p.y
    # Each Blender loop with a different UV needs a separate glTF index.
    vertices={};faces=[]
    for face in mesh.polygons:
        t=[]
        for i in face.loop_indices:
            vi=mesh.loops[i].vertex_index
            x,y=layer.data[i].uv
            key=(vi,x,y)
            t.append(vertices.setdefault(key,len(vertices)))
        faces.append(t)
    pos=np.asarray([gl(mesh.vertices[k].co) for k,u,v in vertices],'<f4')
    normals=np.asarray([gl(mesh.vertices[k].normal.normalized()) for k,u,v in vertices],'<f4')
    texcoords=np.asarray([(u,1-v) for k,u,v in vertices],'<f4')
    binary=bytearray()
    views=[];acc=[]
    def view(data,target=0):
        rec=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if target:rec['target']=target
        views.append(rec);binary.extend(data);binary.extend(b'\0'*(-len(binary)%4))
        return len(views)-1
    def accessor(a,kind,**kwargs):
        ix=kind=='SCALAR'
        rec=dict(bufferView=view(a.tobytes(),34963 if ix else 34962),count=len(a),componentType=5123 if ix else 5126,type=kind,**kwargs)
        acc.append(rec)
        return len(acc)-1
    attrs=dict(POSITION=accessor(pos,'VEC3',min=pos.min(0).tolist(),max=pos.max(0).tolist()),NORMAL=accessor(normals,'VEC3'),TEXCOORD_0=accessor(texcoords,'VEC2'))
    prim=dict(attributes=attrs,material=0,indices=accessor(np.asarray(faces,'<u2').ravel(),'SCALAR'))
    pic=dict(bufferView=view(image),mimeType='image/jpeg',name='Orchard')
    mat=dict(name='wax',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})
    doc=dict(asset=dict(version='2.0',generator='Island Orchard / Blender '+bpy.app.version_string),scene=0,
        extensionsUsed=['KHR_materials_unlit'],scenes=[dict(nodes=[0])],nodes=[dict(name='soft',mesh=0)],meshes=[dict(name='soft',primitives=[prim])],
        materials=[mat],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=[pic],
        accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,len(binary)+len(j)+28,len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)

def dot(a,b):return (a*b).sum(-1)
def len2(a):return dot(a,a)
def div(a,b):return a/np.maximum(1e-18,b)
def distance(pos,tri,fn):
    # Non-incident triangle pairs. Test each point against the opposite
    # face, then all the segment pairs. Prune with AABBs.
    a=pos[tri];lo=a.min(1);hi=a.max(1)
    i,j=np.where(np.triu((lo[:,None,:] <= hi[None,:,:]+.012).all(2)&(lo[None,:,:] <= hi[:,None,:]+.012).all(2),1))
    keep=~(tri[i,:,None]==tri[j,None,:]).any((1,2))
    i,j=i[keep],j[keep]
    if len(i)==0:return 1,None
    x=a[i];y=a[j]
    ds=np.full(len(i),1.)
    for A,B in [(x,y),(y,x)]:
        b=B[:,0];u=B[:,1]-b;v=B[:,2]-b
        n=np.cross(u,v);nn=len2(n)
        for k in range(3):
            p=A[:,k]-b
            s=dot(np.cross(p,v),n);t=dot(np.cross(u,p),n)
            d=div(dot(p,n)**2,nn)
            ds=np.minimum(ds,np.where((s>=0)&(t>=0)&(s+t<=nn),d,1))
            for l in range(3):
                e=B[:,l]-A[:,k];f=B[:,(l+1)%3]-B[:,l]
                ds=np.minimum(ds,len2(e+np.clip(div(-dot(e,f),len2(f)),0,1)[:,None]*f))
    for k in range(3):
        u=x[:,(k+1)%3]-x[:,k]
        for l in range(3):
            v=y[:,(l+1)%3]-y[:,l]
            n=np.cross(u,v); nn=len2(n)
            p=y[:,l]-x[:,k]
            s=dot(np.cross(p,v),n);t=dot(np.cross(p,u),n)
            ds=np.minimum(ds,np.where((nn>1e-18)&(s>=0)&(s<=nn)&(t>=0)&(t<=nn),div(dot(n,p)**2,nn),1))
    k=ds.argmin()
    return math.sqrt(ds[k]),(i[k],j[k],dot(fn[i[k]],fn[j[k]]))

def topology(data):
    pos,ix=np.unique(data['pos'],axis=0,return_inverse=True)
    tri=ix.ravel()[data['tri']]
    a,b,c=pos[tri].transpose(1,0,2)
    cr=np.cross(b-a,c-a);area=np.linalg.norm(cr,axis=1)
    assert area.min()>1e-8
    fn=cr/area[:,None]
    edges={}
    for j,t in enumerate(tri):
        for i in range(3):
            e=(t[i],t[(i+1)%3]);assert e not in edges
            edges[e]=j
    nb=[(i,edges[(j,k)],edges[(k,j)]) for i,(j,k) in enumerate(edges)]
    angles=np.array([fn[b]@fn[c] for i,b,c in nb])
    worst=[nb[i][1:] for i in np.argsort(angles)[::2][:6]]
    minedge=min(np.linalg.norm(pos[x]-pos[y]) for x,y in edges)
    parent=np.arange(len(pos))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for x,y in edges:parent[root(x)]=root(y)
    shells=len({root(i) for i in parent})
    hits=overlaps([Vector(v) for v in pos],tri.tolist())
    dist,pair=distance(pos,tri,fn)
    A,B,C=data['TEXCOORD_0'][data['tri']].transpose(1,0,2)
    uvarea=((B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]))*.5*1024**2
    print('shells',shells,'crossings',len(hits),'min edge %.2f mm'%(minedge*1000),'min gap %.2f mm'%(dist*1000),pair,'angle %.1f'%math.degrees(math.acos(max(-1,min(angles)))),'worst',worst[:4],'uv min %.2f'%abs(uvarea).min())
    return shells,hits,minedge,dist

def comparison(names,readglb):
    from paint import tiles
    atlas=Path('tmp/orchard.jpg').read_bytes()
    assert atlas.startswith(b'\xff\xd8') and atlas.endswith(b'\xff\xd9')
    assert tuple(bpy.data.images.load(str(Path('tmp/orchard.jpg').resolve())).size)==(1024,1024)
    def labels(doc):
        return tuple(tuple(it['name'] for it in doc[key]) for key in ('nodes','meshes','materials'))
    def box(d):
        return np.stack((d['POSITION'].min(0),d['POSITION'].max(0))).astype('d')
    def origin(d):
        n=d['nodes'][0]
        assert 'matrix' not in n and 'rotation' not in n and 'scale' not in n
        return tuple(n.get('translation',(0,0,0)))
    def coord(x):return ', '.join(f'{v:.4f}' for v in x)
    rows=[]
    for n in names:
        ref,old,_=readglb('refs/'+n+'.glb')
        doc,data,bin=readglb('out/'+n+'.glb')
        assert labels(ref)==labels(doc)==(('soft',),('soft',),('wax',))
        assert origin(ref)==origin(doc)==(0,0,0)
        assert not any(k in doc for k in ('animations','skins','cameras','lights'))
        assert doc['extensionsUsed']==['KHR_materials_unlit']
        assert len(doc['images'])==len(doc['textures'])==len(doc['meshes'][0]['primitives'])==1
        p=doc['meshes'][0]['primitives'][0]
        assert 'targets' not in p and p['material']==0
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.allclose(np.linalg.norm(data['NORMAL'],axis=1),1.,atol=1e-5)
        im=doc['images'][0];assert im['mimeType']=='image/jpeg'
        view=doc['bufferViews'][im['bufferView']]
        start=view.get('byteOffset',0)
        assert bin[start:start+view['byteLength']]==atlas
        # Verify triangle islands are contained in their assigned padded paint charts.
        xy=data['TEXCOORD_0'][data['tri']]*[1024,-1024]+[0,1024]
        valid=np.zeros(len(xy),bool)
        for x,y,w,h in tiles.values():
            valid|=((xy>=[x+5.999,y+5.999])&(xy<=[x+w-5.999,y+h-5.999])).all((1,2))
        assert valid.all()
        limit=680 if n.startswith('leaf') else 360 if n.startswith('bush') else {'pine0':600,'pine3':730,'fruit':550}[n]
        tc=len(data['tri']);assert tc<=limit
        a,b=box(old),box(data)
        diff=abs(np.ptp(b,0)/np.ptp(a,0)-1).max()
        assert diff<.02 and np.max(abs(a-b))<.00001
        print(n, 'bounds delta',np.max(abs(a-b)))
        shells,hits,edge,sep=topology(data)
        assert shells==1 and not hits and edge>=.01 and sep>=.005
        rows.append(f'| {n} | {tc} / {limit} | {shells} | soft / wax | 0, 0, 0 | {coord(b[0])} | {coord(b[1])} | {diff*100:.4f}% |')
    report=[
        '# Island orchard',
        '',
        'All 11 exports use the same embedded 1024 × 1024 JPEG at quality 98. The build compared the image bytes in each GLB. Repeated tufts and wood sections reuse paint on the atlas. Distinct paint regions have at least 12 pixels between their UVs.',
        '',
        '## Reference comparison',
        '',
        'The build read each finished GLB and its namesake in `refs/`. Object and mesh names, material names and origins match in every pair. The two box corners below are common to both files at the precision shown, in metres in glTF X, Y, Z order. Y is up. Error is the largest relative difference in width, height or depth.',
        '',
        '| Model | Triangles / limit | Shells | Mesh / material | Origin | Minimum | Maximum | Error |',
        '|---|---|---|---|---|---|---|---|',
        *rows,
        '',
        'After welding identical positions across UV seams, each model has one closed surface. The checks found no intersecting nonadjacent faces or gaps under 5 mm between disjoint triangles. Each export has normals and one UV set. The sheet shows the above-ground portion of the unlit models. The roots below ground remain in the files.',
        '',
        '## Finish',
        '',
        'The fruit tree keeps its plain green crown. Its reference has no visible fruit. Up close, the repeated flower pairs on the bushes and the angles of the winter twigs are the details I would refine further.',
        '',
        'Rebuild and run the checks with `node blender.mjs make.py` in the project folder.',
        ''
    ]
    Path('out/notes.md').write_text('\n'.join(report))
    print('Shared image',len(atlas),'bytes, SHA-256',hashlib.sha256(atlas).hexdigest())

def test_import(names):
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        path=str(Path('out/'+n+'.glb').resolve())
        assert bpy.ops.import_scene.gltf(filepath=path)=={'FINISHED'}
        obj,=bpy.context.scene.objects
        assert obj.name=='soft' and obj.type=='MESH' and obj.active_material.name=='wax'
        assert len(obj.data.uv_layers)==1 and not obj.data.color_attributes and not obj.data.shape_keys
        assert np.allclose(np.asarray(obj.matrix_world),np.eye(4))
        assert not obj.data.validate()
        print('Reloaded',n,len(obj.data.polygons))

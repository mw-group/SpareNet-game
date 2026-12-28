"""Write a minimal, indexed GLB from Blender's evaluated mesh corners.
Keep the JPEG byte-for-byte and preserve node and datablock names independently.
Read exports back from disk for the release checks.
"""
import bpy,struct,json,hashlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri
from mathutils import Vector
from maps import norm,dot,cross,unit

def export(name,data,cap,source):
    g=source[0]
    node=g['nodes'][0]['name']
    mat=g['materials'][0]['name']
    mesh=g['meshes'][0]['name']
    # Smooth the outer surface, but leave the underside flat.
    for f in data.polygons:f.use_smooth=f.index<cap
    data.update()
    vertices={};tri=[]
    for l in data.loops:
        xyz=data.vertices[l.vertex_index].co
        n=data.corner_normals[l.index].vector
        uv=data.uv_layers[0].data[l.index].uv
        key=(xyz.x,xyz.z,-xyz.y,n.x,n.z,-n.y,uv.x,1.-uv.y)
        tri.append(vertices.setdefault(key,len(vertices)))
    attr=np.array(list(vertices),dtype='<f4')
    access=[];views=[];buf=bytearray()
    def block(b,target=None):
        view={'buffer':0,'byteOffset':len(buf),'byteLength':len(b)}
        if target:view['target']=target
        views.append(view)
        buf.extend(b)
        buf.extend(bytes((-len(buf))%4))
        return len(views)-1
    def arr(v,kind,pos=False):
        view=block(v.tobytes(),34963 if kind=='SCALAR' else 34962)
        info={'bufferView':view,'count':len(v),'type':kind,
              'componentType':5123 if kind=='SCALAR' else 5126}
        if pos:info.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        access.append(info)
        return len(access)-1
    vertex={'POSITION':arr(attr[:,:3],'VEC3',True),
            'NORMAL':arr(attr[:,3:6],'VEC3'),'TEXCOORD_0':arr(attr[:,6:],'VEC2')}
    index=arr(np.array(tri,dtype='<u2'),'SCALAR')
    img=block(Path('tmp/tide.jpg').read_bytes())
    out={
       'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Ebbcourt'},
       'extensionsUsed':['KHR_materials_unlit'],
       'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':node,'mesh':0}],
       'meshes':[{'name':mesh,'primitives':[{'attributes':vertex,'indices':index,'material':0}]}],
       'materials':[{'name':mat,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},
          'metallicFactor':0.0,'roughnessFactor':.75},'extensions':{'KHR_materials_unlit':{}}}],
       'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
       'images':[{'name':'Low tide','mimeType':'image/jpeg','bufferView':img}],
       'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
    header=json.dumps(out,separators=(',',':')).encode()
    header+=b' '*((-len(header))%4)
    b=struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    Path('out',name+'.glb').write_bytes(b)

def loops(uv):
    # Find every chart boundary from the serialized UVs, independent of vertex splits.
    edges=set()
    for tri in uv:
        for i in range(3):
            a,b=tuple(tri[i-1]),tuple(tri[i])
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    successors=dict(edges)
    assert len(successors)==len(edges)
    rings=[]
    while successors:
        start=next(iter(successors))
        ring=[];p=start
        while True:
            ring.append(p);p=successors.pop(p)
            if p==start:break
        rings.append(np.array(ring))
    return rings

def separation(P,Q):
    D=np.roll(Q,-1,axis=0)-Q
    v=P[:,None,:]-Q[None,:,:]
    t=np.clip(dot(v,D)/dot(D,D),0,1)
    return norm(v-t[...,None]*D).min()

def gaps(charts):
    gap=10000
    for i,P in enumerate(charts):
        assert np.min(P)>0 and np.max(P)<1024
        for j,Q in enumerate(charts):
            if j!=i:
                d=separation(P,Q)
                if i<j and d<12:print('CLOSE CHARTS',i,j,d)
                gap=min(gap,d)
    print('Minimum UV padding',gap)
    return gap

def weld(X,F):
    unique,idx=np.unique(X,return_inverse=True,axis=0)
    return unique,idx.reshape(-1)[F]

def topology(P,F):
    # Weld identical positions only, since the bed UV seam splits render vertices.
    X,F=weld(P,F)
    tree=BVHTree.FromPolygons(X,F,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    assert not hits,hits
    links={}
    for t in F:
        for i in range(3):
            a,b=t[i-1],t[i]
            assert b not in links.setdefault(a,set())
            links[a].add(b)
    assert all(a in links[b] for a,S in links.items() for b in S)
    seen=set()
    n=0
    for v in links:
        if v not in seen:
            queue={v};n+=1
            while queue:
                p=queue.pop()
                seen.add(p)
                queue.update(links[p]-seen)
    assert len(X)-3*len(F)//2+len(F)==2
    a,b,c=X[F].transpose(1,0,2)
    nor=np.cross(b-a,c-a)
    assert np.sum(dot(nor,a))>0
    edges=norm(X[F]-X[np.roll(F,1,axis=1)])
    h=norm(nor)/edges.max(1)
    print('edges',edges.min(),'altitude',h.min(),'vertices',len(X),'shells',n)
    assert edges.min()>.01 and h.min()>.01
    # Exact point/face and edge/edge proximity tests on bounding box candidates.
    N=unit(nor)
    tris=X[F]
    lo=tris.min(1);hi=tris.max(1)
    vectors=[Vector(p) for p in X]
    for i,j in zip(*np.where(np.triu(((lo[:,None,:]-hi[None,:,:]<=.005)&(lo[None,:,:]-hi[:,None,:]<=.005)).all(2),1))):
        if set(F[i])&set(F[j]) or N[i]@N[j]<=0:continue
        A=[vectors[a] for a in F[i]]
        B=[vectors[b] for b in F[j]]
        for p,q in [(A,B),(B,A)]:
            for v in p:
                assert (closest_point_on_tri(v,*q)-v).length>=.005,(i,j)
        for ia,va in enumerate(A):
            u=A[ia-1]-va
            for ib,vb in enumerate(B):
                v=B[ib-1]-vb
                w=va-vb
                det=u.dot(u)*v.dot(v)-u.dot(v)**2
                if det>1e-14:
                    r=(u.dot(v)*w.dot(v)-v.dot(v)*w.dot(u))/det
                    t=(u.dot(u)*w.dot(v)-u.dot(v)*w.dot(u))/det
                    if 0<=r<=1 and 0<=t<=1:
                        assert (w+r*u-t*v).length>=.005,(i,j)
    return n

def vec(p):
    return ' × '.join('%.4f'%i for i in p)
def box(p):
    return ' / '.join('('+', '.join('%.4f'%x for x in v)+')' for v in (p.min(0),p.max(0)))
def audit(app):
    charts=[];art=set();coverage=0
    rows=[];bounds=[]
    names=lambda g:tuple(g[a][0]['name'] for a in ['nodes','meshes','materials'])
    for name,limit in zip(app.names,[400,360,360,360,360,360,1160]):
        print('Checking',name)
        r,ref,_,_,_=app.ref[name]
        g,p,f,att,payload=app.parse('out/'+name+'.glb')
        assert len(f)<=limit
        assert names(g)==names(r) and len(g['nodes'])==len(g['materials'])==len(g['meshes'])==1
        assert set(g['nodes'][0])==set(r['nodes'][0])=={'mesh','name'}
        assert len(g['meshes'][0]['primitives'])==1 and set(att)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert abs(norm(att['NORMAL'])-1).max()<1e-5
        n=topology(p,f)
        assert n==1
        uv=att['TEXCOORD_0'][f].astype(float)*[1024,-1024]+[0,1024]
        jac=cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0])
        assert jac.min()>0
        coverage+=jac.sum()/2
        chart=loops(uv)
        assert len(chart)==2
        charts.extend(chart)
        assert len(g['images'])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        v=g['bufferViews'][g['images'][0]['bufferView']]
        jpg=payload[v['byteOffset']:v['byteOffset']+v['byteLength']]
        assert jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9'
        im=bpy.data.images.load(str(app.root/'tmp/tide.jpg'),check_existing=True)
        assert jpg==Path('tmp/tide.jpg').read_bytes() and tuple(im.size)==(1024,1024)
        art.add(hashlib.sha256(jpg).hexdigest())
        delta=abs(np.ptp(p,axis=0)/np.ptp(ref,axis=0)-1).max()*100
        assert delta<.001 and np.allclose(p.min(0),ref.min(0),atol=1.e-6) and np.allclose(p.max(0),ref.max(0),atol=1.e-6)
        rows.append('| %s | %d / %d | %d | %s | %s | %s | %.5f%% |'%(name,len(f),limit,n,*names(g),delta))
        bounds.append('| %s | %s | %s |'%(name,box(p),vec(np.ptp(p,axis=0))))
    assert len(art)==1
    gap=gaps(charts)
    assert gap>=8.
    notes=f"""# Low tide

Seven static meshes, one **1024 × 1024** JPEG. Each GLB embeds identical bytes in its Base Color slot. All light, grain, tide marks and small relief are painted into that image.

## Export check

The build read back all seven GLBs and compared each with its namesake in refs. Every object name, mesh name and material name matched. Each origin is (0, 0, 0) in both files, with identity transforms. The last column gives the largest dimension change on any axis.

| File | Triangles / limit | Shells | Object | Mesh | Material | Change |
|---|---:|---:|---|---|---|---:|
{chr(10).join(rows)}

### Reference and export bounds

Both files in each pair have the same minimum and maximum corners, shown once below in Blender X, Y, Z metres. The models face −Y. The sandbank keeps its submerged datum and the two original light tags.

| File | Min / max | Width × depth × height |
|---|---|---|
{chr(10).join(bounds)}

The audit welded coincident positions for the shell count. It checked closed edges, winding, intersections, 5 mm clearance between disjoint like-facing faces, normals, UVs and the absence of vertex colours. Every chart has positive area. The 14 UV islands use {100*coverage/1024**2:.1f}% of the image, with {gap:.1f} pixels minimum separation. Each submerged underside has a small separate chart.

JPEG SHA-256 `{next(iter(art))}`

## Art notes

I used one sculpt per numbered family. The near rocks lean left at the crown, and the lower island ridges climb to the right. The little shell ribs soften first at distance. The same clefts remain visible across the three variants of each family.

Run `node blender.mjs make.py` here to rebuild. Use `node blender.mjs make.py refs` for the original turnarounds.
"""
    Path('out/notes.md').write_text(notes)

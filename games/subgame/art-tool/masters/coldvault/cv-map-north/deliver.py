"""Emit the exact render data from the three Blender meshes. Verify the GLB in file coordinates."""
import json,struct,math,random
import numpy as np
from mathutils.bvhtree import BVHTree
from structure import S,NAMES
from decor import places
from finishes import samplepath
dst='out/cv-map-north.glb'
def write(objects,names,arrays):
    g=dict(asset={'version':'2.0','generator':'North / Blender 5.1'},scene=0,scenes=[{'nodes':[0,1,2]}],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],textures=[],samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],materials=[],images=[])
    data=bytearray()
    def view(b,target=0):
        idx=len(g['bufferViews'])
        spec=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:spec['target']=target
        g['bufferViews'].append(spec)
        data.extend(b);data.extend(bytes((-len(data))%4))
        return idx
    def access(A,sizes=False):
        ids=A.ndim==1
        wide=ids and A.max()>=65535
        A=np.ascontiguousarray(A,dtype=('<u4' if wide else '<u2') if ids else '<f4')
        assert np.isfinite(A).all()
        a=dict(bufferView=view(A.tobytes(),34963 if ids else 34962),componentType=(5125 if wide else 5123) if ids else 5126,count=len(A),type='SCALAR' if ids else 'VEC'+str(A.shape[1]))
        if sizes:a.update(min=A.min(0).tolist(),max=A.max(0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    for i,n in enumerate(names):
        for suf in ('','_n','_orm'):
            g['images'].append(dict(name=n+suf,mimeType='image/jpeg',bufferView=view(open(samplepath(n,suf),'rb').read())))
            g['textures'].append(dict(sampler=0,source=len(g['textures'])))
        surf=dict(name='north_'+n,pbrMetallicRoughness=dict(baseColorTexture=dict(index=3*i),metallicRoughnessTexture=dict(index=3*i+2)),normalTexture=dict(index=3*i+1),occlusionTexture=dict(index=3*i+2))
        if n=='glass':
            surf['alphaMode']='BLEND';surf['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,.41]
        g['materials'].append(surf)
    for oi,ob in enumerate(objects):
        ps=[]
        g['nodes'].append(dict(mesh=oi,name=ob.name))
        g['meshes'].append(dict(primitives=ps,name=ob.name))
        mesh=ob.data;V,I,N=arrays(mesh)
        mesh.calc_tangents(uvmap='UVMap')
        tg=np.empty((len(I),3),'f');mesh.loops.foreach_get('tangent',tg.ravel())
        sign=np.empty(len(I),'f');mesh.loops.foreach_get('bitangent_sign',sign)
        N=np.empty_like(tg);mesh.loops.foreach_get('normal',N.ravel())
        bad=np.linalg.norm(tg,axis=1)<.99
        if np.any(bad):
            nn=N[bad]
            tt=np.cross(nn,np.eye(3)[np.argmin(abs(nn),axis=1)])
            tg[bad]=tt/np.linalg.norm(tt,axis=1)[:,None]
        mi=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('material_index',mi)
        uv=np.empty((len(I),2),'f');mesh.uv_layers[0].data.foreach_get('uv',uv.ravel());uv[:,1]=1-uv[:,1]
        rgb=np.empty((len(I),4),'f');mesh.color_attributes['Light'].data.foreach_get('color',rgb.ravel())
        def axes(x):return x[:,[0,2,1]]*[1,1,-1]
        for k in np.unique(mi):
            sel=np.repeat(mi==k,3)
            # Welding across matching corners preserves hard and UV boundaries.
            records=np.column_stack((axes(V[I[sel]]),axes(N[sel]),uv[sel],rgb[sel],axes(tg[sel]),np.where(sign[sel]>0,1.,-1.)))
            A,indices=np.unique(records,axis=0,return_inverse=True)
            p=dict(attributes=dict(POSITION=access(A[:,:3],True),NORMAL=access(A[:,3:6]),TEXCOORD_0=access(A[:,6:8]),COLOR_0=access(A[:,8:12]),TANGENT=access(A[:,12:])),material=int(k),indices=access(indices.ravel()))
            ps.append(p)
    g['buffers']=[dict(byteLength=len(data))]
    buf=json.dumps(g,separators=(',',':')).encode()
    buf+=b' '*((-len(buf))%4)
    with open(dst,'wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(buf)+len(data),len(buf),0x4e4f534a))
        f.write(buf);f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
    json.dump(places,open('out/places.json','w'),indent=2,ensure_ascii=False)

def parse(path,omit_glass=False):
    b=open(path,'rb').read()
    tag,ver,L,j,kind=struct.unpack_from('<4sIIII',b)
    assert (tag,ver,L)==(b'glTF',2,len(b))
    g=json.loads(b[20:20+j])
    assert len(g['nodes'])==len(g['meshes'])==3 and len(g['materials'])<=14 and len(g['images'])==3*len(g['materials'])
    for image in g['images']:
        spec=g['bufferViews'][image['bufferView']]
        base=spec['byteOffset']+j+28
        jpg=b[base:base+spec['byteLength']]
        i=jpg.index(b'\xff\xc0')
        assert jpg[:2]==b'\xff\xd8' and struct.unpack_from('>HH',jpg,i+5)==(2048,2048)
    def read(i,b=b):
        a=g['accessors'][i]
        buf=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=28+j+buf['byteOffset'],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]).reshape(a['count'],-1)
    geometry=[];shells={};limits=[1,0]
    def root(v):
        while parents[v]!=v:
            parents[v]=parents[parents[v]];v=parents[v]
        return v
    for n in g['nodes']:
        parents={}
        for p in g['meshes'][n['mesh']]['primitives']:
            if omit_glass and g['materials'][p['material']].get('alphaMode')=='BLEND':continue
            A={k:read(i) for k,i in p['attributes'].items()}
            ix=read(p['indices']).ravel().reshape(-1,3)
            P=A['POSITION'];N=A['NORMAL'];C=A['COLOR_0'][:,:3]
            assert len(A['TEXCOORD_0'])==len(P)==len(C)
            tangent=A['TANGENT'][:,:3]
            assert np.max(np.abs(np.linalg.norm(tangent,axis=1)-1))<.001
            assert np.max(np.abs(np.sum(N*tangent,axis=1)))<.002
            assert np.all(abs(A['TANGENT'][:,3])==1)
            limits=[min(limits[0],round(float(C.min()),6)),max(limits[1],round(float(C.max()),6))]
            T=P[ix];geometry.extend(T)
            area=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
            dots=(area[:,None,:]*N[ix]).sum(2)
            assert np.all(dots>0), (n['name'],T[dots.min(1)<=0][:3])
            assert abs(np.linalg.norm(N,axis=1)-1).max()<.0002
            for f in T:
                a,b,c=[tuple(v) for v in f]
                for v in (a,b,c):parents.setdefault(v,v)
                parents[root(a)]=root(b);parents[root(c)]=root(b)
        shells[n['name']]=len(set(root(v) for v in parents))
    assert limits[0]>=.22 and limits[1]<=1
    return np.asarray(geometry),shells,limits
def validate():
    T,shells,limits=parse(dst)
    assert len(T)<=220000 and all(x==1 for x in shells.values())
    assert len({tuple(sorted(map(tuple,t))) for t in T})==len(T)
    print('GLB',len(T),shells,limits,flush=True)
    tree=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    rng=random.Random(7139)
    incl=[i for i,s in enumerate(S) if s['object'] in ['room-'+m for m in NAMES]]
    cover=[i for i,s in enumerate(S) if s['object'].startswith('cover-') and s['max'][2]<=-10]
    worst={}
    for i in incl:
        # For each collision volume, verify proximity to its visible boundary.
        a,b=S[i]['min'],S[i]['max'];ds=[]
        for k in range(3):
            for h in [a[k],b[k]]:
                for j in range(40):
                    p=[rng.uniform(x,y) for x,y in zip(a,b)]
                    p[k]=h
                    ds.append(tree.find_nearest(p)[3])
        worst[i]=min(ds)
    print('Solids',len(incl),'largest minimum distance',max(worst.values()),[i for i,v in worst.items() if v>.03])
    for i in cover:
        a,b=S[i]['min'],S[i]['max']
        ent=next(p for p in places if p['note'].startswith(S[i]['object']+' '))
        assert abs(ent['x']-(a[0]+b[0])/2)<.0001 and abs(ent['z']-(a[2]+b[2])/2)<.0001 and ent['y']==a[1]
    assert len(cover)==9
    checks=[]
    for j in range(151):
        x=-11+j/25
        for k in range(14):
            z=-12.76+k*.205
            checks.append(tree.find_nearest((x,(x+11)/2,z))[3])
    print('Ramp',len(checks),max(checks))
    # Ray test against only opaque surfaces, including the window returns.
    occluders,_,_=parse(dst,True)
    tree=BVHTree.FromPolygons(occluders.reshape(-1,3).tolist(),np.arange(occluders.size//3).reshape(-1,3).tolist(),all_triangles=True)
    # Camera positions picked in open space on ground, ramp and gallery.
    eyes=[]
    for l,h,n in [(-30,-15,56),(-14,7,66),(8,30,70)]:
        for _ in range(n):
            while True:
                x,z=rng.uniform(l+.36,h-.36),rng.uniform(-21.64,-10.36)
                if -11<x<-5 and z>-12.8:continue
                if any(S[i]['min'][1]<1.8 and S[i]['max'][1]>0 and S[i]['min'][0]-.35<x<S[i]['max'][0]+.35 and S[i]['min'][2]-.35<z<S[i]['max'][2]+.35 for i in incl+cover):continue
                eyes.append((x,1.65,z));break
    for i in range(24):
        x=-10.5+16.8*i/23
        eyes.append((x,1.65+min(3,(x+11)/2),rng.uniform(-12,-10.41)))
    holes=[];boundary=0
    dirs=[]
    for i in range(1536):
        a=i*2.399963229728653; h=1-2*(i+.5)/1536
        r=math.sqrt(1-h*h)
        dirs.append((r*math.cos(a),h,r*math.sin(a)))
    portals=[(-27,-23,0,2.6),(23,27,0,2.6),(3,6.2,3,5.65)]
    for eye in eyes:
        for v in dirs:
            p,n,id,d=tree.ray_cast(eye,v,90.)
            if p is not None and n.dot(v)<0:continue
            if v[2]>.00001:
                w=(-10-eye[2])/v[2]
                x=eye[0]+v[0]*w;y=eye[1]+v[1]*w
                if any(a-.0001<=x<=b+.0001 and c-.0001<=y<=d+.0001 for a,b,c,d in portals):
                    boundary+=1;continue
            holes.append((eye,v,tuple(p) if p else None))
    print('Eye test:',len(eyes),len(eyes)*len(dirs),'portals',boundary,'leaks',len(holes),holes[:4],flush=True)
    report=dict(triangles=len(T),shells=shells,linear=limits,solid_min_distance=worst,cover=cover,ramp_max=max(checks),eyes=len(eyes),rays=len(eyes)*len(dirs),portals=boundary,leaks=len(holes))
    json.dump(report,open('tmp/checks.json','w'),indent=2)
    assert max(checks)<.03 and max(worst.values())<.03 and not holes
    return report

def integrity():
    # Surface audit on the actual exported data.
    T,*_=parse(dst)
    bvh=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    bad=[]
    for i,j in bvh.overlap(bvh):
        if i<j and not set(map(tuple,T[i])).intersection(map(tuple,T[j])):
            bad.append((i,j))
    print('distinct triangle intersection pairs',len(bad),bad[:12],flush=True)
    if bad:
        for i,j in bad[:5]:print(T[i],T[j])
    assert not bad,bad[:5]
    centres=T.mean(axis=1)
    normals=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    clashes=[]
    for i,(p,n) in enumerate(zip(centres+.00004*normals,normals)):
        q,v,j,d=bvh.ray_cast(p,n,.00995)
        if j is not None and j!=i and v.dot(n)>.995:
            clashes.append((i,j,d))
    print('parallel centre samples under 1 cm',len(clashes),clashes[:6],flush=True)
    if clashes:
        for i,j,d in clashes[:3]:print(T[i],T[j])

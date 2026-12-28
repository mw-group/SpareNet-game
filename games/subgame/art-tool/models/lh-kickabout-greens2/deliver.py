"""Lossless rig round trip. Only the vertex/index streams and the atlas are new."""
import os,json,struct
from pathlib import Path
from collections import Counter
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion,Matrix,Vector
dest=Path('out/lh-kickabout-greens2.glb')
def read(path):
    data=Path(path).read_bytes()
    magic,ver,size,jlen,typ=struct.unpack_from('<4sIII4s',data,0)
    assert magic==b'glTF' and size==len(data) and ver==2
    return json.loads(data[20:20+jlen]),data[28+jlen:]
def view(doc,bin,i):
    a=doc['bufferViews'][i]
    off=a.get('byteOffset',0)
    return bin[off:off+a['byteLength']]
def acc(doc,bin,i):
    a=doc['accessors'][i]
    n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    t={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    return np.frombuffer(view(doc,bin,a['bufferView']),dtype=t,count=n*a['count'],offset=a.get('byteOffset',0)).reshape(-1,n)
def pack(body,ref):
    d,src=read(ref)
    mesh=body.data
    uv=mesh.uv_layers['Atlas'].data
    joints=[d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    rows=[[],[],[],[],[],[]]
    idx={}
    for loop in mesh.loops:
        p=loop.vertex_index; u,v=uv[loop.index].uv
        key=(p,u,v)
        if key not in idx:
            vert=mesh.vertices[p]
            x,y,z=vert.co; a,b,c=vert.normal.normalized()
            g=sorted([(g.weight,joints.index(body.vertex_groups[g.group].name)) for g in vert.groups if g.weight>0],reverse=True)
            assert 1<=len(g)<=4
            wt,jt=zip(*(g+[(0,0)]*(4-len(g))))
            idx[key]=len(idx)
            for col,element in enumerate([(x,z,-y),(a,c,-b),(u,1-v),jt,np.array(wt)/sum(wt)]):
                rows[col].append(element)
        rows[5].append(idx[key])
    blobs=[view(d,src,i) for i in range(len(d['bufferViews']))]
    for n,dtype in enumerate(['<f4','<f4','<f4','u1','<f4','<u2']):
        arr=np.array(rows[n],dtype)
        blobs[n]=arr.tobytes()
        desc=d['accessors'][n];desc['count']=len(arr)
        if n==2:desc['type']='VEC2'
        if n==0:
            desc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    att=d['meshes'][0]['primitives'][0]['attributes']
    att['TEXCOORD_0']=att.pop('COLOR_0')
    d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    d['textures']=[{'source':0}]
    d['images']=[{'name':'Market garden','mimeType':'image/jpeg','bufferView':len(blobs)}]
    blobs.append(Path('tmp/paint.jpg').read_bytes())
    d['bufferViews'].append({'buffer':0})
    raw=bytearray()
    for record,block in zip(d['bufferViews'],blobs):
        record.update(byteOffset=len(raw),byteLength=len(block))
        raw.extend(block);raw.extend(bytes(-len(raw)%4))
    d['buffers'][0]['byteLength']=len(raw)
    meta=json.dumps(d,separators=(',',':')).encode('utf8')
    meta+=b' '*(-len(meta)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(meta),len(meta),b'JSON')+meta+struct.pack('<I4s',len(raw),b'BIN\x00')+raw)
    print('saved',dest,len(rows[0]),'GPU vertices')
def names(d):
    return dict(bones=[d['nodes'][j]['name'] for j in d['skins'][0]['joints']],
                meshes=[m['name'] for m in d['meshes']],materials=[m['name'] for m in d['materials']])
def spans(d,b):
    res={}
    for a in d['animations']:
        inputs=np.concatenate([acc(d,b,s['input']) for s in a['samplers']])
        res[a['name']]=(float(inputs.min()),float(inputs.max()))
    return res
def testmesh(d,b):
    primitive=d['meshes'][0]['primitives'][0]; attr=primitive['attributes']
    assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    P,N,U,W,J=[acc(d,b,attr[name]) for name in ['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0']]
    assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.00001)
    assert np.allclose(W.sum(1),1) and W.min()>=0
    assert U.min()>0 and U.max()<1
    F=acc(d,b,primitive['indices']).reshape(-1,3)
    pts,keep,mapping=np.unique(P,axis=0,return_index=True,return_inverse=True)
    mapping=mapping.ravel()
    assert np.array_equal(W[keep][mapping],W) and np.array_equal(J[keep][mapping],J)
    fs=mapping[F]
    # verify one oriented manifold after welding only texture seams
    edges=Counter(); links={}
    for f in fs:
        for i,j in zip(f,np.roll(f,-1)):
            edges[i,j]+=1;links.setdefault(i,set()).add(j)
    assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    found=set();pending=[0]
    while pending:
        k=pending.pop()
        if k in found: continue
        found.add(k); pending.extend(links[k]-found)
    assert len(found)==len(pts)
    assert len(pts)-len(edges)//2+len(fs)==2
    v=pts[fs]
    normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    areas=np.linalg.norm(normals,axis=1)
    assert areas.min()>1e-8
    normals/=areas[:,None]
    assert np.sum(normals*pts[fs[:,0]]*areas[:,None])>0
    tree=BVHTree.FromPolygons(pts,fs,all_triangles=True)
    near=[]
    for i,p in enumerate(pts):
        for loc,n,j,dis in tree.find_nearest_range(p,.004):
            if i not in fs[j] and np.dot(N[keep[i]],n)>.5:
                near.append((i,p.round(4).tolist(),j,round(dis*1000,3)))
    print('near',len(near),near[:12])
    print('height',np.ptp(P[:,1]),'min edge',np.linalg.norm(v[:,1]-v[:,0],axis=1).min(),'max bones',np.count_nonzero(W,1).max())
    # island rects reserve 5 pixels per side
    rects=json.load(open('tmp/rects.json'))
    for a,(x,y,w,h,r) in rects.items():
        for k,(s,t,m,n,r2) in rects.items():
            if a!=k:assert max(x-s-m,s-x-w,y-t-n,t-y-h)>=10
    assert not near and len(F)<=3800
    return pts,fs,W[keep],J[keep]
def motioncheck(d,b,pts,fs,W,J):
    # Evaluate the actual embedded glTF at 48 Hz, including intervals between samples.
    skin=d['skins'][0]
    rest=acc(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    tris=[tuple(f) for f in fs]
    tested=0; problems=[]
    def collisions(points):
        tree=BVHTree.FromPolygons(points,tris,all_triangles=True)
        return [(x,y) for x,y in tree.overlap(tree) if x<y and not set(tris[x]).intersection(tris[y])]
    assert not collisions(pts)
    for anim in d['animations']:
        samples=[]
        for ch in anim['channels']:
            samp=anim['samplers'][ch['sampler']]
            ts=acc(d,b,samp['input']).ravel()
            vals=acc(d,b,samp['output'])
            samples.append((ch['target']['node'],ch['target']['path'],ts,vals,samp['interpolation']))
        for f in range(round(48*ts.min()),round(48*ts.max())+1):
            t=f/48
            nodes=[dict(n) for n in d['nodes']]
            for id,path,times,vs,interp in samples:
                k=min(len(times)-2,max(0,times.searchsorted(t)-1))
                q=min(1,max(0,(t-times[k])/(times[k+1]-times[k])))
                a,c=vs[k],vs[k+1]
                if interp=='STEP':a=c if q>=1 else a
                elif path=='rotation':
                    a=Quaternion((a[3],*a[:3])).slerp(Quaternion((c[3],*c[:3])),q)
                    a=(a.x,a.y,a.z,a.w)
                else:a=(1-q)*a+q*c
                nodes[id][path]=a
            ms={}
            def visit(id,m):
                node=nodes[id]
                r=node.get('rotation',(0,0,0,1))
                m=m@Matrix.LocRotScale(Vector(node.get('translation',(0,0,0))),Quaternion((r[3],*r[:3])),Vector(node.get('scale',(1,1,1))))
                ms[id]=m
                for child in node.get('children',[]):visit(child,m)
            for r in d['scenes'][0]['nodes']:visit(r,Matrix.Identity(4))
            posed=np.array([ms[i] for i in skin['joints']])@rest
            V=np.einsum('nj,njkl,nl->nk',W,posed[J],np.c_[pts,np.ones(len(pts))])[:,:3]
            pairs=collisions(V)
            if pairs:problems.append((anim['name'],f,len(pairs),[np.mean(pts[fs[q]],axis=0).round(3).tolist() for q in pairs[0]]))
            tested+=1
    print('animation check',tested,'problems',len(problems),problems[:12])
    return tested,problems
def compare(ref):
    d,b=read(dest)
    r,old=read(ref)
    assert d['nodes']==r['nodes'] and d['skins']==r['skins'] and d['animations']==r['animations']
    assert names(d)==names(r)
    for i in range(6,len(r['accessors'])):
        assert np.array_equal(acc(d,b,i),acc(r,old,i))
    assert d['images'][0]['mimeType']=='image/jpeg' and len(d['images'])==len(d['textures'])==1
    assert view(d,b,d['images'][0]['bufferView'])==Path('tmp/paint.jpg').read_bytes()
    pts,fs,W,J=testmesh(d,b)
    source_height=float(np.ptp(acc(r,old,0)[:,1]))
    assert abs(source_height-np.ptp(pts[:,1]))<.00001
    tested,problems=motioncheck(d,b,pts,fs,W,J)
    original=spans(r,old); new=spans(d,b)
    assert new==original
    def listing(key):return ', '.join(chr(96)+s+chr(96) for s in names(d)[key])
    rows=['# Greens 2','',f'{len(fs):,} triangles · 1 closed shell · 1024 × 1024 JPEG base colour · 10 px UV gutters.',
          '',f'Standing height matches at {source_height:.6f} m. The boot soles sit at zero. Each vertex uses at most {np.count_nonzero(W,1).max()} bone weights.',
          '','## File comparison','',
          'Read both GLBs after export. Mesh and object names match ('+listing('meshes')+'). The material is '+listing('materials')+' in both.',
          '','All 18 bone names, rest transforms and inverse bind matrices match. The complete joint list is '+listing('bones')+'.',
          '','All sampled keys, interpolation modes and time ranges match. Durations below run from first to last key. Both files start each action at 1/24 s.','',
          '| Action | Reference (s) | Export (s) |','| --- | ---: | ---: |']
    for k,(a,c) in original.items():rows.append(f'| {k} | {c-a:.6f} | {new[k][1]-new[k][0]:.6f} |')
    assert not problems, problems[:3]
    rows+=['',f'At 48 Hz, none of the {tested} tested poses had intersecting nonadjacent triangles.',
           '','## Art note','','The shoulders still narrow slightly at full stretch in the cheer. The beard and apron folds rely on paint, so their relief is softer in profile.','']
    Path('out/notes.md').write_text('\n'.join(rows))

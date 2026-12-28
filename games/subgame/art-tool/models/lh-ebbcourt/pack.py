"""glTF writer for this rig. Keep the source animation and bind accessors intact,
including non-zero take starts and one-sample channels."""
import json,struct,os
import numpy as np
from collections import Counter,defaultdict
SRC='refs/man0a.glb'
OUT='out/lh-ebbcourt.glb'
def read(path):
    with open(path,'rb') as file:b=file.read()
    magic,ver,size,n,typ=struct.unpack_from('<4sIIII',b)
    assert magic==b'glTF' and ver==2 and size==len(b)
    return json.loads(b[20:n+20]),b[n+28:]
def view(g,b,i):
    v=g['bufferViews'][i];p=v.get('byteOffset',0)
    return b[p:p+v['byteLength']]
def arr(g,b,i):
    a=g['accessors'][i]
    return np.frombuffer(view(g,b,a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
def write(ob):
    g,b=read(SRC)
    mesh=ob.data;mesh.calc_loop_triangles()
    assert ob.name==g['meshes'][0]['name']=='soft'
    g['asset']={'version':'2.0','generator':'Blender 5.1 / Ebb Court'}
    attr=g['meshes'][0]['primitives'][0]['attributes']
    attr.pop('COLOR_0')
    attr.update(NORMAL=1,TEXCOORD_0=len(g['accessors']))
    joints=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    data=mesh.uv_layers.active.data
    corners={};tri=[];pos=[];norm=[];uv=[];bones=[];weights=[]
    for t in mesh.loop_triangles:
        for v,l in zip(t.vertices,t.loops):
            u,w=data[l].uv
            key=v,u,w
            if key not in corners:
                corners[key]=len(pos)
                point=mesh.vertices[v]
                x,y,z=point.co
                pos.append([x,z,-y])
                x,y,z=point.normal.normalized()
                norm.append([x,z,-y])
                uv.append([u,1-w])
                pairs=sorted([(a.weight,joints.index(ob.vertex_groups[a.group].name)) for a in point.groups if a.weight>0],reverse=True)
                assert len(pairs)<=4 and len(pairs)
                total=sum(wt for wt,jt in pairs)
                pairs+=[(0,0)]*(4-len(pairs))
                weights.append([wt/total for wt,jt in pairs])
                bones.append([jt for wt,jt in pairs])
            tri.append(corners[key])
    streams=[view(g,b,i) for i in range(len(g['bufferViews']))]+[None]
    def buf(i,a,ty,dtype,ct):
        v=np.asarray(a,dtype=dtype)
        ac={'bufferView':i,'type':ty,'componentType':ct,'count':len(a)}
        if i==0:ac.update(min=v.min(axis=0).tolist(),max=v.max(axis=0).tolist())
        if i==len(g['accessors']):g['accessors'].append(ac)
        else:g['accessors'][i]=ac
        streams[i]=v.tobytes()
    buf(0,pos,'VEC3','<f4',5126)
    buf(1,norm,'VEC3','<f4',5126)
    buf(2,bones,'VEC4','u1',5121)
    buf(3,weights,'VEC4','<f4',5126)
    buf(4,tri,'SCALAR','<u2',5123)
    buf(attr['TEXCOORD_0'],uv,'VEC2','<f4',5126)
    mat=g['materials'][0]
    mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    mat['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=['KHR_materials_unlit']
    g['textures']=[{'source':0,'sampler':0}]
    g['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
    g['images']=[{'name':'Ebb Court','bufferView':len(streams),'mimeType':'image/jpeg'}]
    with open('tmp/dye.jpg','rb') as fp:streams.append(fp.read())
    for a in g['animations']:
        for s in a['samplers']:
            t=arr(g,b,s['input'])
            g['accessors'][s['input']].update(min=[float(t.min())],max=[float(t.max())])
    blob=bytearray();g['bufferViews']=[]
    for i,raw in enumerate(streams):
        v={'buffer':0,'byteOffset':len(blob),'byteLength':len(raw)}
        if i==4:v['target']=34963
        elif i in [0,1,2,3,attr['TEXCOORD_0']]:v['target']=34962
        g['bufferViews'].append(v)
        blob+=raw+b'\0'*(-len(raw)%4)
    g['buffers']=[{'byteLength':len(blob)}]
    js=json.dumps(g,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    with open(OUT,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def info(g,b):
    def span(a):
        t=np.concatenate([arr(g,b,s['input']) for s in a['samplers']])
        return float(t.min()),float(t.max())
    return ([g['nodes'][i]['name'] for i in g['skins'][0]['joints']],
        [m['name'] for m in g['meshes']],[m['name'] for m in g['materials']],
        {a['name']:span(a) for a in g['animations']})
def components(tris):
    edges=Counter();nb=defaultdict(set)
    for a,b,c in tris:
        for p,q in [(a,b),(b,c),(c,a)]:
            edges[tuple(sorted((p,q)))]+=1;nb[p].add(q);nb[q].add(p)
    seen={};n=0
    for i in nb:
        if i in seen:continue
        stack=[i]
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen[j]=n;stack.extend(nb[j])
        n+=1
    return n,edges,seen
def clearance(uv,tri):
    n,edges,seen=components(tri)
    bd=np.array([e for e,count in edges.items() if count==1])
    # Closest vertex to any line segment on a different UV island.
    a,b=(uv[bd]*1024).transpose((1,0,2))
    v=b-a;ids=np.array([seen[i] for i in range(len(uv))])
    base=ids[bd[:,0]]
    gap=100
    for i in np.unique(bd):
        p=uv[i]*1024
        m=ids[i]!=base
        d=p-a[m];ax=v[m]
        t=np.clip((d*ax).sum(axis=1)/(ax*ax).sum(axis=1),0,1)
        gap=min(gap,float(np.linalg.norm(d-ax*t[:,None],axis=1).min()))
    return n,gap
def verify():
    src,a=read(SRC);g,b=read(OUT)
    bones,meshes,mats,acts=info(g,b)
    rb,rm,rt,ref=info(src,a)
    assert (bones,meshes,mats,acts)==(rb,rm,rt,ref)
    for key in ['nodes','skins','animations']:assert src[key]==g[key]
    for i in range(5,len(src['accessors'])):
        assert np.array_equal(arr(src,a,i),arr(g,b,i))
    p=g['meshes'][0]['primitives'][0];attr=p['attributes']
    assert set(attr)==set(['NORMAL','POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0'])
    pos,norm,wt,uv,ji=[arr(g,b,attr[k]) for k in ['POSITION','NORMAL','WEIGHTS_0','TEXCOORD_0','JOINTS_0']]
    tri=arr(g,b,p['indices']).reshape(-1,3)
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=2e-6)
    assert len(tri)<=5600 and tri.max()<len(pos)
    assert (uv.min()>=0 and uv.max()<=1)
    assert np.allclose(wt.sum(axis=1),1) and wt.min()>=0 and ji.max()<len(bones)
    coords,vertex_id=np.unique(pos,axis=0,return_inverse=True)
    merged=vertex_id.ravel()[tri]
    from mathutils.bvhtree import BVHTree
    check=BVHTree.FromPolygons(coords,merged,all_triangles=True)
    collisions=[(i,j) for i,j in check.overlap(check) if i<j and not set(merged[i])&set(merged[j])]
    print('Rest pose triangle intersections',len(collisions))
    assert not collisions
    n,edges,_=components(merged)
    assert n==2 and all(x==2 for x in edges.values())
    oriented=Counter((i,j) for f in merged for i,j in zip(f,np.roll(f,-1)))
    assert all(oriented[(i,j)]==1 and oriented[(j,i)]==1 for i,j in edges)
    # exact position and skin shared by every copy on a texture seam
    assert len(np.unique(np.c_[pos,ji,wt],axis=0))==len(coords)
    height=float(np.ptp(pos[:,1]))
    assert abs(height-float(np.ptp(arr(src,a,0)[:,1])))<.00001
    islands,gap=clearance(uv.astype(float),tri)
    print('VALIDATION',height,len(tri),n,islands,gap)
    assert gap>=8
    texture=view(g,b,g['images'][0]['bufferView'])
    a,b,c=uv[tri].transpose((1,0,2))
    det=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    assert np.all(det<0)
    print('uv cover',-.5*det.sum())
    offset=texture.index(b'\xff\xc0')+5
    dims=struct.unpack_from('>HH',texture,offset)
    assert dims==(1024,1024)
    text=f"""# Ebb Court

{len(tri):,} triangles · {n} closed shells (continuous player and flower) · {dims[1]} × {dims[0]} embedded JPEG, quality 98. The {islands} UV islands have a minimum gap of {gap:.2f} pixels. Rest height is {height:.6f} m, with soles at zero.

## File comparison

Read back `refs/man0a.glb` and `out/lh-ebbcourt.glb`. Both contain mesh `{meshes[0]}` with material `{mats[0]}`. All {len(bones)} bone names, rest transforms, inverse binds and all {len(acts)} sampled clips match exactly. Maximum active influences per vertex is {int((wt>0).sum(axis=1).max())}.

{', '.join(bones)}

Durations are last key minus first key, in seconds. Takes with a nonzero start keep their original timestamps.

| Motion | Reference | Export | First key in both |
| --- | ---: | ---: | ---: |
"""
    for k,(start,end) in acts.items():text+=f'| {k} | {ref[k][1]-ref[k][0]:.6f} | {end-start:.6f} | {start:.6f} |\n'
    text+="""
## Artist's notes

The smile stays fixed during `sad`. The shoulders pinch at full reach. The hand or forearm briefly clips the hair or face during `glad`, `serve` and `spike`.

Rebuild from the workspace with `node blender.mjs make.py`.
"""
    open('out/notes.md','w').write(text)

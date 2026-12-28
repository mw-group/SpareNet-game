"""Write Blender's final corner data alongside the original rig and sampled action streams."""
import struct,json,numpy as np
REF='refs/bakery1.glb'
OUT='out/lh-kickabout.glb'
def read(path):
    src=open(path,'rb').read()
    m=struct.unpack_from('<I',src,12)[0]
    g=json.loads(src[20:20+m])
    return g,src[28+m:]
def stream(g,b,i):
    view=g['bufferViews'][i]; offset=view.get('byteOffset',0)
    return b[offset:offset+view['byteLength']]
def dump(obj):
    g,old=read(REF)
    joints={g['nodes'][j]['name']:i for i,j in enumerate(g['skins'][0]['joints'])}
    uv=obj.data.uv_layers.active.data
    pos=[];norm=[];tex=[];ids=[];wt=[];indices=[];lut={}
    def y_up(a):return [a.x,a.z,-a.y]
    for li,loop in enumerate(obj.data.loops):
        idx=loop.vertex_index
        u,v=uv[li].uv
        key=(idx,u,v)
        if key not in lut:
            lut[key]=len(pos)
            p=obj.data.vertices[idx]
            pos.append(y_up(p.co));norm.append(y_up(p.normal));tex.append([u,1.-v])
            weights=sorted([(q.weight,joints[obj.vertex_groups[q.group].name]) for q in p.groups],reverse=True)
            assert 1<=len(weights)<=4
            weights.extend([(0.,0)]*(4-len(weights)))
            ids.append([k for value,k in weights])
            total=sum(w for w,j in weights)
            wt.append([value/total for value,k in weights])
        indices.append(lut[key])
    data=bytearray()
    def add(i,part):
        data.extend(bytes(-len(data)%4))
        g['bufferViews'][i].update(byteLength=len(part),byteOffset=len(data))
        data.extend(part)
    for i,(a,dt) in enumerate(zip([pos,norm,tex,ids,wt,indices],['<f4','<f4','<f4','u1','<f4','<u2'])):
        a=np.asarray(a,dtype=dt)
        add(i,a.tobytes())
        acc=g['accessors'][i];acc['count']=len(a)
        if i==0:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if i==2:acc.update(type='VEC2')
    # Actions imported by Blender have their original sampled TRS data here.
    for i in range(6,len(g['bufferViews'])):add(i,stream(g,old,i))
    attr=g['meshes'][0]['primitives'][0]['attributes']
    attr.pop('COLOR_0');attr['TEXCOORD_0']=2
    index=len(g['bufferViews'])
    g['bufferViews'].append(dict(buffer=0))
    add(index,open('baker.jpg','rb').read())
    g['images']=[dict(name='Baker',mimeType='image/jpeg',bufferView=index)]
    g['textures']=[dict(source=0)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    g['materials'][0]['doubleSided']=False
    g['buffers'][0]['byteLength']=len(data)
    data.extend(bytes(-len(data)%4))
    g['asset']['generator']='Blender 5.1 | Market Bakery'
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    with open(OUT,'wb') as fp:
        fp.write(struct.pack('<4s4I',b'glTF',2,28+len(doc)+len(data),len(doc),0x4e4f534a))
        fp.write(doc);fp.write(struct.pack('<2I',len(data),0x004e4942));fp.write(data)
    print('exported',len(pos),len(indices)//3)
def accessor(g,b,i):
    a=g['accessors'][i]
    dt={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
    return np.frombuffer(stream(g,b,a['bufferView']),dtype=dt).reshape(a['count'],-1)
def profile(g,b):
    names=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    meshes=[q['name'] for q in g['meshes']]
    actions={}
    for a in g['animations']:
        times=[accessor(g,b,s['input']) for s in a['samplers']]
        actions[a['name']]=(min(float(x.min()) for x in times),max(float(x.max()) for x in times))
    return names,meshes,actions
def topology(pos,indices):
    # Weld the duplicated UV corners before counting connected surfaces.
    import collections
    from mathutils.bvhtree import BVHTree
    xyz,idx=np.unique(pos,axis=0,return_inverse=True)
    tris=idx.reshape(-1)[indices.reshape(-1,3)]
    edges=collections.Counter()
    neigh=collections.defaultdict(set)
    for a,b,c in tris:
        for i,j in [(a,b),(b,c),(c,a)]:
            neigh[i].add(j)
            edges[i,j]+=1
    assert all(edges[i,j]==1 and edges[j,i]==1 for i,j in edges)
    left=set(neigh);counts=[]
    while left:
        ids=[left.pop()]
        for i in ids:
            ids.extend(left&neigh[i])
            left-=neigh[i]
        counts.append(int(np.isin(tris[:,0],ids).sum()))
    tree=BVHTree.FromPolygons(xyz.tolist(),tris.tolist(),all_triangles=True)
    assert not [(i,j) for i,j in tree.overlap(tree) if j>i and not set(tris[i])&set(tris[j])]
    e0,e1=np.array(list(edges)).T
    shortest=np.linalg.norm(xyz[e0]-xyz[e1],axis=1).min()
    assert shortest>=.008
    return counts,shortest
def audit():
    from form import charts
    g,b=read(OUT)
    ref,r=read(REF)
    names,meshes,actions=profile(g,b)
    original=profile(ref,r)
    assert (names,meshes,actions)==original
    for k in ('animations','nodes','skins'):assert ref[k]==g[k]
    for i in range(6,len(ref['bufferViews'])):assert stream(g,b,i)==stream(ref,r,i)
    assert not any(k in g for k in ['extensionsUsed','cameras'])
    assert len(g['materials'])==len(g['images'])==len(g['textures'])==1
    assert ref['materials'][0]['name']==g['materials'][0]['name']=='wax'
    assert g['images'][0]['mimeType']=='image/jpeg'
    jpg=stream(g,b,g['images'][0]['bufferView'])
    assert jpg==open('baker.jpg','rb').read() and jpg.startswith(b'\xff\xd8')
    offset=jpg.index(b'\xff\xc0')
    h,w=struct.unpack_from('>HH',jpg,offset+5)
    assert (w,h)==(1024,1024)
    p=g['meshes'][0]['primitives'][0]
    a=p['attributes']
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    xyz,n,uv,joint,weight=[accessor(g,b,a[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
    assert np.all(np.isfinite(xyz)) and np.all(np.abs(np.linalg.norm(n,axis=1)-1)<1.e-4)
    assert np.all(joint<len(names)) and np.all(np.abs(weight.sum(1)-1)<1.e-5)
    maxwt=np.count_nonzero(weight,axis=1).max()
    assert maxwt<=4
    assert abs(min(xyz[:,1]))<1.e-6
    height=np.ptp(xyz[:,1])
    assert abs(height-np.ptp(accessor(ref,r,0)[:,1]))<1.e-6
    faces=accessor(g,b,p['indices']).reshape(-1,3)
    assert len(faces)<=3800
    counts,shortest=topology(xyz,faces)
    au,bu,cu=uv[faces].transpose(1,0,2)
    use=.5*np.abs((bu[:,0]-au[:,0])*(cu[:,1]-au[:,1])-(cu[:,0]-au[:,0])*(bu[:,1]-au[:,1]))
    assert use.min()>0 and uv.min()>0 and uv.max()<1
    clearance=min(max(x1-x-w0,x-x1-w1,y1-y-h0,y-y1-h1) for tag,(x,y,w0,h0) in charts.items() for t,(x1,y1,w1,h1) in charts.items() if tag!=t)
    print('margin',clearance)
    assert clearance>=8
    poses=verify_poses()
    assert all(bad==0 for _,_,bad in poses)
    tested=sum(n for _,n,_ in poses)
    lines=['# Market bakery • after-hours football','',
        f'{len(faces):,} triangles · {height:.6f} m tall · {w} × {h} embedded JPEG · {use.sum()*100:.1f}% UV coverage · {clearance} px minimum chart gutter.',
        '',f'{len(counts)} closed shells after welding UV seams. The continuous player includes the boots, fingers, scarf, hair and cap ({counts[0]:,} triangles). The vented apron has its own lining and hem ({counts[1]} triangles). Each side follows its thigh. The shortest edge is {shortest*1000:.2f} mm.',
        '', '## Reference check','',
        'Read both `refs/bakery1.glb` and `out/lh-kickabout.glb`. Both contain the single mesh and mesh node `body` and material `wax`. The joint order, hierarchy, rest transforms and inverse bind matrices match. The maximum number of nonzero weights per corner is '+str(maxwt)+'.',
        '', f'All {len(names)} bone names match in order. '+', '.join('`'+s+'`' for s in names)+'.',
        '', 'All ten action names and durations match. Time is measured between the first and last samples. The original channel targets, interpolation and binary samples are unchanged.',
        '', '| Action | Reference (s) | Export (s) |','|---|---:|---:|']
    for name,(start,end) in actions.items():
        t0,t1=original[2][name]
        lines.append(f'| {name} | {t1-t0:.6f} | {end-start:.6f} |')
    lines.extend(['',f'Checked {tested} poses at 48 Hz from the exported GLB. No intersections were detected between triangles without shared vertices at those times.','','## Limitations','',
      'The sleeves pinch a little at the shoulders in the cheer. The apron bends more stiffly than loose canvas.','',
      'Rebuild with `node blender.mjs make.py` from the workspace root. The bake uses the saved turnaround `concept.png`. The unlit sheet uses the reimported GLB.'])
    with open('out/notes.md','w') as f:f.write('\n'.join(lines)+'\n')
    print('verified GLB',len(faces),names,actions)
def verify_poses():
    """Evaluate original GLB sampler times, including intervals between Blender frames, with linear skinning."""
    from mathutils import Matrix,Quaternion,Vector
    from mathutils.bvhtree import BVHTree
    g,b=read(OUT)
    skin=g['skins'][0]
    joints=skin['joints']
    parent={i:j for j,node in enumerate(g['nodes']) for i in node.get('children',())}
    inv=accessor(g,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    p=g['meshes'][0]['primitives'][0]
    xyz,joint,weight=[accessor(g,b,p['attributes'][k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
    _,ids,lut=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
    assert np.all(joint[ids][lut.reshape(-1)]==joint) and np.allclose(weight[ids][lut.reshape(-1)],weight)
    tr=lut.reshape(-1)[accessor(g,b,p['indices']).reshape(-1,3)]
    tris=tr.tolist()
    sets=[set(row) for row in tris]
    pts=np.column_stack((xyz[ids],np.ones(len(ids))))
    blend=np.zeros((len(ids),len(joints)),np.float64)
    for i in range(4):blend[np.arange(len(ids)),joint[ids,i]]+=weight[ids,i]
    results=[]
    for a in g['animations']:
        channels=[]
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            p=c['target']['path']
            t=accessor(g,b,s['input']).ravel().astype(np.float64)
            d=accessor(g,b,s['output'])
            if p=='rotation':v=[Quaternion((w,x,y,z)).normalized() for x,y,z,w in d]
            else:v=[Vector(x) for x in d]
            channels.append((c['target']['node'],p,t,v,s['interpolation']))
        start=min(x[2][0] for x in channels);end=max(x[2][-1] for x in channels)
        samples=np.linspace(start,end,1+round((end-start)*48))
        worst=0;what=None
        for secs in samples:
            loc={i:{} for i in joints}
            for i,p,t,v,interp in channels:
                k=max(0,t.searchsorted(secs+1.e-7,side='right')-1)
                val=v[k]
                if k+1<len(t) and interp=='LINEAR':
                    f=max(0,min((secs-t[k])/(t[k+1]-t[k]),1))
                    val=(val.slerp if p=='rotation' else val.lerp)(v[k+1],f)
                loc[i][p]=val
            mats={}
            for i in joints:
                local=Matrix.LocRotScale(loc[i]['translation'],loc[i]['rotation'],loc[i]['scale'])
                mats[i]=mats.get(parent[i],Matrix.Identity(4))@local
            transforms=np.array([tuple(map(tuple,mats[i])) for i in joints])@inv
            M=(blend@transforms.reshape(-1,16)).reshape(-1,4,4)
            coords=np.einsum('nij,nj->ni',M[:,:3,:],pts)
            tree=BVHTree.FromPolygons(coords.tolist(),tris,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
            if len(hits)>worst:
                worst=len(hits);what=(round(secs*24,2),[(ids[tr[i]].tolist(),ids[tr[j]].tolist()) for i,j in hits[:2]])
        print('LBS',a['name'],len(samples),worst,what)
        results.append((a['name'],len(samples),worst))
    return results

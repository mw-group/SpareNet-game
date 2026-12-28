# Keep original sampled data and rest matrices bit for bit. The Blender import and
# re-export of STEP curves alone would quantise timing or switch interpolation.
def glbread(file):
    data=open(file,'rb').read()
    magic,version,size,length,kind=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and version==2 and size==len(data)
    return json.loads(data[20:20+length]),data[28+length:]
def glbwrite(file,doc,bin):
    doc['buffers']=[{'byteLength':len(bin)}]
    bin+=bytes(-len(bin)%4)
    head=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    head+=b' '*(-len(head)%4)
    with open(file,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(bin),len(head),b'JSON'))
        f.write(head);f.write(struct.pack('<I4s',len(bin),b'BIN\0'));f.write(bin)
def acc(doc,buf,i):
    a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
    n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(buf,dtype,n*a['count'],b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def export():
    doc,old=glbread(src)
    joints=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    me=body.data
    unique={};inds=[];pos=[];uv=[];norms=[];weights=[];bones=[]
    def convert(p):return (p.x,p.z,-p.y)
    for poly in me.polygons:
        for k in poly.loop_indices:
            i=me.loops[k].vertex_index
            u,v=me.uv_layers.active.data[k].uv
            ident=(i,u,v)
            if ident not in unique:
                unique[ident]=len(unique)
                vertex=me.vertices[i]
                pos.append(convert(vertex.co));uv.append((u,1-v));norms.append(convert(vertex.normal))
                ws=sorted([(g.weight,joints.index(body.vertex_groups[g.group].name)) for g in vertex.groups],reverse=True)
                assert len(ws)<=4
                ws+=[(0.,0)]*(4-len(ws))
                weights.append([r[0] for r in ws]);bones.append([r[1] for r in ws])
            inds.append(unique[ident])
    assert len(inds)//3<=3800 and len(unique)<65535
    payload=bytearray()
    for i,(arr,tp,code,kind) in enumerate([(pos,'<f4',5126,'VEC3'),(norms,'<f4',5126,'VEC3'),(uv,'<f4',5126,'VEC2'),(bones,'u1',5121,'VEC4'),(weights,'<f4',5126,'VEC4'),(inds,'<u2',5123,'SCALAR')]):
        array=np.asarray(arr,dtype=tp)
        view=doc['bufferViews'][i]
        view.update(byteOffset=len(payload),byteLength=array.nbytes)
        ac=dict(bufferView=i,componentType=code,count=len(arr),type=kind)
        if i==0:ac.update(min=array.min(0).tolist(),max=array.max(0).tolist())
        doc['accessors'][i]=ac
        payload+=array.tobytes()
        payload+=bytes(-len(payload)%4)
    # Preserve every view that belongs to the armature and clips.
    start=doc['bufferViews'][6]['byteOffset']
    for view in doc['bufferViews'][6:]:view['byteOffset']+=len(payload)-start
    payload+=old[start:]
    primitive=doc['meshes'][0]['primitives'][0]
    del primitive['attributes']['COLOR_0']
    primitive['attributes']['TEXCOORD_0']=2
    im=open('tmp/rose.jpg','rb').read()
    doc['images']=[dict(name='Rose',mimeType='image/jpeg',bufferView=len(doc['bufferViews']))]
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(payload),byteLength=len(im)))
    payload+=im
    doc['textures']=[dict(source=0)]
    doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    doc['asset']['generator']='Blender 5.1 / flowers2'
    glbwrite(dest,doc,payload)
def audit():
    a,ba=glbread(src);b,bb=glbread(dest)
    def clips(doc,buf):
        res={}
        for k in doc['animations']:
            arrays=[acc(doc,buf,s['input']) for s in k['samplers']]
            l=min(t.min() for t in arrays)
            r=max(t.max() for t in arrays)
            res[k['name']]=(round(float(l)*24),round(float(r)*24),float(r-l))
        return res
    def names(doc):
        return ([doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']],[m['name'] for m in doc['meshes']],[n['name'] for n in doc['nodes'] if 'mesh' in n],[m['name'] for m in doc['materials']])
    old=clips(a,ba);new=clips(b,bb)
    framecount,hits=playback(b,bb)
    assert hits==0
    assert old==new and names(a)==names(b)
    assert all(a[k]==b[k] for k in ['nodes','skins','animations','scenes'])
    assert all(np.array_equal(acc(a,ba,i),acc(b,bb,i)) for i in range(6,len(a['accessors'])))
    assert len(b['images'])==1 and b['images'][0]['mimeType']=='image/jpeg'
    test=b['meshes'][0]['primitives'][0]['attributes']
    assert set(test)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
    weights=acc(b,bb,test['WEIGHTS_0'])
    assert np.allclose(weights.sum(1),1) and weights.shape[1]==4
    norm=acc(b,bb,test['NORMAL'])
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
    height=[float(np.ptp(acc(d,t,0)[:,1])) for d,t in [(a,ba),(b,bb)]]
    assert abs(height[1]-height[0])<.00001
    xyz=acc(b,bb,0);indices=acc(b,bb,5).reshape(-1,3)
    unique,remap=np.unique(xyz,axis=0,return_inverse=True)
    faces=remap[indices]
    adj=defaultdict(set);edges=Counter()
    for f in faces:
        for i,j in zip(f,np.roll(f,-1)):
            adj[i].add(j)
            edges[(i,j)]+=1
    assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    left=set(adj);count=0
    while left:
        count+=1;todo=[left.pop()]
        while todo:
            for j in adj[todo.pop()]:
                if j in left:todo.append(j);left.remove(j)
    assert count==1
    print('GLB verified:',len(indices),len(unique),height,count,'shell',new)
    bones,meshes,objects,mats=names(b)
    im=bpy.data.images.load(path('tmp/rose.jpg'))
    texsize=tuple(im.size)
    assert texsize==(1024,1024)
    lines=['# Flowers 2','',f'{len(indices):,} triangles · {count} closed shell after welding UV seams · {height[1]:.6f} m tall · one embedded 1024 × 1024 JPEG (quality 98)','',
           'The two apron panels follow the thighs independently. Their pockets echo the flower pinned to the kerchief. The base color uses 67 UV islands with more than 11 pixels between their bounding boxes.','',
           '## File comparison','',
           'I read both GLBs. Mesh and object names match (`body`), as do the material (`wax`), armature (`flowers2`), all 18 joint names, rest transforms and inverse bind matrices. Each vertex uses at most four normalized weights.','',
           'The bones in skin order are '+', '.join('`'+k+'`' for k in bones)+'.','',
           'All 10 action names, channels, key times, sampled values and interpolation modes match exactly. Each clip begins at frame 1 at 24 fps. Durations below measure elapsed time from first sample to last.','',
           '| Motion | Source frames | Export frames | Source seconds | Export seconds |','|---|---:|---:|---:|---:|']
    for name,(l,r,t) in old.items():
        u,v,s=new[name]
        lines.append(f'| {name} | {l}–{r} | {u}–{v} | {t:.4f} | {s:.4f} |')
    lines+=['',f'I checked {framecount} poses from the exported clips, including times between keys. No nonadjacent triangles crossed in those samples.','',
            '## Remaining compromises','','The raised apron panel compresses noticeably at the belt in the slide. The smile and ear details are painted and stay fixed.','']
    open('out/notes.md','w').write('\n'.join(lines))

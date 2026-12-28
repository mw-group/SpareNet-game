# Preserve the supplied sampled actions, node TRSs and inverses without a second
# rest-space conversion. Rebuild the primitive from Blender's triangulated cage.
def glbread(file):
    raw=open(file,'rb').read()
    magic,version,length,l,k=struct.unpack_from('<4s4I',raw)
    assert (magic,version,length)==(b'glTF',2,len(raw))
    gl=json.loads(raw[20:20+l])
    return gl,raw[28+l:]
def viewbytes(g,buf,i):
    bv=g['bufferViews'][i]
    a=bv.get('byteOffset',0)
    return buf[a:a+bv['byteLength']]
def glbwrite(file,g,buf):
    g['buffers']=[{'byteLength':len(buf)}]
    s=json.dumps(g,separators=(',',':'),allow_nan=False).encode('utf8')
    s+=b' '*((-len(s))%4)
    buf+=b'\0'*((-len(buf))%4)
    with open(file,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(s)+len(buf),len(s),0x4e4f534a))
        f.write(s)
        f.write(struct.pack('<2I',len(buf),0x4e4942))
        f.write(buf)
def pack():
    g,buf=glbread(src)
    nodes=g['nodes']
    joints={nodes[j]['name']:k for k,j in enumerate(g['skins'][0]['joints'])}
    assert g['skins'][0]['inverseBindMatrices']==6
    verts3=[(v.co.x,v.co.z,-v.co.y) for v in me.vertices]
    normals=[(v.normal.x,v.normal.z,-v.normal.y) for v in me.vertices]
    j=[];w=[]
    for v in me.vertices:
        a=sorted(((e.weight,joints[body.vertex_groups[e.group].name]) for e in v.groups),reverse=True)
        assert 1<=len(a)<=4 and abs(sum(t[0] for t in a)-1)<1.e-6
        a+=[(0,0)]*(4-len(a))
        j.append([q for wt,q in a]);w.append([wt for wt,q in a])
    mapping={};indices=[];V=[];UV=[]
    for t in me.loop_triangles:
        for l in t.loops:
            k=me.loops[l].vertex_index
            u,v=me.uv_layers.active.data[l].uv
            key=(k,u,v)
            if key not in mapping:
                mapping[key]=len(mapping)
                V.append(k);UV.append((u,1-v))
            indices.append(mapping[key])
    arrays=[np.array(verts3,'<f4')[V],np.array(normals,'<f4')[V],np.array(UV,'<f4'),np.array(j,'u1')[V],np.array(w,'<f4')[V],np.array(indices,'<u2')]
    assert len(indices)//3==3800
    b=bytearray()
    views=[]
    def append(raw,target=None):
        b.extend(bytes((-len(b))%4))
        record={'buffer':0,'byteOffset':len(b),'byteLength':len(raw)}
        if target:record['target']=target
        views.append(record)
        b.extend(raw)
    for i,a in enumerate(arrays):
        append(a.tobytes(),34962 if i<5 else 34963)
        item={'bufferView':i,'componentType':[5126,5126,5126,5121,5126,5123][i],'count':len(a),'type':['VEC3','VEC3','VEC2','VEC4','VEC4','SCALAR'][i]}
        if i==0:item.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        g['accessors'][i]=item
    g['meshes']=[{'name':me.name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'JOINTS_0':3,'WEIGHTS_0':4},'indices':5,'material':0}]}]
    for i in range(6,len(g['bufferViews'])):append(viewbytes(g,buf,i))
    g['images']=[{'name':'Morning loaf','mimeType':'image/jpeg','bufferView':len(views)}]
    g['textures']=[{'source':0}]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    append(open('tmp/bakery.jpg','rb').read())
    g['bufferViews']=views
    glbwrite(target,g,b)

def island_distance():
    # Minimum distance from any UV island edge to every other island in texels.
    pts=uv[tri]*1024
    links=defaultdict(list)
    for i,T in enumerate(pts):
        for k in range(3):links[tuple(sorted((tuple(T[k-1]),tuple(T[k]))))].append(i)
    parent=list(range(len(pts)))
    def root(i):
        while i!=parent[i]:i=parent[i]
        return i
    for faceset in links.values():
        if len(faceset)>1:parent[root(faceset[0])]=root(faceset[1])
    edges=np.array([edge for edge,adj in links.items() if len(adj)==1])
    part=np.array([root(adj[0]) for edge,adj in links.items() if len(adj)==1])
    A,B=edges[:,0],edges[:,1]
    D=B-A
    S=(D*D).sum(1)
    best=1e8
    for j in range(len(edges)):
        for p in edges[j]:
            T=np.clip(((p-A)*D).sum(1)/S,0,1)
            dist=np.sum((p-A-D*T[:,None])**2,axis=1)
            best=min(best,dist[part!=part[j]].min())
    print('UV islands',len(set(part)),'gap',best**.5)
    return len(set(part)),best**.5
def verify():
    refg,bb=glbread(src)
    g,b=glbread(target)
    def summary(gl):
        bones=[gl['nodes'][i]['name'] for i in gl['skins'][0]['joints']]
        meshes=[m['name'] for m in gl['meshes']]
        acts={}
        for a in gl['animations']:
            times=[gl['accessors'][s['input']] for s in a['samplers']]
            acts[a['name']]=(min(q['min'][0] for q in times),max(q['max'][0] for q in times))
        return bones,meshes,acts
    A,B=summary(refg),summary(g)
    assert A==B and all(refg[k]==g[k] for k in ('nodes','skins','animations'))
    assert g['accessors'][6:]==refg['accessors'][6:]
    assert all(viewbytes(refg,bb,i)==viewbytes(g,b,i) for i in range(6,len(refg['bufferViews'])))
    assert len(g['images'])==1 and viewbytes(g,b,g['images'][0]['bufferView'])[:2]==b'\xff\xd8'
    assert all('COLOR' not in s for s in g['meshes'][0]['primitives'][0]['attributes'])
    assert g['materials'][0]['name']==refg['materials'][0]['name']=='wax'
    def size(gl):return gl['accessors'][0]['max'][1]-gl['accessors'][0]['min'][1]
    assert abs(size(g)-size(refg))<1e-6
    # Count shells after joining identical positions split at UV discontinuities.
    vv=np.frombuffer(viewbytes(g,b,0),'<f4').reshape(-1,3)
    ix=np.frombuffer(viewbytes(g,b,5),'<u2').reshape(-1,3)
    vs,remap=np.unique(vv,axis=0,return_inverse=True)
    welded=remap.ravel()[ix]
    adj=defaultdict(set);sides=Counter()
    for f in welded:
        for i,j in zip(f,np.roll(f,1)):
            adj[i].add(j);adj[j].add(i);sides[(i,j)]+=1
    assert all(n==1 and sides[(j,i)]==1 for (i,j),n in sides.items())
    seen=set();shells=0
    for k in range(len(vs)):
        if k not in seen:
            shells+=1;stack=[k]
            while stack:
                i=stack.pop()
                if i not in seen:seen.add(i);stack.extend(adj[i])
    assert shells==1
    wt=np.frombuffer(viewbytes(g,b,4),'<f4').reshape(-1,4)
    assert np.max(abs(wt.sum(axis=1)-1))<1e-6
    n,gap=island_distance()
    assert gap>=8 and min(det)>0 and len(ix)<=3800
    print('GLB check passed',len(ix),shells,size(g),A)
    lines=['# Bakery 3','',f'{len(ix):,} triangles · {shells} closed shell · {size(g):.6f} m tall · feet at zero',
       f'One {tex.size[0]} × {tex.size[1]} JPEG base colour on `wax`. {n} UV islands, {gap:.1f} px minimum separation. Up to {int(np.count_nonzero(wt,axis=1).max())} influences per vertex.','',
       'I gave each leg its own apron panel and pocket. The inner hems can cross in slide and fall. The trousers can clip at the knee in fall. Sleeves press into the hips in sad, and the shoulders narrow in cheer.','',
       '## File comparison','',
       'Read back `refs/bakery3.glb` and `out/lh-kickabout-bakery3.glb`. Both have one mesh and object named `body`, the material `wax` and the armature `bakery3`. All 18 joint names, rest transforms and inverse bind matrices match.','',
       ', '.join('`'+x+'`' for x in A[0]),'',
       'All ten action names and time ranges match. The exported animation channels and sampled data are identical to the source. Durations run from first sample to last at 24 fps.','',
       '| Action | Source frames | Export frames | Source seconds | Export seconds |','| --- | ---: | ---: | ---: | ---: |']
    for name,(x,y) in A[2].items():
        u,v=B[2][name]
        lines.append(f'| {name} | {round(x*24)}–{round(y*24)} | {round(u*24)}–{round(v*24)} | {y-x:.4f} | {v-u:.4f} |')
    open('out/notes.md','w').write('\n'.join(lines)+'\n')
pack()
verify()

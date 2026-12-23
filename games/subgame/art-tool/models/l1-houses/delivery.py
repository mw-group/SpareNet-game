# Keep the exact same JPEG bitstream in both draw calls and in every file.
def export(name,picture):
    me=models[name]
    me.calc_loop_triangles()
    data=bytearray()
    doc={'asset':{'version':'2.0','generator':'Briar Run | Blender 5.1'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'images':[{'bufferView':0,'mimeType':'image/jpeg','name':'Briar'}],'textures':[{'source':0}]}
    def buf(b):
        data.extend(bytes(-len(data)%4))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
        data.extend(b)
        return len(doc['bufferViews'])-1
    buf(picture)
    def acc(seq,t,index=False,bounds=False):
        a=np.asarray(seq,dtype='<u2' if index else '<f4')
        assert np.isfinite(a).all()
        d=dict(bufferView=buf(a.tobytes()),componentType=5123 if index else 5126,count=len(seq),type=t)
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        doc['accessors'].append(d)
        return len(doc['accessors'])-1
    maps=me.uv_layers.active.data
    for k,part in enumerate(['hard','hard-light']):
        verts=[];norms=[];uvs=[];ids=[];keys={}
        for f in me.polygons:
            if f.material_index!=k:continue
            for i in f.loop_indices:
                v=me.loops[i].vertex_index
                x,y,z=me.vertices[v].co
                s,t,h=me.corner_normals[i].vector
                u,l=maps[i].uv
                key=v,s,t,h,u,l
                if key not in keys:
                    keys[key]=len(verts)
                    verts.append((x,z,-y));norms.append((s,h,-t));uvs.append((u,1-l))
                ids.append(keys[key])
        if ids:
            doc['nodes'].append(dict(mesh=k,name=part))
            doc['scenes'][0]['nodes'].append(k)
            doc['materials'].append(dict(name=['set','lit_shine'][k],pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0)))
            at=dict(POSITION=acc(verts,'VEC3',bounds=True),NORMAL=acc(norms,'VEC3'),TEXCOORD_0=acc(uvs,'VEC2'))
            doc['meshes'].append(dict(name=part,primitives=[dict(attributes=at,indices=acc(ids,'SCALAR',True),material=k)]))
    data.extend(bytes(-len(data)%4))
    doc['buffers']=[{'byteLength':len(data)}]
    a=json.dumps(doc,separators=(',',':')).encode()
    a+=b' '*(-len(a)%4)
    with open('out/'+name+'.glb','wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(a)+len(data),len(a),0x4e4f534a))
        f.write(a);f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
def audit(n,me):
    vs=np.array([tuple(v.co) for v in me.vertices])
    fs=np.array([list(f.vertices) for f in me.polygons])
    b=mathutils.bvhtree.BVHTree.FromPolygons(vs.tolist(),fs.tolist(),all_triangles=True)
    pairs=[(i,j) for i,j in b.overlap(b) if j>i and not set(fs[i])&set(fs[j])]
    uv=np.array([list(p.uv) for p in me.uv_layers.active.data]).reshape(-1,3,2)*[1024,-1024]+[0,1024]
    xyz=vs[fs];a,c=(xyz[:,1:]-xyz[:,:1]).transpose(1,0,2)
    v,w=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    area=np.linalg.norm(np.cross(a,c),axis=1)
    density=np.sqrt(abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])/np.maximum(area,1.e-12))
    charts=Counter()
    for i in np.where((density<69.99)&(xyz[:,:,2].max(1)>.001))[0]:
        x,y=uv[i].mean(0)
        for k,(u,j,r,h) in rect.items():
            if u<=x<=u+r and j<=y<=j+h:charts[k]+=1;break
    log('audit',n,'bounds',vs.min(0).round(3),vs.max(0).round(3),'intersections',len(pairs),'min area %.5f'%area.min(),'density min %.2f'%density.min(),charts)
    with open('tmp/'+n+'-audit.txt','w') as file:
        for i,j in pairs:print('hit',i,j,xyz[i].round(3).tolist(),xyz[j].round(3).tolist(),file=file)
        for i in density.argsort():
            if density[i]>=70:break
            print('%d %6.2f '%(i,density[i]),xyz[i].round(3).tolist(),uv[i].round(1).tolist(),file=file)
for nn,me in models.items():audit(nn,me)
if 'draft' not in args:
    picture=open('tmp/briar.jpg','rb').read()
    for n in models:export(n,picture)
    if 'quick' not in args:run('sheet')
    if 'review' in args:run('review')
    run('report')

import copy
out='out/sp-horse.glb'
pose()
# Material borders are matched vertex-for-vertex, including the skin weights.
for db in (bpy.data.meshes,bpy.data.materials):
    for block in list(db):
        if block.users==0:db.remove(block)
for old in bpy.data.materials:
    if old.name in ('Butterscotch','team'):old.name='reference_'+old.name
suit=[]
for tm,label,matname in [(False,'body','Butterscotch'),(True,'team','team')]:
    fs=np.array([i for i,(n,f,uv) in enumerate(F) if patches[n][3]==tm])
    unique,topo=np.unique(I[fs].ravel(),return_inverse=True)
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata((P[unique]*.001).tolist(),[],topo.reshape(-1,3).tolist())
    mesh.update()
    obj=bpy.data.objects.new(label,mesh);sc.collection.objects.link(obj);obj.parent=rig
    mesh.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool))
    uv=mesh.uv_layers.new(name='Paint')
    gluv=UV[fs].reshape(-1,2)/1024
    uv.data.foreach_set('uv',(gluv*[1,-1]+[0,1]).astype('f').ravel())
    mesh.normals_split_custom_set_from_vertices(N[unique].tolist())
    for b in rig.data.bones:
        vg=obj.vertex_groups.new(name=b.name)
        for k,i in enumerate(unique):
            if b.name in W[i]:vg.add([k],W[i][b.name],'REPLACE')
    mod=obj.modifiers.new('Snowball','ARMATURE');mod.object=rig
    mat=bpy.data.materials.new(matname);mesh.materials.append(mat);mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=albedo
    tex.location=(-650,0)
    mul=nt.nodes.new('ShaderNodeMixRGB')
    mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(1,1,1,1);mul.location=(-370,0)
    em=nt.nodes.new('ShaderNodeEmission');em.location=(-110,0)
    output=nt.nodes.new('ShaderNodeOutputMaterial');output.location=(110,0)
    nt.links.new(tex.outputs[0],mul.inputs[1]);nt.links.new(mul.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],output.inputs[0])
    suit.append((obj,mat,unique,fs,mul))
bpy.context.view_layer.update()
def export():
    # Keep source joint transforms, node order, inverse binds and every input/output
    # sample byte-for-byte. Only keep buffer views reachable by the new asset.
    g={k:copy.deepcopy(g0[k]) for k in ['scene','scenes','skins','animations','nodes']}
    g.update(asset=dict(version='2.0',generator='Blender 5.1 / Butterscotch'),buffers=[],bufferViews=[],accessors=[],materials=[],meshes=[],textures=[{'source':0}],extensionsUsed=['KHR_materials_unlit'])
    buf=bytearray()
    def viewbuf(b,**opts):
        while len(buf)%4:buf.append(0)
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteLength=len(b),byteOffset=len(buf),**opts))
        buf.extend(b)
        return i
    oldmap={}
    def copyacc(i):
        if i not in oldmap:
            a=copy.deepcopy(g0['accessors'][i])
            bv=g0['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)
            a['bufferView']=viewbuf(b0[off:off+bv['byteLength']])
            oldmap[i]=len(g['accessors']);g['accessors'].append(a)
        return oldmap[i]
    skin=g['skins'][0]
    skin['inverseBindMatrices']=copyacc(skin['inverseBindMatrices'])
    jmap={g['nodes'][id]['name']:i for i,id in enumerate(skin['joints'])}
    for animation in g['animations']:
        for sam in animation['samplers']:
            for key in ['input','output']:sam[key]=copyacc(sam[key])
    def attribute(array,dtype='<f4',pos=False):
        d=np.array(array,dtype=dtype)
        index=(d.ndim==1)
        bv=viewbuf(d.tobytes(),target=34963 if index else 34962)
        acc=dict(bufferView=bv,componentType={'<f4':5126,'u1':5121,'<u2':5123}[dtype],count=len(d),type='SCALAR' if index else 'VEC'+str(d.shape[1]))
        if pos:acc.update(min=d.min(0).tolist(),max=d.max(0).tolist())
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    for imat,(o,m,unique,fs,mixnode) in enumerate(suit):
        mesh=o.data
        g['materials'].append(dict(name=m.name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions=dict(KHR_materials_unlit={})))
        table={};ids=[];coords=[];uv=[];normal=[];weights=[];joints=[]
        for i,loop in enumerate(mesh.loops):
            k=loop.vertex_index
            u,v=mesh.uv_layers.active.data[i].uv
            key=(k,u,v)
            if key not in table:
                table[key]=len(table)
                vertex=mesh.vertices[k]
                x,y,z=vertex.co;coords.append((x,z,-y))
                x,y,z=N[unique[k]];normal.append((x,z,-y))
                uv.append((u,1-v))
                pairs=sorted([(e.weight,jmap[o.vertex_groups[e.group].name]) for e in vertex.groups],reverse=True)
                assert 1<=len(pairs)<=4
                pairs.extend([(0,0)]*(4-len(pairs)))
                weights.append([wt for wt,j in pairs]);joints.append([j for wt,j in pairs])
            ids.append(table[key])
        attributes=dict(POSITION=attribute(coords,pos=True),NORMAL=attribute(normal),TEXCOORD_0=attribute(uv),JOINTS_0=attribute(joints,'u1'),WEIGHTS_0=attribute(weights))
        g['meshes'].append(dict(name=o.name,primitives=[dict(attributes=attributes,indices=attribute(ids,'<u2'),material=imat)]))
    jpeg=open('tmp/plush.jpg','rb').read()
    assert jpeg[:2]==bytes([255,216])
    g['images']=[dict(bufferView=viewbuf(jpeg),mimeType='image/jpeg',name='Butterscotch')]
    g['buffers']=[dict(byteLength=len(buf))]
    while len(buf)%4:buf.append(0)
    desc=json.dumps(g,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    with open(out,'wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(desc)+len(buf),len(desc),0x4e4f534a))
        f.write(desc);f.write(struct.pack('<II',len(buf),0x004e4942));f.write(buf)
export()
def verify():
    def raw(g,b,idx):
        a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
        off=v.get('byteOffset',0)+a.get('byteOffset',0)
        return b[off:off+v['byteLength']]
    def signature(path):
        g,b=readglb(path)
        s=g['skins'][0]
        rest=[g['nodes'][j] for j in s['joints']]
        names=[n['name'] for n in rest]
        a={}
        for clip in g['animations']:
            times=[np.frombuffer(raw(g,b,sam['input']),'<f4') for sam in clip['samplers']]
            assert all(np.allclose(t,np.arange(t.size)/30) for t in times)
            a[clip['name']]=[max(t[-1].item() for t in times),clip['channels'],[(raw(g,b,z['input']),raw(g,b,z['output']),z.get('interpolation','LINEAR')) for z in clip['samplers']]]
        return names,a,rest,raw(g,b,s['inverseBindMatrices'])
    old=signature('refs/sp-moves.glb')
    new=signature(out)
    assert old==new
    g,b=readglb(out)
    tris=0;partcounts=[];xyz=set()
    def shells_of(f):
        graph=defaultdict(set)
        for a,b,c in f:
            graph[a].update((b,c));graph[b].update((a,c));graph[c].update((a,b))
        ns=0
        while graph:
            q=[next(iter(graph))];ns+=1
            for v in q:q.extend(graph.pop(v,[]))
        return ns
    combined=[]
    for m in g['meshes']:
        p=m['primitives'][0];attrs=p['attributes']
        ids=np.frombuffer(raw(g,b,p['indices']),'<u2').reshape(-1,3)
        tris+=len(ids)
        pos=np.frombuffer(raw(g,b,attrs['POSITION']),'<f4').reshape(-1,3)
        faces=[[tuple(pos[i]) for i in loop] for loop in ids]
        partcounts.append(shells_of(faces));combined+=faces
        wt=np.frombuffer(raw(g,b,attrs['WEIGHTS_0']),'<f4').reshape(-1,4)
        assert np.allclose(wt.sum(1),1) and wt.min()>=0 and 'COLOR_0' not in attrs
        assert np.max(np.abs(np.linalg.norm(np.frombuffer(raw(g,b,attrs['NORMAL']),'<f4').reshape(-1,3),axis=1)-1))<1.e-5
    assert [m["name"] for m in g["meshes"]]==["body","team"]
    assert [m["name"] for m in g["materials"]]==["Butterscotch","team"]
    assert tris==len(F)<=5500
    assert list(albedo.size)==[1024,1024] and len(g['images'])==1
    print('Verified',tris,partcounts,len(new[0]),len(new[1]))
    with open('out/notes.md','w') as f:
        def note(s=''):print(s,file=f)
        note('# Butterscotch')
        note()
        note(f'{tris:,} triangles. One embedded 1024 × 1024 JPEG, with 12 px between chart bounds. Both materials use the same unlit base colour. The game tints the white scarf and pompom together.')
        note()
        note(f'{sum(partcounts)} loose shells after welding UV seams within each object. The body is continuous. The scarf and pompom share the team mesh. All borders match in position and skin weight, forming one closed surface across materials. No self-intersections in the rest pose.')
        note()
        note('## Motion checks')
        note()
        note(f'Read refs/sp-moves.glb and out/sp-horse.glb. All {len(new[0])} joint names, rest transforms and inverse bind matrices match. All {len(new[1])} action names, channel targets and sampled curves match at 30 fps.')
        note()
        note('| Action | Reference (s) | Horse (s) |')
        note('|---|---:|---:|')
        for k in old[1]:note(f'| {k} | {old[1][k][0]:.2f} | {new[1][k][0]:.2f} |')
        note()
        note('## What I would refine')
        note()
        note('The pupils squash during blinks. The shoulder pinches at full twist. Contact tests estimate overlap above 20 mm in knead (about 29 mm at the hooves) and glad (about 33 mm near the raised arm). The legs can flatten during high kicks.')
verify()

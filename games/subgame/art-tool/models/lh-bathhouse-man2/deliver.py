from pathlib import Path
dest=Path("out/lh-bathhouse-man2.glb")
def parse(path):
    f=Path(path).read_bytes()
    sz=struct.unpack_from('<I',f,12)[0]
    return json.loads(f[20:20+sz]),f[28+sz:]
def rigdata(g,b,index):
    a=g['accessors'][index]
    view=g['bufferViews'][a['bufferView']]
    dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    comp={'SCALAR':1,'VEC4':4,'VEC3':3,'VEC2':2,'MAT4':16}[a['type']]
    return np.frombuffer(b,dtype=dtype,count=a['count']*comp,offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,comp)
def export():
    # Keep the authored bind and ACTUAL sampled action data, without a second
    # Euler conversion, extra leaf bones or time rescaling. Replace the primitive.
    g,src=parse('refs/man2.glb')
    binbuf=bytearray()
    views=[];accessors=[]
    def append(d,target=None):
        while len(binbuf)%4:binbuf.append(0)
        views.append(dict(buffer=0,byteOffset=len(binbuf),byteLength=len(d)))
        if target:views[-1]['target']=target
        binbuf.extend(d)
        return len(views)-1
    def attrib(array,kind,ctype=5126,bounds=False,idx=False):
        a=np.array(array,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[ctype])
        view=append(a.tobytes(),34963 if idx else 34962)
        attr=dict(bufferView=view,componentType=ctype,count=len(a),type=kind)
        if bounds:attr.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(attr)
        return len(accessors)-1
    vert=[];uv=[];elements=[];lookup={}
    for i,t in zip(F.ravel(),texuv.reshape(-1,2)):
        k=(int(i),*np.round(t,6))
        if k not in lookup:
            lookup[k]=len(vert);vert.append(i);uv.append(t/1024)
        elements.append(lookup[k])
    def yup(a):return a[vert][:,[0,2,1]]*[1,1,-1]
    jnt=[g['nodes'][a]['name'] for a in g['skins'][0]['joints']]
    js=np.zeros((len(vert),4),'B'); ws=np.zeros((len(vert),4),'f')
    for i,v in enumerate(vert):
        for h,(bone,weight) in enumerate(sorted(W[v].items(),key=lambda e:-e[1])):
            js[i,h]=jnt.index(bone);ws[i,h]=weight
    att=dict(POSITION=attrib(yup(P*.001),'VEC3',bounds=True),NORMAL=attrib(yup(N),'VEC3'),TEXCOORD_0=attrib(uv,'VEC2'),JOINTS_0=attrib(js,'VEC4',5121),WEIGHTS_0=attrib(ws,'VEC4'))
    tri=attrib(elements,'SCALAR',5123,idx=True)
    g['meshes']=[{'name':'soft','primitives':[dict(attributes=att,indices=tri,material=0)]}]
    g['materials']=[{'name':'wax','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.75}}]
    g['images']=[{'bufferView':append(Path('colour.jpg').read_bytes()),'mimeType':'image/jpeg','name':'Persimmon'}]
    g['textures']=[{'source':0,'sampler':0}]
    g['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
    mapping={}
    def original(index):
        if index not in mapping:
            a=g['accessors'][index].copy()
            v=g['bufferViews'][a['bufferView']]
            start=v.get('byteOffset',0)
            a['bufferView']=append(src[start:start+v['byteLength']])
            mapping[index]=len(accessors)
            accessors.append(a)
        return mapping[index]
    for skin in g['skins']:skin['inverseBindMatrices']=original(skin['inverseBindMatrices'])
    for animation in g['animations']:
        for sampler in animation['samplers']:
            for key in ['input','output']:sampler[key]=original(sampler[key])
    g['accessors']=accessors;g['bufferViews']=views
    g['buffers']=[dict(byteLength=len(binbuf))]
    g['asset']['generator']='Blender 5.1 / Man2 | Persimmon'
    while len(binbuf)%4:binbuf.append(0)
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(header)+len(binbuf)+28,len(header),b'JSON')+header+struct.pack('<I4s',len(binbuf),b'BIN\0')+binbuf)
export()
def check_file():
    a,b=parse('refs/man2.glb')
    c,d=parse(dest)
    def names(g,key):return [m['name'] for m in g[key]]
    def bones(g):return [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    def motions(g):
        return {a['name']:max(g['accessors'][s['input']]['max'][0] for s in a['samplers']) for a in g['animations']}
    assert a['nodes']==c['nodes'] and a['skins'][0]['joints']==c['skins'][0]['joints']
    assert np.array_equal(rigdata(a,b,a['skins'][0]['inverseBindMatrices']),rigdata(c,d,c['skins'][0]['inverseBindMatrices']))
    assert bones(a)==bones(c)
    assert names(a,'meshes')==names(c,'meshes') and names(a,'materials')==names(c,'materials')
    assert motions(a)==motions(c)
    for u,v in zip(a['animations'],c['animations']):
        assert u['name']==v['name'] and u['channels']==v['channels']
        for s,t in zip(u['samplers'],v['samplers']):
            assert s.get('interpolation')==t.get('interpolation')
            for k in ['input','output']:assert np.array_equal(rigdata(a,b,s[k]),rigdata(c,d,t[k]))
    prim=c['meshes'][0]['primitives'][0]
    attr=prim['attributes']
    assert set(attr)==set(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'])
    assert np.max(abs(rigdata(c,d,attr['WEIGHTS_0']).sum(1)-1))<1e-5
    assert np.max(abs(np.linalg.norm(rigdata(c,d,attr['NORMAL']),axis=1)-1))<1e-5
    print('Animation samples, rig, weights and names verified',bones(c),motions(c),dest.stat().st_size)
    return motions(a),motions(c),bones(c)
source,times,bones=check_file()
exec(open("audit.py").read())
def setpose(name=None,frame=1):
    rig.data.pose_position='POSE' if name else 'REST'
    if name:
        rig.animation_data.use_nla=False
        act=bpy.data.actions[name]
        rig.animation_data.action=act
        rig.animation_data.action_slot=act.slots[0]
        scene.frame_set(frame)
    C.view_layer.update()
def samplemesh(name=None,frame=1):
    setpose(name,frame)
    dg=C.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
def drawpose(name,frame,ang,x,z,tilt=0):
    data=samplemesh(name,frame)
    o=bpy.data.objects.new(str(name),data)
    scene.collection.objects.link(o)
    o.rotation_mode='ZYX'
    o.rotation_euler=(0,0,-radians(ang))
    o.location=(x,0,z)
    return o
def clean(poses):
    for ob in poses:
        m=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(m)
def gallery():
    poses=[]
    obj.hide_render=True
    for j,(name,t) in enumerate(times.items()):
        for i,frac in enumerate([.12,.33,.56,.78,.94]):
            frame=round(1+(t*24-1)*frac)
            poses.append(drawpose(name,frame,[-25,0,34,-147,-48][i],(i-2)*1.26,(2.5-j%6)*1.59))
        if j%6==5:
            render('poses'+str(j//6),1500,1900,9.49,(0,0,.72),3)
            clean(poses);poses=[]
    obj.hide_render=False
def examine():
    for name,t in times.items():
        counts=collections.Counter();maxnum=0;worst=None
        for frame in range(1,round(t*24)+1):
            setpose(name,frame)
            Q=np.empty((len(P),3),'f')
            obj.evaluated_get(C.evaluated_depsgraph_get()).data.vertices.foreach_get('co',Q.ravel())
            tree=mu.bvhtree.BVHTree.FromPolygons(Q,F,all_triangles=True)
            hits=sorted([(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])])
            keys=collections.Counter((str(tag[a]),str(tag[b])) for a,b in hits)
            if len(hits)>maxnum:maxnum=len(hits);worst=frame
            for k in keys:counts[k]=max(counts[k],keys[k])
        print(name,'peak',maxnum,'frame',worst,counts.most_common(8))
if 'poses' in argv:gallery()
if 'check' in argv or not argv:examine()
if not set(argv)&{'check','poses','export'}:exec(open('sheet.py').read())

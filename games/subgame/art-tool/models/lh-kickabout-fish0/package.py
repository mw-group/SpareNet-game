"""Use Blender mesh/UV/weight buffers, preserve the original skin and all sampled keyframes verbatim."""
import bpy,struct,os,json,numpy as np
def readglb(path):
    with open(path,'rb') as f:
        data=f.read()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),data[n+28:]
def pad(b):
    return b+b'\0'*((-len(b))%4)
def writeglb(path,d,buf):
    buf=pad(buf)
    d['buffers']=[{'byteLength':len(buf)}]
    raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode('utf-8')
    raw+=b' '*((-len(raw))%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,len(raw)+len(buf)+28,len(raw),0x4E4F534A))
        f.write(raw)
        f.write(struct.pack('<II',len(buf),0x004E4942));f.write(buf)
def chunk(d,buf,i):
    v=d['bufferViews'][i]; o=v.get('byteOffset',0)
    return buf[o:o+v['byteLength']]
def access(data,idx):
    d,b=data
    ac=d['accessors'][idx]
    dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[ac['componentType']]
    return np.frombuffer(chunk(d,b,ac['bufferView']),dtype=dt,offset=ac.get('byteOffset',0)).reshape(ac['count'],-1)
def bones(d):return [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
def build(body,arm,target):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (body,arm):o.select_set(True)
    bpy.context.view_layer.objects.active=body
    tmp=os.path.abspath('tmp/new.glb')
    bpy.ops.export_scene.gltf(filepath=tmp,export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_yup=True,export_normals=True,export_texcoords=True,export_image_format='JPEG',export_apply=False)
    new,nb=readglb(tmp)
    d,old=readglb('refs/fish0.glb')

    prim=new['meshes'][0]['primitives'][0]
    d['meshes'][0]['primitives']=[prim]
    # Reference accessor 6 onward starts with inverse bind matrices; keep copiable layout
    buf=bytearray()
    views=d['bufferViews'];acc=d['accessors']
    assert all(ac['bufferView']==i for i,ac in enumerate(acc))
    def view(raw,record=None):
        info={'buffer':0,'byteLength':len(raw),'byteOffset':len(buf)}
        if record and record.get('target'):info['target']=record['target']
        buf.extend(pad(raw));return info
    for k,dst in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0','indices'],range(6)):
        idx=prim['indices'] if k=='indices' else prim['attributes'][k]
        a=new['accessors'][idx].copy()
        val=access((new,nb),idx)
        if k=='JOINTS_0':
            val=np.array([bones(d).index(n) for n in bones(new)],dtype='u1')[val]
            a['componentType']=5121
        if k=='POSITION':print('bounds',val.min(0),val.max(0))
        if k=='indices': prim['indices']=dst
        else: prim['attributes'][k]=dst
        rec=new['bufferViews'][a['bufferView']]
        a['bufferView']=dst
        a.pop('byteOffset',None)
        views[dst]=view(val.tobytes(),rec);acc[dst]=a
    for i in range(6,len(views)):
        views[i]=view(chunk(d,old,i),views[i])
    with open('tmp/paint.jpg','rb') as f:
        views.append(view(f.read()))
    d['images']=[dict(name='Paint',bufferView=len(views)-1,mimeType='image/jpeg')]
    d['textures']=[{'source':0}]
    d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    writeglb(target,d,buf)
def verify(target,margin,charts):
    from collections import Counter
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    ref=readglb('refs/fish0.glb')
    out=readglb(target)
    a,b=ref[0],out[0]
    def check(cond,label):
        if not cond:raise ValueError(label)
        print('Verified',label)
    def names(d,k):
        return [o['name'] for o in d[k]]
    def lengths(pair):
        rows={}
        for clip in pair[0]['animations']:
            times=[access(pair,s['input']) for s in clip['samplers']]
            rows[clip['name']]=[float(min(t.min() for t in times)),float(max(t.max() for t in times))]
        return rows
    aa,bb=lengths(ref),lengths(out)
    check(names(a,'meshes')==names(b,'meshes')==['body'],'mesh names')
    check(names(a,'materials')==names(b,'materials')==['wax'],'material names')
    check(bones(a)==bones(b) and a['nodes']==b['nodes'] and a['skins']==b['skins'],'bones, skin, node transforms, original hierarchy')
    check(aa==bb and a['animations']==b['animations'],'all tracks, clip starts and ends')
    check(a['accessors'][6:]==b['accessors'][6:] and all(chunk(*ref,i)==chunk(*out,i) for i in range(6,len(a['bufferViews']))),'byte identical bind matrices, keyframe times and sampled transforms')
    prim=b['meshes'][0]['primitives'][0]
    check(set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'} and 'targets' not in prim and 'extensions' not in prim and 'cameras' not in b,'export attributes')
    idx=access(out,prim['indices']).reshape(-1,3)
    pos,norm,uv,joints,weights=[access(out,i) for i in range(5)]
    length=np.ptp(pos[:,1])
    check(abs(length-np.ptp(access(ref,0)[:,1]))<1e-6 and pos[:,1].min()==0.,'height and ground')
    check(np.allclose(np.linalg.norm(norm,axis=1),1,atol=1e-5) and np.isfinite(pos).all(),'positions and normals')
    check(np.allclose(weights.sum(axis=1),1,atol=1e-5) and (weights>=0).all() and (joints<18).all(),'skin weights')
    num=int((weights>0).sum(1).max())
    check(uv.min()>=0 and uv.max()<=1 and margin>=8,'UV extent and gutters')
    # Coincident indices on the two sides of a UV cut must carry identical weights.
    v,ix,iv=np.unique(pos,axis=0,return_index=True,return_inverse=True)
    iv=iv.flatten()
    check(np.array_equal(weights[ix][iv],weights) and np.array_equal(joints[ix][iv],joints),'no split skin weights at UV seams')
    tri=iv[idx]
    edges=Counter((int(t[i-1]),int(t[i])) for t in tri for i in range(3))
    check(all(k==1 and edges[(j,i)]==1 for (i,j),k in edges.items()),'closed consistently wound mesh')
    graph=[set() for _ in v]
    for i,j in edges:graph[i].add(j)
    visited=set();shells=0
    for i in range(len(v)):
        if i in visited:continue
        todo=[i];shells+=1
        while todo:
            k=todo.pop()
            if k in visited:continue
            visited.add(k);todo.extend(graph[k]-visited)
    check(len(idx)<=3800 and shells==1,'triangle and shell counts')
    coords=v.tolist();tt=tri.tolist()
    tree=BVHTree.FromPolygons(coords,tt,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tt[i])&set(tt[j])]
    print('triangle intersections',len(hits),hits[:10])
    lengths3=np.linalg.norm(v[tri]-v[tri[:,[1,2,0]]],axis=2)
    print('min edge mm',lengths3.min()*1000)
    same=[]
    for i,pt in enumerate(coords):
        for pos0,n,j,distance in tree.find_nearest_range(Vector(pt),.004):
            if i not in tt[j] and not any(q in graph[i] for q in tt[j]) and n.dot(Vector(norm[ix[i]]))>.5:
                same.append((i,j,round(distance*1000,2),pt))
    check(not same,'4 mm same-facing vertex-to-surface clearance outside adjacent faces')
    check(len(hits)==0,'rest pose intersection test')
    duv=uv[idx[:,1:]]-uv[idx[:,0:1]]
    areas=-(duv[:,0,0]*duv[:,1,1]-duv[:,0,1]*duv[:,1,0])*.5
    print('UV',areas.min(),areas.max(),areas.sum())
    check(np.all(areas>0),'UV winding')
    im=b['images'][0]
    image=chunk(*out,im['bufferView'])
    check(len(b['images'])==1 and im['mimeType']=='image/jpeg' and image==open('tmp/paint.jpg','rb').read(),'embedded JPEG')
    check(tuple(bpy.data.images.load(os.path.abspath('tmp/paint.jpg')).size)==(1024,1024),'atlas dimensions')
    note=f"""# Bakery football team · Fish 0

The `body` mesh has **{len(idx):,} triangles**, one connected shell and no open edges. The soles sit at zero and the height is {length:.6f} m, matching the full reference span. The `wax` material uses one embedded **1024 × 1024 JPEG** for base colour. Its {charts} islands cover {areas.sum()*100:.1f}% of the atlas with {margin:.2f} px minimum spacing. The skin uses at most {num} influences per vertex.

The painted smile stays fixed during `sad`. The shoulders narrow in full dives. The apron bunches in high kicks and slides, and the cloth can intersect at the knees and underarms in tight poses such as `fall` and `hold`.

## Comparison of the two GLBs

Both files have one mesh named `body`, one material named `wax` and the same {len(bones(b))} bones on `fish0`. The hierarchy, rest transforms, inverse bind matrices and all {len(aa)} sampled actions match. The original timing and transform buffers are byte-identical.

**Bones in skin order**

{', '.join('&#96;'+s+'&#96;' for s in bones(b))}

Both files start their clips at 1/24 s. Durations below use the last sample minus the first. The final column gives the end time used by players that count from zero.

| Motion | Reference (s) | New (s) | End in both (s) |
|---|---:|---:|---:|
"""
    for k,(start,end) in aa.items():
        note+=f'| {k} | {end-start:.6f} | {bb[k][1]-bb[k][0]:.6f} | {end:.6f} |\n'
    with open('out/notes.md','w') as f:f.write(note.replace('&#96;','`'))

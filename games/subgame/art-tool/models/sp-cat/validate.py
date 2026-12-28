"""Check and compact the glTF as it will be loaded, without relying on Blender's vertex indices."""
import json,struct
from collections import defaultdict,Counter
path=BASE/'out/sp-cat.glb'
raw=(BASE/'tmp/raw.glb').read_bytes()
length=struct.unpack_from('<I',raw,12)[0]
gltf=json.loads(raw[20:20+length])
payload=raw[20+length:]
binary=bytearray(payload[8:])
assert len(gltf['images'])==1 and gltf['images'][0]['mimeType']=='image/jpeg'
# Both material slots reference the same image and sampler.
assert all(t==gltf['textures'][0] for t in gltf['textures'])
gltf['textures']=gltf['textures'][:1]
gltf['extensionsUsed']=['KHR_materials_unlit']
for mat in gltf['materials']:
    mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    mat['pbrMetallicRoughness'].pop('roughnessFactor',None)
    mat['extensions']={'KHR_materials_unlit':{}}
assert len(gltf['skins'])==1 and len(gltf['skins'][0]['joints'])==42
assert [a['name'] for a in gltf['animations']]==['idle']
def data(idx):
    access=gltf['accessors'][idx];item=gltf['bufferViews'][access['bufferView']]
    fmt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[access['componentType']]
    size={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[access['type']]
    return np.frombuffer(binary,fmt,access['count']*size,item.get('byteOffset',0)+access.get('byteOffset',0)).reshape(-1,size)
# Blender enumerates bones depth-first. Appending children of head and jaw
# would otherwise shift the hand, socket and leg indices of the shared rig.
def preserve_order():
    added=['mouth.L','mouth.R','tongue']
    expected="""root hips spine chest neck head jaw brow.L lid.L ear1.L ear2.L
    brow.R lid.R ear1.R ear2.R shoulder.L arm1.L arm2.L hand.L fingers.L thumb.L
    shoulder.R arm1.R arm2.R hand.R fingers.R thumb.R hold.R
    leg1.L leg2.L foot.L toe.L leg1.R leg2.R foot.R toe.R tail1 tail2 tail3""".split()+added
    nodes=gltf['nodes']
    byname={n['name']:i for i,n in enumerate(nodes)}
    skin=gltf['skins'][0]
    old=[nodes[i]['name'] for i in skin['joints']]
    assert set(expected)==set(old)
    # Skin palette, bind transforms and both JOINTS_0 attributes are a unit.
    remap=np.array([expected.index(n) for n in old])
    for mesh in gltf['meshes']:
        indices=data(mesh['primitives'][0]['attributes']['JOINTS_0'])
        indices[:]=remap[indices]
    ibm=data(skin['inverseBindMatrices'])
    ibm[:]=ibm[[old.index(n) for n in expected]]
    # Keep the previous glTF node IDs too, including the mesh and rig nodes.
    order=[i for i,n in enumerate(nodes) if n['name'] not in added]+[byname[n] for n in added]
    ids={before:after for after,before in enumerate(order)}
    gltf['nodes']=[nodes[i] for i in order]
    skin['joints']=[ids[byname[n]] for n in expected]
    if 'skeleton' in skin:skin['skeleton']=ids[skin['skeleton']]
    for parent in nodes:
        if 'children' in parent:parent['children']=[ids[i] for i in parent['children']]
    for view in gltf['scenes']:view['nodes']=[ids[i] for i in view['nodes']]
    for channel in gltf['animations'][0]['channels']:
        target=channel['target']
        target['node']=ids[target['node']]
    for parent,child in [('head','mouth.L'),('head','mouth.R'),('jaw','tongue')]:
        assert ids[byname[child]] in nodes[byname[parent]]['children']
    print('skin order',expected)
preserve_order()
anim=gltf['animations'][0]
for sam in anim['samplers']:
    samples=data(sam['input'])
    assert np.allclose([samples.min(),samples.max()],[0,2])
    seq=data(sam['output'])
    assert np.max(np.abs(seq[-1]-seq[0]))<.0001
# Omit constant channels to let gameplay drive independent joints.
channels=[];samplers=[]
for ch in anim['channels']:
    smp=anim['samplers'][ch['sampler']]
    values=data(smp['output'])
    if np.max(np.ptp(values,axis=0))>1e-5:
        ch['sampler']=len(channels)
        samplers.append(smp);channels.append(ch)
print("animated joints",[(gltf['nodes'][c['target']['node']]['name'],c['target']['path']) for c in channels])
anim.update(channels=channels,samplers=samplers)
def components(links):
    visited=set();sizes=[]
    for a in links:
        if a in visited:continue
        todo={a};n=0
        while todo:
            p=todo.pop()
            if p in visited:continue
            visited.add(p);n+=1;todo.update(set(links[p])-visited)
        sizes.append(n)
    return sorted(sizes,reverse=True)
edges=Counter();directions=Counter()
allpoints={};weights={};links=defaultdict(set);uvlinks=defaultdict(set)
triangles=0;xyz=[];tids=[];totaluv=0
for m in gltf['meshes']:
    prim=m['primitives'][0]
    attrs=prim['attributes']
    assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
    pos,uv,joints,sw=map(data,[attrs[k] for k in ['POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0']])
    assert np.allclose(sw.sum(axis=1),1) and np.min(sw)>=0
    # Verify indices on the packed skin, including duplicated UV seam vertices.
    names=[gltf['nodes'][i]['name'] for i in gltf['skins'][0]['joints']]
    for name in ('mouth.L','mouth.R','tongue'):
        active=pos[(sw*(joints==names.index(name))).sum(axis=1)>1e-6]
        if m['name']=='team':
            assert len(active)==0
            continue
        assert len(active)>15
        assert min(active[:,1])>.70 and max(active[:,1])<.88
        if name.startswith('mouth'):
            assert min(active[:,0]*(1 if name=='mouth.L' else -1))>.04
            assert max(abs(active[:,0]))<.17
        print(name,len(active),'weighted vertices')
    assert np.allclose(np.linalg.norm(data(attrs['NORMAL']),axis=1),1,atol=1e-5)
    ids=[]
    for co,j,w in zip(pos,joints,sw):
        key=tuple(co)
        if key not in allpoints:allpoints[key]=len(xyz);xyz.append(key)
        i=allpoints[key];ids.append(i)
        skin_weights={int(b):round(float(s),5) for b,s in zip(j,w) if s>1.e-6}
        assert i not in weights or weights[i]==skin_weights
        weights[i]=skin_weights
    idx=data(prim['indices']).reshape(-1,3)
    meshlinks=defaultdict(set)
    for f in idx:
        face=[ids[j] for j in f];tids.append(face)
        st=uv[f]
        uvarea=abs(np.linalg.det(st[1:]-st[0]))*.5;totaluv+=float(uvarea)
        assert uvarea>0
        for k in range(3):
            i=face[k];j=face[k-1]
            links[i].add(j);meshlinks[i].add(j)
            uvlinks[tuple(st[k])].add(tuple(st[k-1]))
            edges[tuple(sorted([i,j]))]+=1
            directions[i,j]+=1
    print('export:',m['name'],len(idx),'triangles, vertex count by welded component',components(meshlinks))
    triangles+=len(idx)
print('union',components(links),Counter(edges.values()),'UV area',totaluv,'islands',len(components(uvlinks)))
assert triangles<=5500 and set(edges.values())=={2}
assert len(components(links))==1
assert set(directions.values())=={1}
bvh=BVHTree.FromPolygons(xyz,tids,all_triangles=True)
cross=[(a,b) for a,b in bvh.overlap(bvh) if a<b and set(tids[a]).isdisjoint(tids[b])]
print('export crossings',len(cross))
assert not cross
def writeglb():
    # Discard unreferenced constant keys and rebuild the aligned buffer views.
    refs=[(skin,'inverseBindMatrices') for skin in gltf['skins']]
    for mesh in gltf['meshes']:
        for prim in mesh['primitives']:
            refs.append((prim,'indices'))
            refs.extend((prim['attributes'],k) for k in prim['attributes'])
    refs.extend((smp,k) for smp in samplers for k in ('input','output'))
    def compact(key,refs):
        ids=sorted({item[k] for item,k in refs})
        remap={old:new for new,old in enumerate(ids)}
        gltf[key]=[gltf[key][i] for i in ids]
        for item,k in refs:item[k]=remap[item[k]]
    compact('accessors',refs)
    compact('bufferViews',[(a,'bufferView') for a in gltf['accessors']+gltf['images']])
    buf=bytearray()
    for view in gltf['bufferViews']:
        old=view.get('byteOffset',0)
        buf.extend(bytes(-len(buf)%4))
        view['byteOffset']=len(buf)
        buf.extend(binary[old:old+view['byteLength']])
    gltf['buffers'][0]['byteLength']=len(buf)
    buf.extend(bytes(-len(buf)%4))
    payload=struct.pack('<I4s',len(buf),b'BIN\0')+buf
    doc=json.dumps(gltf,separators=(',',':')).encode();doc+=b' '*(-len(doc)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(doc)+len(payload),len(doc),b'JSON')+doc+payload)
hold=armature.bones['hold.R'].head_local
print('ball center clearance', BVHTree.FromPolygons(V,[inds for _,inds,_ in tri],all_triangles=True).find_nearest(hold*500))
# Check actual spacing, including the cap fans. Also estimate texel area from the GLB.
for i,(n,(a,b,c,d)) in enumerate(charts.items()):
    for j,(tag,(x,y,w,h)) in enumerate(charts.items()):
        if j>=i:continue
        sep=max(x-a-c,a-x-w,y-b-d,b-y-h)
        assert sep>=8,(tag,n,sep)
print('min altitude',min(p[1] for p in xyz),'highest',max(p[1] for p in xyz))
# Short edge and thin area report for silhouette inspection.
co=np.asarray(xyz)
pp=co[np.asarray(tids)]
areas=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)/2
print('area percentiles mm2',np.percentile(areas*1e6,[0,1,50,99,100]))
assert min(areas)>1e-9

if 'ball' in args:
    groups=[{'arm.R'},{'thumb.R'},{'digit0.R','digit1.R','digit2.R'}, {'torso','leg.R','end'}]
    subtrees=[BVHTree.FromPolygons(V,[indices for name,indices,_ in tri if name in tags],all_triangles=True) for tags in groups]
    options=[]
    for X in range(-175,-125,2):
        for Y in range(-85,-10,2):
            for Z in range(89,143,2):
                center=(X,Y,Z)
                d=[tree.find_nearest(Vector(center))[3] for tree in subtrees]
                score=(d[0]-40)**2+(d[1]-40)**2+(d[2]-40)**2+.024*(Y+35)**2+sum(max(0,40-k)**2*3 for k in d)+max(0,49-d[3])**2
                options.append((round(score,2),center,np.round(d,1)))
    print('ball',sorted(options)[:4])

# Look for similarly oriented surfaces across a sub-6-mm gap.
near=set()
for face_id,(p,q,r) in enumerate(pp):
    n=Vector(np.cross(q-p,r-p)).normalized()
    center=Vector((p+q+r)/3)
    for sign in (1,-1):
        hit,normal,k,dist=bvh.ray_cast(center+n*.000001*sign,n*sign,.006)
        if k!=None and k!=face_id and normal.dot(n)>.75 and set(tids[k]).isdisjoint(tids[face_id]):near.add(tuple(sorted((k,face_id))))
print('same direction under 6mm',len(near),list(near)[:10])
assert not near

assert min(p[1] for p in xyz)==0.
assert set(gltf['extensionsUsed'])=={'KHR_materials_unlit'}
assert len(components(uvlinks))==len(charts)
writeglb()


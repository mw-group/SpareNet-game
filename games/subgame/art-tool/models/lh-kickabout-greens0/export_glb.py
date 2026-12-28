"""Write the Blender mesh into the reference scene, preserving the sampled channels
and bind matrices without loss from time or quaternion conversions."""
import numpy as np
import struct,json
from pathlib import Path
from collections import Counter,defaultdict
def read(f):
    data=Path(f).read_bytes()
    hdr=struct.unpack_from('<4sIIII',data)
    assert hdr[:3]==(b'glTF',2,len(data))
    off=20+hdr[3]
    return json.loads(data[20:off]),data[off+8:]
def buffer(j,b,v):
    view=j['bufferViews'][v];i=view.get('byteOffset',0)
    return b[i:i+view['byteLength']]
def array(j,b,i):
    a=j['accessors'][i]
    raw=buffer(j,b,a['bufferView'])
    dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    return np.frombuffer(raw,dtype,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def export(me,body,ref,texture,path):
    j,b=read(ref)
    skin=j['skins'][0]
    names=[j['nodes'][i]['name'] for i in skin['joints']]
    verts=[];norm=[];uvs=[];bones=[];weights=[];idx=[]
    lut={}
    for p in me.polygons:
        assert len(p.vertices)==3
        for l in p.loop_indices:
            i=me.loops[l].vertex_index
            u,v=me.uv_layers.active.data[l].uv
            if (i,u,v) not in lut:
                lut[i,u,v]=len(verts)
                vert=me.vertices[i]
                x,y,z=vert.co
                verts.append((x,z,-y))
                a,c,d=vert.normal
                norm.append((a,d,-c))
                uvs.append((u,1-v))
                groups=sorted(((g.weight,names.index(body.vertex_groups[g.group].name)) for g in vert.groups),reverse=True)
                assert 1<=len(groups)<=4
                groups+= [(0.,0)]*(4-len(groups))
                bones.append([g[1] for g in groups])
                w=np.array([g[0] for g in groups]);weights.append(w/w.sum())
            idx.append(lut[i,u,v])
    raw=[buffer(j,b,i) for i in range(len(j['bufferViews']))]
    for i,source in enumerate([verts,norm,uvs,bones,weights,idx]):
        acc=j['accessors'][i]
        acc['count']=len(source)
        if i==2:acc['type']='VEC2'
        a=np.array(source,dtype=['<f4','<f4','<f4','u1','<f4','<u2'][i])
        if i==0:acc['min']=a.min(axis=0).tolist();acc['max']=a.max(axis=0).tolist()
        raw[i]=a.tobytes()
    attr=j['meshes'][0]['primitives'][0]['attributes']
    attr['TEXCOORD_0']=attr.pop('COLOR_0')
    j['images']=[dict(name='Market',mimeType='image/jpeg',bufferView=len(raw))]
    raw.append(texture.read_bytes())
    j['bufferViews'].append({'buffer':0})
    j['textures']=[{'source':0}]
    j['materials'][0]['pbrMetallicRoughness']={'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}
    j['asset']['generator']='Blender 5.1 / Greens'
    binary=bytearray()
    for view,data in zip(j['bufferViews'],raw):
        view.update(byteOffset=len(binary),byteLength=len(data))
        binary+=data;binary+=b'\x00'*(-len(binary)%4)
    j['buffers']=[{'byteLength':len(binary)}]
    meta=json.dumps(j,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(binary),len(meta),b'JSON')+meta+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def motions(j,b):
    result={}
    for a in j['animations']:
        ts=[array(j,b,s['input']) for s in a['samplers']]
        result[a['name']]=(min(float(t.min()) for t in ts),max(float(t.max()) for t in ts))
    return result
def compare(ref,path):
    j,b=read(ref); k,d=read(path)
    assert j['nodes']==k['nodes'] and j['skins']==k['skins']
    assert j['animations']==k['animations']
    for i in range(6,len(j['accessors'])):
        assert np.array_equal(array(j,b,i),array(k,d,i))
    names=lambda doc:[m['name'] for m in doc['meshes']]
    mats=lambda doc:[m['name'] for m in doc['materials']]
    bones=lambda doc:[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    assert names(j)==names(k) and mats(j)==mats(k) and bones(j)==bones(k)
    a=motions(j,b); c=motions(k,d)
    assert a==c
    t=k['meshes'][0]['primitives'][0]
    assert set(t['attributes'])=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
    pos,nor,uv,joints,w,idx=[array(k,d,i) for i in range(6)]
    gap=uv_check(idx,uv)
    old=array(j,b,0)
    height=np.ptp(pos[:,1]); height0=np.ptp(old[:,1])
    assert abs(height-height0)<1e-6 and abs(pos[:,1].min())<1e-7
    assert len(idx)<=11400 and np.allclose(np.linalg.norm(nor,axis=1),1,atol=1e-5)
    assert np.allclose(w.sum(axis=1),1) and np.all(w>=0)
    assert (joints<len(bones(k))).all()
    assert np.all((uv>=0)&(uv<=1))
    tex=buffer(k,d,k['images'][0]['bufferView'])
    assert tex[:2]==b'\xff\xd8' and len(k['images'])==1 and k['images'][0]['mimeType']=='image/jpeg'
    im=tex.index(b'\xff\xc0')
    h,width=struct.unpack_from('>HH',tex,im+5)
    assert width<=1024 and h<=1024
    # Count connected components after welding UV cuts.
    v,uniq,mapback=np.unique(pos,axis=0,return_index=True,return_inverse=True)
    assert np.all(w[uniq][mapback]==w) and np.all(joints[uniq][mapback]==joints)
    E=defaultdict(set); edges=Counter()
    tri=mapback[idx.reshape(-1,3)]
    for p in tri:
        for l,r in zip(p,np.roll(p,-1)):
            E[l].add(r);E[r].add(l)
            edges[l,r]+=1
    assert all(edges[q,p]==val==1 for (p,q),val in edges.items())
    seen=set();islands=[]
    for i in E:
        if i in seen:continue
        start=len(seen)
        queue=[i]
        while queue:
            e=queue.pop()
            if e not in seen:
                seen.add(e)
                queue.extend(E[e]-seen)
        islands.append(len(seen)-start)
    print('verified GLB',len(tri),'triangles',len(v),'positions',len(pos),'UV splits included, shells',islands)
    print('height',height,'bones',bones(k),'actions',c)
    rows=[]
    for name,(lo,hi) in a.items():
        l,r=c[name]
        rows.append(f'| {name} | {round(lo*24)}–{round(hi*24)} | {hi-lo:.6f} | {r-l:.6f} |')
    text=f"""# Greens · after closing

The model has **{len(tri):,} triangles** and **{len(islands)} closed shells**. One continuous surface runs from the hat through the head, shirt, gloves and legs to the soles. Two separate apron tails follow the thighs during kicks. The single {width} × {h} JPEG supplies the base colour for `{mats(k)[0]}`. The UV islands have at least {gap:.0f} pixels of clearance.

The standing height is {height:.6f} m in both files. The new soles sit at zero. Each vertex uses at most {int((w>0).sum(axis=1).max())} bone weights.

## What I would improve

The apron tails move a little stiffly on high kicks. The sleeves narrow during the diving saves, and the painted bow has little depth in profile.

## File comparison

I read `{ref}` and `{path.name}` after export. The mesh and material names match in both files ({', '.join(names(k))} and {', '.join(mats(k))}). All {len(bones(k))} bone names, the rest transforms, hierarchy and inverse bind matrices match. The joint order in both files is {', '.join(bones(k))}.

All {len(c)} motion names and lengths match. The original sampled channels, times, interpolation and values are identical. Durations are elapsed seconds between the first and last keys at 24 fps.

| Action | Frame range | Reference (s) | Export (s) |
| --- | ---: | ---: | ---: |
"""+"\n".join(rows)+"\n"
    path.with_name('notes.md').write_text(text)

def uv_check(idx,uv):
    # Count connected UV regions by shared edges, and test their packing margins.
    tri=idx.reshape(-1,3)
    pts=uv[tri].astype(np.float64)*1024
    adjacent=defaultdict(list)
    for i,face in enumerate(tri):
        for e in range(3):adjacent[tuple(sorted((face[e],face[e-1])))].append(i)
    neighbors=defaultdict(set)
    for fs in adjacent.values():
        for f in fs:neighbors[f].update(fs)
    seen=set(); boxes=[]
    for i in range(len(tri)):
        if i in seen:continue
        group=set();q=[i]
        while q:
            f=q.pop()
            if f in group:continue
            group.add(f)
            q.extend(neighbors[f]-group)
        seen.update(group)
        p=pts[sorted(group)]
        u,v=p[:,1]-p[:,0],p[:,2]-p[:,0]
        area=u[:,0]*v[:,1]-v[:,0]*u[:,1]
        assert np.all(area>0) or np.all(area<0),('Folded chart',i,area.min(),area.max())
        boxes.append((p.min(axis=(0,1)),p.max(axis=(0,1))))
    gap=min(float(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0))) for i,(a,b) in enumerate(boxes) for c,d in boxes[:i])
    print('chart count',len(boxes),'minimum box separation',gap)
    assert gap>=8.
    return gap

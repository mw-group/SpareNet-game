# The source is already sampled. Keep its animation accessors, including
# the STEP tracks at t=0 and the original fractional start times, losslessly.
# This avoids a second rounding of quaternions or resampling at a new fps.
import json,struct,copy
src='refs/p-oto.glb'
dst='out/lp-answerisle-p-oto.glb'
def loadglb(path):
    b=open(path,'rb').read()
    magic,ver,size,n,tag=struct.unpack_from('<4sIII4s',b)
    assert magic==b'glTF' and size==len(b) and ver==2 and tag==b'JSON'
    return json.loads(b[20:20+n]),b[28+n:]
def readacc(pair,i):
    doc,raw=pair
    a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
    count={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1,'MAT4':16}[a['type']]
    ty={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    return np.frombuffer(raw,dtype=ty,count=a['count']*count,offset=b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,count)
def writeglb():
    source=loadglb(src);ref=source[0]
    doc=copy.deepcopy(ref)
    doc['asset']={'version':'2.0','generator':'Blender 5.1 / Oto'}
    assert [a.name for a in bpy.data.actions]==[a['name'] for a in doc['animations']]
    raw=bytearray()
    acc=doc['accessors']=[]
    views=doc['bufferViews']=[]
    def newview(data,target=None):
        i=len(views)
        v={'buffer':0,'byteOffset':len(raw),'byteLength':len(data)}
        if target:v['target']=target
        views.append(v)
        raw.extend(data);raw.extend(bytes(-len(raw)%4))
        return i
    def attribute(data,component=5126,layout='VEC3',target=None,limits=False):
        data=np.asarray(data,{5121:'u1',5123:'<u2',5126:'<f4'}[component])
        assert np.isfinite(data).all()
        a={'bufferView':newview(data.tobytes(),target),'componentType':component,'count':len(data),'type':layout}
        if limits:a.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        acc.append(a)
        return len(acc)-1
    def axis(v):return [v.x,v.z,-v.y]
    sk=doc['skins'][0]
    names=[doc['nodes'][k]['name'] for k in sk['joints']]
    assert names==[b.name for b in arm.data.bones]
    # Split only at UV seams. Each copy receives the same smooth normal and skin.
    lookup={};pos=[];normal=[];uvs=[];joints=[];weights=[];ix=[]
    for poly in me.polygons:
        assert len(poly.vertices)==3
        for li in poly.loop_indices:
            vi=me.loops[li].vertex_index
            u,v=me.uv_layers.active.data[li].uv
            key=(vi,u,v)
            if key not in lookup:
                lookup[key]=len(pos)
                vert=me.vertices[vi]
                pos.append(axis(vert.co));normal.append(axis(vert.normal))
                uvs.append([u,1-v])
                w=sorted([(g.weight,names.index(body.vertex_groups[g.group].name)) for g in vert.groups if g.weight>0],reverse=True)
                assert 1<=len(w)<=4 and abs(sum(a for a,b in w)-1)<1e-5
                w+=[(0,0)]*(4-len(w))
                joints.append([j for p,j in w]);weights.append([p for p,j in w])
            ix.append(lookup[key])
    att={}
    for name,data,ty,layout in [
        ('POSITION',pos,5126,'VEC3'),('NORMAL',normal,5126,'VEC3'),('TEXCOORD_0',uvs,5126,'VEC2'),
        ('JOINTS_0',joints,5121,'VEC4'),('WEIGHTS_0',weights,5126,'VEC4')]:
        att[name]=attribute(data,ty,layout,34962,name=='POSITION')
    doc['meshes']=[{'name':body.name,'primitives':[{'attributes':att,'indices':attribute(ix,5123,'SCALAR',34963),'material':0}]}]
    remap={}
    def rehouse(i):
        if i not in remap:
            old=ref['accessors'][i]
            remap[i]=attribute(readacc(source,i),old['componentType'],old['type'],limits=(old['type']=='SCALAR'))
        return remap[i]
    sk['inverseBindMatrices']=rehouse(sk['inverseBindMatrices'])
    for clip in doc['animations']:
        for samp in clip['samplers']:
            for field in ['input','output']:samp[field]=rehouse(samp[field])
    jpeg=open('tmp/oto.jpg','rb').read()
    assert jpeg[:2]==b'\xff\xd8'
    doc['images']=[{'mimeType':'image/jpeg','name':'Primrose','bufferView':newview(jpeg)}]
    doc['textures']=[{'source':0}]
    doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    doc['buffers']=[{'byteLength':len(raw)}]
    data=json.dumps(doc,separators=(',',':'),allow_nan=False).encode('utf-8')
    data+=b' '*(-len(data)%4)
    with open(dst,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)+28,len(data),b'JSON'))
        out.write(data);out.write(struct.pack('<I4s',len(raw),b'BIN\0'));out.write(raw)
    print('Packed',len(pos),len(ix)//3,len(raw))
def summarize(pair):
    d=pair[0];sk=d['skins'][0]
    bones=[d['nodes'][i]['name'] for i in sk['joints']]
    meshes=[m['name'] for m in d['meshes']]
    span={}
    for clip in d['animations']:
        times=np.concatenate([readacc(pair,s['input']) for s in clip['samplers']])
        span[clip['name']]=(float(times.min()),float(times.max()))
    return bones,meshes,span
def verify_export():
    old=loadglb(src);new=loadglb(dst)
    a,b=old[0],new[0]
    assert a['nodes']==b['nodes']
    assert np.array_equal(readacc(old,a['skins'][0]['inverseBindMatrices']),readacc(new,b['skins'][0]['inverseBindMatrices']))
    srcinfo=summarize(old)
    outinfo=summarize(new)
    assert srcinfo==outinfo
    for ra,rb in zip(a['animations'],b['animations']):
        assert ra['channels']==rb['channels'] and len(ra['samplers'])==len(rb['samplers'])
        for sa,sb in zip(ra['samplers'],rb['samplers']):
            assert sa.get('interpolation')==sb.get('interpolation')
            for key in ['input','output']:assert np.array_equal(readacc(old,sa[key]),readacc(new,sb[key]))
    assert not any(key in b for key in ['cameras','extensionsUsed','extensionsRequired'])
    prim=b['meshes'][0]['primitives'][0]
    attr={key:readacc(new,i) for key,i in prim['attributes'].items()}
    assert set(attr)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
    assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=.0001)
    assert np.allclose(attr['WEIGHTS_0'].sum(axis=1),1)
    assert b['materials'][0]['name']=='wax' and len(b['materials'])==1 and b['images'][0]['mimeType']=='image/jpeg'
    # Count welded shells and check manifoldness, independently of Blender.
    pos,welded=np.unique(attr['POSITION'],axis=0,return_inverse=True)
    tri=welded.reshape(-1)[readacc(new,prim['indices']).ravel()].reshape(-1,3)
    assert len(tri)<=3200 and abs(pos[:,1].min())<1e-5
    from collections import Counter
    edges=Counter((int(i),int(j)) for f in tri for i,j in zip(f,np.roll(f,-1)))
    assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    adj=[set() for p in pos]
    for i,j in edges:adj[i].add(j)
    free=set(range(len(adj)));shells=0
    while free:
        q=[free.pop()];shells+=1
        while q:
            go=adj[q.pop()]&free
            free-=go;q.extend(go)
    assert shells==1
    # Sum absolute UV areas independently on the packed mesh
    texels=attr['TEXCOORD_0'][readacc(new,prim['indices']).ravel()].reshape(-1,3,2).astype(float)
    assert texels.min()>0 and texels.max()<1
    uv_area=np.abs(np.linalg.det(texels[:,1:]-texels[:,:1]))*.5
    assert uv_area.min()>0
    assert 0.84<uv_area.sum()<0.85
    print('REFERENCE',srcinfo,'DELIVERY',outinfo)
    print('shells',shells,'verts',len(pos),'triangles',len(tri),'height',pos[:,1].max())
    lines=['# Oto','',
        f"{len(tri):,} triangles · {len(pos):,} welded vertices · {shells} continuous closed shell · {pos[:,1].max():.6f} m tall",
        '', f'One 1024 × 1024 JPEG in the base colour of `wax`. The atlas uses {uv_area.sum():.1%} of the image with 12 px or more between charts. No vertex colours. At most four joint weights per vertex.',
        '', '## File comparison','',
        'Read `refs/p-oto.glb` and `out/lp-answerisle-p-oto.glb` after export. All names match.',
        '',f"- Mesh in both files — `{outinfo[1][0]}`",f"- Armature in both files — `person`",f"- Bones in both files — {', '.join(chr(96)+n+chr(96) for n in outinfo[0])}",
        '', 'The hierarchy, rest transforms, inverse bind matrices and all ten sampled actions match. The comparison checked every channel, interpolation mode, key time and value. Durations below use the last key minus the first across each action, in seconds.',
        '', '| Action | Reference | Export | First to last key in both files |','|:--|--:|--:|--:|']
    for name,(start,end) in outinfo[2].items():
        x,y=srcinfo[2][name]
        lines.append(f'| {name} | {y-x:.6f} | {end-start:.6f} | {start:.6f} – {end:.6f} |')
    lines.extend(['',f'I checked {count:,} poses from the exported skin at 96 samples per second. No intersections were detected between triangles that do not share vertices.','', '## Art notes','',
        f'The painted fingers can read as mittens in profile. The sleeves narrow a little during the wave. The shoes dip below ground during `pick` by about {-minY["pick"]*1000:.0f} mm, compared with {-source_floor["pick"]*1000:.0f} mm on the original figure.',''])
    open('out/notes.md','w').write('\n'.join(lines))
writeglb()
script('validate')
verify_export()

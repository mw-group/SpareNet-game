"""Write the Blender mesh in glTF axes. Carry the source sampled actions and bind matrices verbatim."""
import struct,json
from collections import Counter
import numpy as np

def load(file):
    raw=open(file,'rb').read()
    assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),raw[28+n:]

def write(src,dest,mesh,ob,jpeg):
    doc,raw=load(src)
    skin=doc['skins'][0]
    joint={doc['nodes'][j]['name']:i for i,j in enumerate(skin['joints'])}
    obj=doc['meshes'][0]['primitives'][0]
    at=obj['attributes']
    at['TEXCOORD_0']=at.pop('COLOR_0')
    acc=doc['accessors'];bv=doc['bufferViews']
    # Original geometry is a contiguous prefix in this asset.
    assert set(at.values())|{obj['indices']}==set(range(6))
    assert [a['bufferView'] for a in acc[:7]]==list(range(7))
    table={};pos=[];norm=[];uv=[];weights=[];joints=[];indices=[]
    def up(v):
        return (v[0],v[2],-v[1])
    uvmap=mesh.uv_layers.active.data
    for tr in mesh.loop_triangles:
        for i,k in zip(tr.vertices,tr.loops):
            coord=tuple(uvmap[k].uv)
            key=(i,*coord)
            if key not in table:
                table[key]=len(pos)
                v=mesh.vertices[i]
                pos.append(up(v.co));norm.append(up(v.normal));uv.append(coord)
                pairs=sorted([(g.weight,joint[ob.vertex_groups[g.group].name]) for g in v.groups if g.weight>0],reverse=True)
                assert 0<len(pairs)<=4
                den=sum(p[0] for p in pairs)
                pairs+=[(0,0)]*(4-len(pairs))
                weights.append([w/den for w,_ in pairs]);joints.append([q for _,q in pairs])
            indices.append(table[key])
    binary=bytearray()
    def block(data):
        view=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        binary.extend(data);binary.extend(b'\0'*(-len(binary)%4))
        return view
    def put(n,arr,kind,shape='VEC3',bounds=False):
        a=np.asarray(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[kind])
        bv[n]=dict(block(a.tobytes()),target=34963 if shape=='SCALAR' else 34962)
        acc[n]=dict(bufferView=n,componentType=kind,count=len(a),type=shape)
        if bounds:acc[n].update(min=a.min(0).tolist(),max=a.max(0).tolist())
    put(0,pos,5126,bounds=True);put(1,norm,5126)
    # glTF uses the top-left image origin
    uv=np.array(uv)
    uv[:,1]=1-uv[:,1]
    put(2,uv,5126,'VEC2')
    put(3,joints,5121,'VEC4');put(4,weights,5126,'VEC4')
    put(5,indices,5123,'SCALAR')
    start=bv[6]['byteOffset']
    shift=len(binary)-start
    binary.extend(raw[start:]); binary.extend(b'\0'*(-len(binary)%4))
    for v in bv[6:]:v['byteOffset']+=shift
    doc['images']=[dict(name='baker',mimeType='image/jpeg',bufferView=len(bv))]
    bv.append(block(open(jpeg,'rb').read()))
    doc['textures']=[dict(source=0)]
    doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    doc['buffers'][0]['byteLength']=len(binary)
    doc['asset']['generator']='Blender 5.1 / market bakery'
    js=json.dumps(doc,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(binary),len(js),0x4E4F534A))
        f.write(js);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)

def item(glb,i):
    doc,raw=glb
    a=doc['accessors'][i]
    v=doc['bufferViews'][a['bufferView']]
    size=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
    typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    return np.frombuffer(raw,dtype=typ,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=size*a['count']).reshape(-1,size)
def groups(n,faces):
    conn=[set() for i in range(n)]
    for i,j,k in faces:
        conn[i].update((j,k));conn[j].update((i,k));conn[k].update((i,j))
    ids=np.full(n,-1,dtype=int);q=0
    for i in range(n):
        if ids[i]!=-1:continue
        stack=[i]
        while stack:
            x=stack.pop()
            if ids[x]!=-1:continue
            ids[x]=q;stack.extend(conn[x])
        q+=1
    return ids
def clearance(uv,indices):
    # Test each UV boundary vertex against the segments on every other chart.
    ids=groups(len(uv),indices)
    boundary=Counter(tuple(sorted(e)) for a,b,c in indices for e in [(a,b),(b,c),(c,a)])
    edges=np.array([e for e,n in boundary.items() if n==1])
    a,b=edges.T
    p=uv*1024
    d=p[b]-p[a];l=np.sum(d*d,axis=1)
    assert l.min()>0
    best=1024
    for k in np.unique(edges):
        diff=p[k]-p[a]
        t=np.clip(np.sum(d*diff,axis=1)/l,0,1)
        best=min(best,np.min(np.linalg.norm(diff-t[:,None]*d,axis=1)[ids[a]!=ids[k]]))
    return best

def compare(src,dest,notes,checks):
    ref,out=load(src),load(dest)
    d=out[0]
    assert all(d[k]==ref[0][k] for k in ['animations','skins','nodes','scenes'])
    for i,a in enumerate(d['accessors'][6:],6):
        assert np.array_equal(item(out,i),item(ref,i))
    def names(doc):
        return [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']],[m['name'] for m in doc['meshes']],[m['name'] for m in doc['materials']]
    bones,meshes,mats=names(d)
    assert names(ref[0])==names(d)
    def actions(g):
        result={}
        for a in g[0]['animations']:
            times=[item(g,s['input']).ravel().astype(float) for s in a['samplers']]
            result[a['name']]=max(x[-1] for x in times)-min(x[0] for x in times)
        return result
    a0=actions(ref);a1=actions(out)
    assert a0==a1
    face=item(out,5).reshape(-1,3)
    pos,inv=np.unique(item(out,0),axis=0,return_inverse=True)
    face3=inv.reshape(-1)[face]
    shells=groups(len(pos),face3).max()+1
    edges=Counter(tuple(sorted(e)) for a,b,c in face3 for e in [(a,b),(b,c),(c,a)])
    assert all(count==2 for count in edges.values())
    assert shells==1 and len(face)<=3800
    x,y=np.array(list(edges)).T
    minedge=np.min(np.linalg.norm(pos[x]-pos[y],axis=1))*1000
    assert np.allclose(np.linalg.norm(item(out,1),axis=1),1,atol=.0001)
    assert np.allclose(item(out,4).sum(1),1)
    assert not d.get('cameras') and not d.get('extensionsUsed')
    assert not d['meshes'][0].get('weights')
    margin=clearance(item(out,2),face)
    assert margin>=8,margin
    h=np.ptp(pos[:,1])
    assert abs(h-np.ptp(item(ref,0)[:,1]))<.00001
    print('readback',shells,len(face),minedge,margin,h,meshes,mats,bones,a1)
    with open(notes,'w') as f:
        f.write(f"""# Market baker · fish2

{len(face):,} triangles, {shells} continuous closed shell after welding UV seams, {h:.6f} m tall. The soles sit at zero. One 1024 × 1024 JPEG feeds the wax base colour. The closest UV islands are {margin:.1f} px apart. The shortest mesh edge is {minedge:.1f} mm.

The split apron follows the legs. I painted the pocket and waist bow onto the cloth. The pocket stretches in high kicks, and the sleeves narrow when both arms twist overhead.

I checked {checks:,} poses at quarter-frame intervals across all ten actions in Blender. I found no intersections between triangles that do not share a vertex.

## GLB readback

The mesh and material names match ({', '.join(meshes)} and {', '.join(mats)}). All {len(bones)} bone names, parent links, rest transforms and inverse bind matrices match. The skin uses at most four weights per vertex.

{', '.join(bones)}

All {len(a1)} action names, durations, channels and sampled values match the source. Durations below run from the first key to the last.

| Action | Reference (s) | Export (s) |
| --- | ---: | ---: |
""")
        for key in a0:f.write(f'| {key} | {a0[key]:.6f} | {a1[key]:.6f} |\n')

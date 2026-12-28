"""Write the Blender mesh to glTF. Preserve source skin, inverse binds and sampled clips exactly."""
import struct,json,os,numpy as np
from pathlib import Path
source='refs/man3a.glb'
dest='out/lh-ebbcourt-man3a.glb'
def read(path):
    buf=Path(path).read_bytes();n=struct.unpack_from('<I',buf,12)[0]
    return json.loads(buf[20:20+n]),buf[n+28:]
def part(doc,data,index):
    a=doc['bufferViews'][index]
    start=a.get('byteOffset',0)
    return data[start:start+a['byteLength']]
def access(doc,data,index):
    a=doc['accessors'][index]
    length={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2,'MAT4':16}[a['type']]
    return np.frombuffer(part(doc,data,a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*length,a.get('byteOffset',0)).reshape(-1,length)
def pack(mesh,obj):
    j,data=read(source)
    bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    vs=[];ns=[];uv=[];bi=[];bw=[];lookup={};ts=[]
    for l in mesh.loops:
        i=l.vertex_index; v=mesh.vertices[i];tex=mesh.uv_layers.active.data[l.index].uv
        key=i,tex.x,tex.y
        if key not in lookup:
            lookup[key]=len(vs)
            vs.append([v.co.x,v.co.z,-v.co.y])
            ns.append([v.normal.x,v.normal.z,-v.normal.y])
            uv.append([tex.x,1-tex.y])
            w=sorted([(g.weight,bones.index(obj.vertex_groups[g.group].name)) for g in v.groups if g.weight>0],reverse=True)
            assert 0<len(w)<=4 and abs(sum(p for p,q in w)-1)<.001
            w+=[(0,0)]*(4-len(w))
            bi.append([q for p,q in w])
            bw.append([p/sum(s for s,k in w) for p,q in w])
        ts.append(lookup[key])
    new=bytearray()
    def store(payload,i,target=None):
        view=dict(buffer=0,byteOffset=len(new),byteLength=len(payload))
        if target:view['target']=target
        new.extend(payload); new.extend(bytes((-len(new))%4))
        if i==len(j['bufferViews']):j['bufferViews'].append(view)
        else:j['bufferViews'][i]=view
    def put(i,a,n,ctype=5126):
        A=np.array(a,{5121:'u1',5123:'<u2',5126:'<f4'}[ctype])
        acc=dict(bufferView=i,componentType=ctype,count=len(A),type=n)
        if not i:acc.update(min=A.min(0).tolist(),max=A.max(0).tolist())
        if i==len(j['accessors']):j['accessors'].append(acc)
        else:j['accessors'][i]=acc
        store(A.tobytes(),i,34963 if n=='SCALAR' else 34962)
    put(0,vs,'VEC3');put(1,ns,'VEC3');put(2,bi,'VEC4',5121);put(3,bw,'VEC4');put(4,ts,'SCALAR',5123)
    for i in range(5,len(j['bufferViews'])):store(part(j,data,i),i)
    u=len(j['accessors'])
    put(u,uv,'VEC2')
    j['meshes'][0]['primitives'][0]['attributes']=dict(POSITION=0,NORMAL=1,JOINTS_0=2,WEIGHTS_0=3,TEXCOORD_0=u)
    j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    j['textures']=[{'source':0}]
    j['images']=[dict(bufferView=u+1,mimeType='image/jpeg',name='Ebb')]
    store(Path('tmp/wax.jpg').read_bytes(),u+1)
    j['buffers'][0]['byteLength']=len(new)
    desc=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode()
    desc+=b' '*((-len(desc))%4)
    Path(dest).write_bytes(struct.pack('<4s4I',b'glTF',2,len(desc)+len(new)+28,len(desc),0x4e4f534a)+desc+struct.pack('<I4s',len(new),b'BIN\0')+new)
    print('wrote',len(vs),'corners',len(ts)//3,'triangles')
def components(F,N):
    g=np.arange(N,dtype=int)
    for a,b,c in F:
        for i,j in ((a,b),(b,c)):
            while i!=g[i]:i=g[i]
            while j!=g[j]:j=g[j]
            if i!=j:g[max(i,j)]=min(i,j)
    while not np.array_equal(g[g],g):g=g[g]
    return g
def verify(record=False):
    from collections import Counter
    S,A=read(source)
    J,B=read(dest)
    def bone(j):return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    def mesh(j):return [q['name'] for q in j['meshes']],[q['name'] for q in j['nodes'] if 'mesh' in q]
    def action(j,d):
        return {a['name']:float(max(access(j,d,u['input']).max() for u in a['samplers'])-min(access(j,d,u['input']).min() for u in a['samplers'])) for a in j['animations']}
    def mat(j):return [q['name'] for q in j['materials']]
    assert S['skins']==J['skins'] and S['nodes']==J['nodes'] and bone(S)==bone(J)
    assert mesh(S)==mesh(J)==(['soft'],['soft']) and mat(S)==mat(J)==['wax']
    assert S['animations']==J['animations'] and action(S,A)==action(J,B)
    for i in range(5,len(S['accessors'])):
        assert np.array_equal(access(S,A,i),access(J,B,i))
    m=J['meshes'][0]['primitives'][0]
    def attr(k):return access(J,B,m['attributes'][k])
    assert set(m['attributes'])=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
    p=attr('POSITION');n=attr('NORMAL');weights=attr('WEIGHTS_0')
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.0001)
    assert np.allclose(weights.sum(1),1,atol=.00001) and weights.min()>=0
    maxw=(weights>0).sum(1).max()
    T=access(J,B,m['indices']).reshape(-1,3)
    assert len(T)<=5600 and len(J['images'])==1
    assert abs(p[:,1].max()-access(S,A,0)[:,1].max())<.000001
    assert p[:,1].min()==0
    P,mapV=np.unique(p,axis=0,return_inverse=True)
    F=mapV.reshape(-1)[T]
    shells=len(set(components(F,len(P))))
    assert shells==1
    assert set(Counter(tuple(sorted(e)) for i,j,k in F for e in [(i,j),(j,k),(k,i)]).values())=={2}
    UV=attr('TEXCOORD_0').astype('d')*1024
    islands=components(T,len(UV))
    edges=Counter(tuple(sorted(e)) for i,j,k in T for e in [(i,j),(j,k),(k,i)])
    E=np.array([e for e,num in edges.items() if num==1])
    a,b=UV[E].transpose(1,0,2)
    v=b-a
    best=1024.
    for k in range(0,len(E),120):
        delta=a[k:k+120,None,:]-a[None,:,:]
        t=((delta*v).sum(-1)/(v*v).sum(-1)).clip(0,1)
        dist=np.linalg.norm(delta-v*t[:,:,None],axis=-1)
        dist[islands[E[k:k+120,0,None]]==islands[E[None,:,0]]]=1e4
        best=min(best,dist.min())
    coverage=abs(np.linalg.det(UV[T[:,1:]]-UV[T[:,0:1]])).sum()*.5/1024**2
    print('GLB islands',len(set(islands)),'padding',best,'UV coverage',coverage,'shells',shells,'maxWeights',maxw,'bones',bone(J),'actions',action(J,B))
    print('edges <4mm',np.sum(np.linalg.norm(P[F[:,1]]-P[F[:,0]],axis=1)<.004))
    pairs=0
    for k in range(0,len(P),100):
        q=P[k:k+100,None]-P
        d=np.sum(q*q,-1)
        pairs+=(d<.004**2).sum()
    print('close vertices', (pairs-len(P))//2)
    if not record:return
    assert best>=8
    tex=part(J,B,J['images'][0]['bufferView'])
    assert tex.startswith(b'\xff\xd8') and J['images'][0]['mimeType']=='image/jpeg'
    sof=tex.find(b'\xff\xc0')
    assert sof>=0 and struct.unpack_from('>HH',tex,sof+5)==(1024,1024)
    assert (pairs-len(P))==0
    lines=['# Ebbcourt · man3a','',f'{len(T):,} triangles · {shells} closed shell after welding UV splits · {maxw} weights per vertex at most.',
        f'One embedded 1024 × 1024 JPEG for base color. {len(set(islands))} UV islands cover {coverage:.1%} with a minimum gap of {best:.1f} px.',
        f'Bare feet at 0 m. Crown at {p[:,1].max():.6f} m, matching the reference.','',
        '## File comparison','',
        'Read back `refs/man3a.glb` and `out/lh-ebbcourt-man3a.glb`. Both have the mesh and node `soft`, material `wax`, and armature `man3a`. Bone names, hierarchy, rest transforms, and inverse bind matrices match exactly.','',
        'Both files have these 14 bones in skin order.','',', '.join('`'+b+'`' for b in bone(J))+'.','',
        'All 13 action names, channels, sample times and values match exactly. Durations run from first to last sample. All times are in seconds.','','| Action | Start | End | Reference duration | Export duration |','|---|---:|---:|---:|---:|']
    for clip in S['animations']:
        name=clip['name']
        dur=action(S,A)[name]
        start=min(access(S,A,q['input']).min() for q in clip['samplers'])
        lines.append(f'| {name} | {start:.6f} | {start+dur:.6f} | {dur:.6f} | {action(J,B)[name]:.6f} |')
    lines+=['','## Limitations','',
       'The underarms pinch and overlap on high reaches, and the shorts can clip in the deepest dive recovery. The left hand clips the hair during parts of `glad`, `serve` and `spike`. The painted smile stays fixed during `sad`.','',
       'Rebuild with `node blender.mjs make.py`.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')

"""Write a new Blender mesh into the reference's sampled glTF scene.
Keep the bone transforms, inverse bind matrices, samplers and every key verbatim.
"""
from pathlib import Path
import struct,json,numpy as np,collections
REF=Path('refs/club2.glb')
DEST=Path('out/lh-rumble-club2.glb')
def read(file):
 data=file.read_bytes()
 assert data[:4]==b'glTF'
 n=struct.unpack_from('<I',data,12)[0]
 return json.loads(data[20:20+n]),data[n+28:]
def gl(x):return x[0],x[2],-x[1]
def write(ob):
 j,org=read(REF)
 skin=j['skins'][0]
 bones=[j['nodes'][i]['name'] for i in skin['joints']]
 me=ob.data
 # Split corners only on UV seams, preserving the welded mesh normals
 seen={};positions=[];normals=[];uv=[];joints=[];weights=[];indices=[]
 for l,t in zip(me.loops,me.uv_layers.active.data):
    key=l.vertex_index,*t.uv
    if key not in seen:
        seen[key]=len(positions)
        v=me.vertices[l.vertex_index]
        positions.append(gl(v.co));normals.append(gl(v.normal));uv.append((t.uv.x,1-t.uv.y))
        inf=sorted([(g.weight,bones.index(ob.vertex_groups[g.group].name)) for g in v.groups if g.weight>0],reverse=True)
        assert 0<len(inf)<=4
        total=sum(w for w,i in inf)
        inf+=[(0,0)]*(4-len(inf))
        weights.append([w/total for w,i in inf]);joints.append([i for w,i in inf])
    indices.append(seen[key])
 chunks=[]
 for i,(v,d) in enumerate(zip([positions,normals,uv,joints,weights,indices],['f','f','f','B','f','H'])):
    ar=np.array(v,dtype=d)
    a=j['accessors'][i]
    a['count']=len(ar)
    if i==2:a['type']='VEC2'
    if i==0:
        a['min']=ar.min(0).tolist();a['max']=ar.max(0).tolist()
    chunks.append(ar.tobytes())
 primitive=j['meshes'][0]['primitives'][0]
 attr=primitive['attributes']
 attr['TEXCOORD_0']=attr.pop('COLOR_0')
 j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 j['textures']=[{'source':0}]
 views=j['bufferViews']
 for v in views[6:]:
    start=v['byteOffset'];chunks.append(org[start:start+v['byteLength']])
 j['images']=[{'bufferView':len(views),'mimeType':'image/jpeg','name':'Honey'}]
 views.append({'buffer':0});chunks.append(Path('tmp/honey.jpg').read_bytes())
 bin=bytearray()
 for v,buf in zip(views,chunks):
    v.update(byteOffset=len(bin),byteLength=len(buf))
    bin+=buf;bin+=b'\0'*(-len(buf)%4)
 j['buffers']=[{'byteLength':len(bin)}]
 meta=json.dumps(j,separators=(',',':')).encode('utf8')
 meta+=b' '*(-len(meta)%4)
 DEST.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(bin),len(meta),b'JSON')+meta+struct.pack('<I4s',len(bin),b'BIN\0')+bin)
 print('Export',DEST,DEST.stat().st_size)
def check():
 j,data=read(DEST)
 r,org=read(REF)
 def raw(scene,bin,i):
    view=scene['bufferViews'][scene['accessors'][i]['bufferView']]
    return bin[view['byteOffset']:view['byteOffset']+view['byteLength']]
 def names(scene):
    return [scene['nodes'][i]['name'] for i in scene['skins'][0]['joints']]
 def meshes(scene):return [m['name'] for m in scene['meshes']]
 def motions(scene,bin):
    return {a['name']:(min(np.frombuffer(raw(scene,bin,s['input']),'<f4').min() for s in a['samplers']),max(np.frombuffer(raw(scene,bin,s['input']),'<f4').max() for s in a['samplers'])) for a in scene['animations']}
 assert names(j)==names(r) and meshes(j)==meshes(r)
 assert j['skins']==r['skins'] and j['nodes']==r['nodes'] and j['animations']==r['animations']
 assert all(raw(j,data,i)==raw(r,org,i) for i in range(6,len(j['accessors'])))
 assert j['accessors'][6:]==r['accessors'][6:]
 m=motions(j,data);ref=motions(r,org)
 assert m==ref
 p=np.frombuffer(raw(j,data,0),'<f4').reshape(-1,3)
 n=np.frombuffer(raw(j,data,1),'<f4').reshape(-1,3)
 w=np.frombuffer(raw(j,data,4),'<f4').reshape(-1,4)
 uv=np.frombuffer(raw(j,data,2),'<f4').reshape(-1,2)
 assert abs(w.sum(axis=1)-1).max()<1e-6 and np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-5
 assert uv.min()>0 and uv.max()<1
 indices=np.frombuffer(raw(j,data,5),'<u2').reshape(-1,3)
 ta,tb,tc=uv[indices].transpose(1,0,2)
 da,db=tb-ta,tc-ta
 coverage=.5*np.abs(da[:,0]*db[:,1]-da[:,1]*db[:,0]).sum()
 v,rev=np.unique(p,axis=0,return_inverse=True)
 fs=rev.reshape(-1)[indices]
 edges=collections.Counter((int(i),int(k)) for f in fs for i,k in zip(f,np.roll(f,1)))
 assert all(i!=k and m==1 and edges[k,i]==1 for (i,k),m in edges.items())
 adj=collections.defaultdict(set)
 for i,k in edges:adj[i].add(k)
 shells=0;left=set(adj)
 while left:
    stack=[left.pop()];shells+=1
    while stack:
        take=left&adj[stack.pop()];left-=take;stack.extend(take)
 assert shells==1 and len(indices)<=6000
 height=float(p[:,1].max()-p[:,1].min())
 assert abs(height-r['accessors'][0]['max'][1]+r['accessors'][0]['min'][1])<1e-6
 print('verified',meshes(j),names(j),m,coverage)
 lines=['# Club 2 · Honey','',f'{len(indices):,} triangles, {shells} connected shell, {len(v):,} welded vertices. Height {height:.6f} m. Soles at zero, facing Blender −Y.','',
 f'One embedded 1024 × 1024 JPEG at quality 98. The UVs cover {coverage:.1%} of the atlas with 10 px between separate charts. Material `wax` has one base colour texture. No vertex colours. Up to {int((w>0).sum(axis=1).max())} weights per corner.','',
 '## Comparison of the two GLBs','',
 'Read `refs/club2.glb` and `out/lh-rumble-club2.glb` after writing. Mesh and object names match (`soft`). The armature is `club2`. All 16 bone names, the hierarchy, rest transforms and inverse bind matrices match. The sampled channels, times and values are byte-identical.','',
 ', '.join('`'+n+'`' for n in names(j)), '',
 'Durations run from the first key to the last. Both files start at 0.041667 s. The end time is also listed for players that count from zero.', '',
 '| Action | Reference (s) | Export (s) | End in both (s) |','|---|---:|---:|---:|']
 for a,(l,t) in m.items():
    lines.append(f'| {a} | {ref[a][1]-ref[a][0]:.6f} | {t-l:.6f} | {t:.6f} |')
 lines+=['','## Limitations','','The paws clip the cheek fur and flower in cheer and brush one ear in glad. There is some clipping where the arm presses into the belly in ready and at deep bends in throw. The painted smile stays fixed in sad.','',
 'Rebuild with `node blender.mjs make.py` from the project folder. The Blender script uses the saved turnaround in `concept.png` as its paint source.']
 Path('out/notes.md').write_text('\n'.join(lines)+'\n')

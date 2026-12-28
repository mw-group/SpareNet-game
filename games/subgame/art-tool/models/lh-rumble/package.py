"""Serialize Blender loop triangles and skin, retaining the original sampled actions losslessly."""
import json,struct,numpy as np,math
from pathlib import Path
source='refs/club0.glb'
delivery='out/lh-rumble.glb'
def read(path):
    b=Path(path).read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def pad(b,c=b'\0'):
    return b+c*(-len(b)%4)
def write(o):
    g,old=read(source)
    mesh=o.data
    mesh.calc_loop_triangles()
    lookup={};index=[]
    for tri in mesh.loop_triangles:
        for l in tri.loops:
            key=(mesh.loops[l].vertex_index,*mesh.uv_layers.active.data[l].uv)
            index.append(lookup.setdefault(key,len(lookup)))
    pos=[];norm=[];uv=[];bones=[];weights=[]
    def y_up(a):return (a.x,a.z,-a.y)
    sk=g['skins'][0]
    slots=[g['nodes'][i]['name'] for i in sk['joints']]
    for i,u,v in lookup:
        pt=mesh.vertices[i]
        pos.append(y_up(pt.co));norm.append(y_up(pt.normal));uv.append((u,1-v))
        w=sorted([(a.weight,slots.index(o.vertex_groups[a.group].name)) for a in pt.groups],reverse=True)
        assert 1<=len(w)<=4
        w+=[(0,0)]*(4-len(w))
        bones.append([b for x,b in w]);weights.append([x/sum(t[0] for t in w) for x,b in w])
    blob=b''
    assert g['meshes'][0]['primitives'][0]['attributes'].pop('COLOR_0')==2
    g['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']=2
    for i,(buf,dt) in enumerate(zip([pos,norm,uv,bones,weights,index],['<f','<f','<f','u1','<f','<u2'])):
        a=np.asarray(buf,dtype=dt)
        view=g['bufferViews'][i]
        view.update(byteLength=a.nbytes,byteOffset=len(blob))
        acc=g['accessors'][i]
        acc.update(count=len(buf))
        if i==0:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if i==2:acc.update(type='VEC2')
        blob+=pad(a.tobytes())
    # Keep the binary bind matrices, names, channel maps, samplers and time arrays.
    start=g['bufferViews'][6]['byteOffset']
    for v in g['bufferViews'][6:]:v['byteOffset']+=len(blob)-start
    blob+=old[start:]
    jpeg=Path('paint.jpg').read_bytes()
    g['images']=[dict(name='Saturday matinee',bufferView=len(g['bufferViews']),mimeType='image/jpeg')]
    g['bufferViews'].append(dict(buffer=0,byteLength=len(jpeg),byteOffset=len(blob)))
    blob+=pad(jpeg)
    g['textures']=[dict(source=0)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['buffers'][0]['byteLength']=len(blob)
    g['asset']['generator']='Blender 5.1 / Saturday Matinee'
    j=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
    Path(delivery).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(blob),len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
def data(g,buf,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    n={'MAT4':16,'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
    return np.frombuffer(buf,{5121:'u1',5123:'<u2',5126:'<f'}[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def connected(keys,tri):
    # Join seams by position, then count connected components.
    keys=np.unique(keys,axis=0,return_inverse=True)[1].ravel()
    adj=[set() for _ in range(max(keys)+1)]
    for t in keys[tri]:
        for i in t:adj[i].update(t)
    seen=set();sizes=[]
    for seed in range(len(adj)):
        if seed in seen:continue
        queue={seed};n=0
        while queue:
            i=queue.pop()
            seen.add(i);n+=1
            queue.update(adj[i]-seen)
        sizes.append(n)
    return sizes
def audit():
    a,b=read(source);g,blob=read(delivery)
    assert a['nodes']==g['nodes'] and a['skins']==g['skins'] and a['animations']==g['animations']
    assert a['accessors'][6:]==g['accessors'][6:]
    assert all(np.array_equal(data(a,b,i),data(g,blob,i)) for i in range(6,len(a['accessors'])))
    def names(src):
        return ([src['nodes'][i]['name'] for i in src['skins'][0]['joints']],[x['name'] for x in src['meshes']],[x['name'] for x in src['materials']])
    def timing(src,buf):
        anim={}
        for act in src['animations']:
            times=[data(src,buf,s['input']) for s in act['samplers']]
            anim[act['name']]=(float(min(t.min() for t in times)),float(max(t.max() for t in times)))
        return anim
    old,new=timing(a,b),timing(g,blob)
    assert old==new and names(a)==names(g)
    bones,meshes,mats=names(g)
    pos,norm,uv,joints,w,T=[data(g,blob,i) for i in range(6)]
    T=T.reshape(-1,3)
    shells=connected(pos,T)
    margin,coverage=spacing(uv,T)
    assert margin>=8
    assert len(shells)==2 and len(T)<=6000
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=1e-5) and np.allclose(w.sum(1),1,atol=1e-6)
    assert uv.min()>=0 and uv.max()<=1 and joints.max()<len(bones)
    assert np.all(np.isfinite(pos)) and np.all(w>=0)
    assert np.allclose(pos[:,1].min(),0) and abs(pos[:,1].max()-data(a,b,0)[:,1].max())<1e-6
    assert len(g['images'])==1
    view=g['bufferViews'][g['images'][0]['bufferView']]
    jpeg=blob[view['byteOffset']:][:view['byteLength']]
    assert jpeg[:2]==b'\xff\xd8' and jpeg==Path('paint.jpg').read_bytes()
    p=jpeg.index(b'\xff\xc0')
    h,width=struct.unpack_from('>HH',jpeg,p+5)
    print('validated',len(T),'tris',shells,'shells',len(pos),'split vertices',width,h,'px')
    lines=['# Rumble · Saturday matinee','',
       f'{len(T):,} triangles · {width} × {h} JPEG · two connected components. The badger, clothes, ears, fingers and tail form one continuous surface. The gold frames form the other.',
       '',f'Height {pos[:,1].max():.6f} m. The soles sit at zero. Each vertex uses at most {max((w>0).sum(1))} bone weights. The single colour texture includes lighting, fur, seams and embroidery.',
       f'The UV layout uses {coverage*100:.1f}% of the image. The minimum gap between island bounding boxes is {margin:.0f} px.',
       '','## Comparison after export','',
       'Read both GLBs and compared their nodes, skin, inverse bind matrices and sampled animation data. All match exactly.',
       '',f'Both files contain mesh `{meshes[0]}` and material `{mats[0]}`. The same {len(bones)} bones appear in the same joint order.','',
       ', '.join('`'+n+'`' for n in bones)+'.','',
       'Each action starts at 0.041667 s in both files. The table shows elapsed time from first to last key and the final timestamp used for playback.','',
       '| Action | club0 duration (s) | lh-rumble duration (s) | Last key in both (s) | Match |','| --- | ---: | ---: | ---: | --- |']
    for n in old:
        dur=lambda t:t[n][1]-t[n][0]
        lines.append(f'| {n} | {dur(old):.6f} | {dur(new):.6f} | {new[n][1]:.6f} | Yes |')
    lines+=['','## Limitations','',
      'The raised arms clip the cheek fur and the temples of the glasses in the tightest cheer poses. A sleeve can intersect the shirt at the armpit during ready and throw. The painted smile stays fixed when the head dips in sad.',
      '','## Rebuild','','Run `node blender.mjs make.py` from the project folder. Use `node blender.mjs make.py -- ref` for the reference turnaround.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')

def spacing(uv,T):
    from collections import defaultdict
    parent=list(range(len(T)))
    def get(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    edges={}
    for i,t in enumerate(T):
        for j in range(3):
            k=tuple(sorted((int(t[j]),int(t[j-1]))))
            if k in edges:parent[get(i)]=get(edges[k])
            else:edges[k]=i
    boxes=defaultdict(list)
    for i,t in enumerate(T):boxes[get(i)].extend(t.tolist())
    ends=np.array([(uv[v].min(0),uv[v].max(0)) for v in boxes.values()])*1024
    gaps=np.maximum(ends[:,None,0]-ends[None,:,1],ends[None,:,0]-ends[:,None,1])
    d=np.linalg.norm(np.maximum(0,gaps),axis=2)
    np.fill_diagonal(d,1024.)
    t=uv[T]
    x=t[:,1]-t[:,0];y=t[:,2]-t[:,0]
    A=np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])*.5
    print('islands',len(boxes),'box spacing',d.min(),'area',A.sum(),'smallest',A.min()*1024**2)
    if d.min()<8:
        for a,b in zip(*np.where(d<8)):
            if a<b:print(ends[a],ends[b])
    return d.min(),A.sum()

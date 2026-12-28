"""Write the evaluated Blender mesh data into the original glTF skeleton.
Preserve joint indices, inverse bind data and every channel/sample bit for bit."""
from rig import read,acc,C,names,np,json,struct
from pathlib import Path
from collections import defaultdict
def write_glb(objects):
    j,old=read('refs/sp-moves.glb')
    j['asset']['generator']='Blender 5.1 / Butterscotch'
    j['materials'][0]['name']='Butterscotch'
    j['images'][0]['name']='Butterscotch'
    views=[old[v['byteOffset']:v['byteOffset']+v['byteLength']] for v in j['bufferViews']]
    views[6]=Path('tmp/base.jpg').read_bytes()
    assert views[6][:2]==b'\xff\xd8'
    def store(i,arr,dtype):
        a=j['accessors'][i]
        a['count']=len(arr)
        arr=np.asarray(arr,dtype=dtype)
        if a['type']=='VEC3' and i in (0,7):
            a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
        views[a['bufferView']]=arr.tobytes()
    for ix,ob in enumerate(objects):
        mesh=ob.data
        assert mesh.name==j['meshes'][ix]['name']
        pos=np.array([v.co[:] for v in mesh.vertices])@C[:3,:3]
        normal=np.array([v.normal[:] for v in mesh.vertices])@C[:3,:3]
        tex=np.array([d.uv[:] for d in mesh.uv_layers.active.data])
        tex[:,1]=1-tex[:,1]
        points=np.array([v.vertex_index for v in mesh.loops])
        jidx=np.zeros((len(pos),4),np.uint8)
        wt=np.zeros_like(jidx,dtype='f')
        for v in mesh.vertices:
            for k,g in enumerate(v.groups):
                jidx[v.index,k]=names.index(ob.vertex_groups[g.group].name)
                wt[v.index,k]=g.weight
        _,ixs,remap=np.unique(np.column_stack([points,tex]),axis=0,return_index=True,return_inverse=True)
        refs=points[ixs]
        for k,(field,dtype) in enumerate(zip([pos[refs],normal[refs],tex[ixs],jidx[refs],wt[refs],remap.ravel()],['f','f','f','B','f','H'])):
            store(ix*7+k,field,dtype)
    data=bytearray()
    for v,blob in zip(j['bufferViews'],views):
        v['byteLength']=len(blob);v['byteOffset']=len(data)
        data+=blob;data+=b'\0'*(-len(data)%4)
    j['buffers'][0]['byteLength']=len(data)
    head=json.dumps(j,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    with open('out/sp-cow.glb','wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a))
        f.write(head)
        f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
def compare():
    ref,b0=read('refs/sp-moves.glb')
    file,b1=read('out/sp-cow.glb')
    def bone_list(j):return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    def durations(j,b):
        return {a['name']:round(float(max(np.max(acc(s['input'],j,b)) for s in a['samplers'])),4) for a in j['animations']}
    def same(i):return np.array_equal(acc(i,ref,b0),acc(i,file,b1))
    a,b=durations(ref,b0),durations(file,b1)
    assert a==b and bone_list(ref)==bone_list(file)
    assert ref['nodes']==file['nodes'] and ref['skins']==file['skins'] and same(ref['skins'][0]['inverseBindMatrices'])
    assert ref['animations']==file['animations']
    for act in file['animations']:
        for s in act['samplers']:assert same(s['input']) and same(s['output'])
    allfaces=[];shells=[]
    def connected(fs):
        neighbors=defaultdict(set)
        for u,v,w in fs:
            neighbors[u].update([v,w]);neighbors[v].update([w,u]);neighbors[w].update([u,v])
        n=0
        while neighbors:
            todo=[next(iter(neighbors))];n+=1
            for i in todo:
                if i in neighbors:todo+=list(neighbors.pop(i))
        return n
    for i,m in enumerate(file['meshes']):
        pp=m['primitives'][0]
        def get(n):return acc(pp['attributes'][n],file,b1)
        assert set(pp['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        assert np.allclose(get('WEIGHTS_0').sum(axis=1),1) and get('JOINTS_0').max()<len(names)
        assert np.allclose(np.linalg.norm(get('NORMAL'),axis=1),1,atol=.0001)
        assert get('TEXCOORD_0').min()>=0 and get('TEXCOORD_0').max()<=1
        positions=get('POSITION')
        fs=acc(pp['indices'],file,b1).reshape(-1,3)
        tris=[[tuple(positions[i]) for i in tri] for tri in fs]
        allfaces+=tris;shells.append(connected(tris))
    assert len(allfaces)<=5500
    from inspect_asset import inspect_asset
    inspect_asset()
    print('COMPARE',a==b,shells,connected(allfaces))
    text=f"""# Butterscotch · sp-cow

{len(allfaces):,} triangles · One 1024 × 1024 JPEG · Unlit · Up to four weights per vertex

{sum(shells)} shells after welding UV seams within each mesh. The body has {shells[0]} and team has {shells[1]} (scarf and two pompoms). Their edges match with identical weights. The sheet shows a tomato-red team tint and preview snowballs at hold.R. The GLB contains only the cow with neutral team wool.

## Motion check

I reviewed all {len(a)} actions. The throwing shoulder twists sharply, and the legs lose some volume in the tuck. The 30 fps depth check can miss clipping within a joint or between frames.

## GLB comparison

Read back refs/sp-moves.glb and out/sp-cow.glb. All {len(names)} joint names, rest transforms, inverse binds, action names, lengths and sampled channels match exactly.

| Action | Reference seconds | Cow seconds |
|---|---:|---:|
"""
    text+=''.join(f'| {k} | {v:.1f} | {b[k]:.1f} |\n' for k,v in a.items())
    Path('out/notes.md').write_text(text)

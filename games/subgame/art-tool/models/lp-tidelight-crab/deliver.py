"""Keep the source skeleton's exact local TRS and sample data through GLB I/O."""
import numpy as np, json, struct, math
from pathlib import Path
from collections import Counter
ref='refs/crab.glb'
model='out/lp-tidelight-crab.glb'

class GLB:
    def __init__(self,p):
        data=Path(p).read_bytes()
        magic,version,size,n,tag=struct.unpack_from('<4sIII4s',data)
        assert magic==b'glTF' and version==2 and len(data)==size
        self.j=json.loads(data[20:20+n])
        self.data=bytearray(data[28+n:])
    def buf(self,i):
        a=self.j['accessors'][i];v=self.j['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        offset=v.get('byteOffset',0)+a.get('byteOffset',0)
        n=a['count']; m=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        return np.frombuffer(self.data,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],n*m,offset).reshape(n,m)
    def tracks(self):
        for a in self.j['animations']:
            for ch in a['channels']:
                t=ch['target'];s=a['samplers'][ch['sampler']]
                yield (a['name'],self.j['nodes'][t['node']]['name'],t['path']),(self.buf(s['input'])[:,0],self.buf(s['output']),s['interpolation'])
    def save(self,p):
        txt=json.dumps(self.j,ensure_ascii=False,separators=(',',':')).encode()
        txt+=b' '*(-len(txt)%4)
        data=bytes(self.data);data+=b'\0'*(-len(data)%4)
        Path(p).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(txt)+len(data),len(txt),b'JSON')+txt+struct.pack('<I4s',len(data),b'BIN\0')+data)
    def bones(self):return [self.j['nodes'][i] for i in self.j['skins'][0]['joints']]
    def meshes(self):return [x['name'] for x in self.j['meshes']]
    def lengths(self):
        times={}
        for (name,_,_),(t,_,_) in self.tracks():
            times.setdefault(name,[]).extend(t)
        return {k:(float(min(v)),float(max(v))) for k,v in times.items()}


def sample(track,times,rot):
    t,x,method=track
    out=[]
    for f in times:
        i=max(0,int(np.searchsorted(t,f,side='right'))-1)
        if method=='STEP' or f==t[i] or i==len(t)-1:
            out.append(x[i]);continue
        a=x[i].astype(float);b=x[i+1].astype(float)
        q=float(f-t[i])/float(t[i+1]-t[i])
        if rot:
            if np.dot(a,b)<0:b=-b
            theta=np.arccos(min(1.,np.dot(a,b)))
            if theta>.00001:
                out.append((a*math.sin(theta*(1-q))+b*math.sin(theta*q))/math.sin(theta));continue
        out.append(a+(b-a)*q)
    return np.array(out,np.float32)


def finalize():
    src=GLB(ref)
    file=GLB('tmp/bind.glb');j=file.j
    assert [n['name'] for n in j['nodes']]==[n['name'] for n in src.j['nodes']]
    assert j['skins'][0]['joints']==src.j['skins'][0]['joints']
    j['nodes']=src.j['nodes']
    j['meshes'][0]['name']=src.meshes()[0]
    j['materials'][0]['pbrMetallicRoughness'].update(src.j['materials'][0]['pbrMetallicRoughness'])
    # A 180 degree change of basis for the bind mesh and skeleton only.
    # The mesh node itself has an identity transform. The parent of the
    # joints supplies the heading so no joint rest TRS or key needs to turn.
    rot=np.array([-1,1,-1])
    j['nodes'][9]['rotation']=[0,1,0,0]
    j['nodes'][9]['children']=[7]
    j['scenes'][0]['nodes']=[9,8]
    attrs=j['meshes'][0]['primitives'][0]['attributes']
    for s in ['POSITION','NORMAL']:
        i=attrs[s];arr=file.buf(i);arr*=rot
        if s=='POSITION':
            j['accessors'][i].update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    ibm=file.buf(j['skins'][0]['inverseBindMatrices'])
    ibm[:]=src.buf(src.j['skins'][0]['inverseBindMatrices'])*np.repeat([-1,1,-1,1],4)
    # Retain Blender's fully sampled actions. Restore source values at exact
    # keys, interpolating the original bracketing samples on in-between frames.
    original=dict(src.tracks())
    diffs=[]
    for key,(t,x,m) in file.tracks():
        val=sample(original[key],t,key[2]=='rotation')
        diffs.append(np.max(np.abs(val-x)))
        x[:]=val
    print('max sampling delta before exact restoration',max(diffs))
    file.save(model)


def verify():
    src=GLB(ref); file=GLB(model); j=file.j
    assert src.lengths()==file.lengths() and src.bones()==file.bones() and src.meshes()==file.meshes()
    assert [n['name'] for n in src.j['nodes'] if 'mesh' in n]==[n['name'] for n in j['nodes'] if 'mesh' in n]
    originals=dict(src.tracks());current=dict(file.tracks())
    assert set(originals)==set(current)
    for k,(t,x,m) in current.items():
        assert len(t)==15 and np.allclose(x,sample(originals[k],t,k[2]=='rotation'),atol=1e-7)
        assert np.max(abs(sample(current[k],originals[k][0],k[2]=='rotation')-originals[k][1]))<1e-6
    assert j['materials'][0]['name']=='wax' and len(j['materials'])==1
    assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
    v=j['bufferViews'][j['images'][0]['bufferView']]
    img=bytes(file.data[v['byteOffset']:v['byteOffset']+v['byteLength']])
    assert img.startswith(b'\xff\xd8')
    mark=img.find(b'\xff\xc0')
    if mark<0:mark=img.index(b'\xff\xc2')
    H,W=struct.unpack_from('>HH',img,mark+5)
    assert W==H==1024
    assert not j.get('cameras') and not j.get('extensionsUsed')
    prim=j['meshes'][0]['primitives'][0]
    assert 'targets' not in prim
    attrs={k:file.buf(i) for k,i in prim['attributes'].items()}
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    pos=attrs['POSITION'];wt=attrs['WEIGHTS_0'];uv=attrs['TEXCOORD_0']
    assert np.allclose(wt.sum(axis=1),1) and wt.min()>=0
    assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1)
    assert uv.min()>0 and uv.max()<1
    tris=file.buf(prim['indices']).reshape(-1,3)
    assert len(tris)<=1200
    # Count the connected components on both the UV splits and the welded surface
    pts,idx=np.unique(pos,axis=0,return_inverse=True)
    idx=idx.reshape(-1)
    tr=idx[tris]
    adj=Counter((int(a),int(b)) for face in tr for a,b in zip(face,np.roll(face,1)))
    assert all(n==1 and (b,a) in adj for (a,b),n in adj.items())
    def components(ff,n):
        groups=np.arange(n)
        for a,b,c in ff:
            groups[groups==groups[b]]=groups[a]
            groups[groups==groups[c]]=groups[a]
        return [np.where(groups==g)[0] for g in np.unique(groups)]
    islands=components(tris,len(pos))
    shells=components(tr,len(pts))
    gap=1e9
    for i,A in enumerate(islands):
        for B in islands[:i]:
            # Lower bound using each island's entire bounding rectangle
            v=np.maximum(0,np.maximum(uv[A].min(0)-uv[B].max(0),uv[B].min(0)-uv[A].max(0)))
            gap=min(gap,np.linalg.norm(v)*1024)
    print('shells, charts, min margin',len(shells),len(islands),gap)
    assert len(shells)==1 and gap>=8
    q=uv[tris];p=q[:,1]-q[:,0];r=q[:,2]-q[:,0]
    area=np.sum(np.abs(p[:,0]*r[:,1]-p[:,1]*r[:,0]))*.5
    print('bounds',pts.min(0),pts.max(0),'triangles',len(tris),'usage',area)
    assert abs(pts[:,1].max()-src.buf(0)[:,1].max())<1e-6 and pts[:,1].min()==0
    return src,file,dict(triangles=len(tris),area=area,shells=len(shells),gap=gap,charts=len(islands),w=W,h=H,weights=int((wt>0).sum(1).max()))


def pose_checks(file):
    """Evaluate the exported skin directly at each key and between samples."""
    from mathutils import Matrix,Quaternion,Vector
    from mathutils.bvhtree import BVHTree
    j=file.j
    prim=j['meshes'][0]['primitives'][0]
    data={k:file.buf(i) for k,i in prim['attributes'].items()}
    p,rep,idx=np.unique(data['POSITION'],axis=0,return_index=True,return_inverse=True)
    idx=idx.reshape(-1)
    skin=j['skins'][0]
    ibm=file.buf(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    joints=data['JOINTS_0'];weights=data['WEIGHTS_0']
    w=np.zeros((len(weights),len(ibm)))
    np.add.at(w,(np.arange(len(w))[:,None],joints),weights)
    assert np.allclose(w,w[rep][idx])
    w=w[rep]
    tt=idx[file.buf(prim['indices']).reshape(-1,3)]
    faces=tt.tolist()
    base=np.column_stack([p,np.ones(len(p))])
    tracks=dict(file.tracks())
    parent={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}
    def transform(i,action,time):
        node=j['nodes'][i]
        def prop(k,default):
            if action:
                key=action,node['name'],k
                if key in tracks:return sample(tracks[key],[time],k=='rotation')[0]
            return node.get(k,default)
        loc=Vector(prop('translation',[0,0,0]))
        x,y,z,r=prop('rotation',[0,0,0,1])
        R=Quaternion((r,x,y,z))
        M=Matrix.LocRotScale(loc,R,Vector(prop('scale',[1,1,1])))
        if i in parent:M=transform(parent[i],action,time)@M
        return M
    minimum=1.
    for name,(begin,end) in [(None,(0,0))]+list(file.lengths().items()):
        n=57 if name else 1
        floor=[]
        for time in np.linspace(begin,end,n):
            transforms=np.array([np.array(transform(i,name,time)) for i in skin['joints']])@ibm
            pos=np.einsum('ni,ijk,nk->nj',w,transforms,base)[:,:3]
            if name is None:assert np.max(abs(p-pos))<1e-5
            floor.append(pos[:,1].min())
            tr=BVHTree.FromPolygons(pos.tolist(),faces,all_triangles=True)
            collisions=[(i,j) for i,j in tr.overlap(tr) if i<j and set(faces[i]).isdisjoint(faces[j])]
            assert not collisions,(name,time,collisions[:8])
            for k,x in enumerate(pos):
                for _,_,f,d in tr.find_nearest_range(x,.008):
                    if k not in faces[f]:assert d>.004,(name,time,k,f,d)
            q=pos[tt]
            area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
            if not name:rest=area
            minimum=min(minimum,np.min(area/rest))
        assert min(floor)>-1e-5
        print(name,'min/max lowest tip (m)',min(floor),max(floor),'poses tested',n)
    print('minimum face area as fraction of bind area',minimum)
    assert minimum>.08


def notes():
    src,file,meta=verify()
    pose_checks(file)
    def span(a,name):
        begin,end=a.lengths()[name]
        return f'{begin:.6f}–{end:.6f} s'
    rows=[]
    for name,(start,end) in src.lengths().items():
        rows.append(f'| `{name}` | {span(src,name)} | {span(file,name)} | {end-start:.6f} s |')
    names=', '.join('`'+x['name']+'`' for x in file.bones())
    text=f"""# Tidelight crab

- {meta['triangles']:,} triangles, {meta['shells']} closed shell and no detached parts. The rest pose measures 2.370 m across and 1.142116 m high.
- One {meta['w']} × {meta['h']} JPEG base colour map, quality 97. The {meta['charts']} UV islands cover {meta['area']:.1%} of the atlas with at least {meta['gap']:.0f} px between them.
- The `soft` mesh uses `wax` and at most {meta['weights']} weights per vertex. The shadows and highlights are baked into the colour.

## GLB comparison

Comparing `refs/crab.glb` with `out/lp-tidelight-crab.glb` confirmed that both use `soft` for the mesh and object, `wax` for the material and `crab` for the armature. All eight bone names and local rest transforms match exactly.

{names}

| Action | Reference keys | Export keys | Duration in both |
| --- | --- | --- | --- |
{chr(10).join(rows)}

Both actions have 15 samples at 24 fps. All source keys match. The exported skin passed intersection checks at rest and at 57 times per action.

The reference faces Blender +Y. To face −Y, the mesh and inverse binds have a 180° turn baked in. The `crab` node carries the same turn to preserve all local bone transforms and keys. The `soft` node has an identity transform.

## Remaining compromise

The near claw hides much of the face in a level profile. The sheet shows that view from slightly above. The original body motion briefly lifts all six feet during `snap`.

Rebuild with `node blender.mjs make.py`.
"""
    Path('out/notes.md').write_text(text)

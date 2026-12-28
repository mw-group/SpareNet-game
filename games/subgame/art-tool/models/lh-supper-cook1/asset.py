"""glTF 2.0 writer. The source rig and all sampled channels are transferred losslessly."""
import json,struct
from pathlib import Path
import numpy as np
from collections import Counter
ref_path=Path('refs/cook1.glb')
output=Path('out/lh-supper-cook1.glb')
def read(file):
    b=file.read_bytes()
    size=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+size]),b[28+size:]
def access(data,i):
    g,b=data
    a=g['accessors'][i]
    vw=g['bufferViews'][a['bufferView']]
    dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,dtype,a['count']*n,vw.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def write(mesh,obj):
    g,b=read(ref_path)
    original=g['accessors'];views=g['bufferViews']
    out=bytearray()
    g['accessors']=[];g['bufferViews']=[]
    def buffer(bs,target=0):
        out.extend(bytes(-len(out)%4))
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=len(bs)))
        if target:g['bufferViews'][i]['target']=target
        out.extend(bs)
        return i
    def acc(data,kind,ctype=5126,target=34962,limit=False):
        i=len(g['accessors'])
        ar=np.asarray(data,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
        a=dict(type=kind,componentType=ctype,bufferView=buffer(ar.tobytes(),target),count=len(ar))
        if limit:a.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        g['accessors'].append(a)
        return i
    mapping={}
    def retain(i):
        if i not in mapping:
            a=original[i].copy()
            view=views[a['bufferView']]
            start=view.get('byteOffset',0)
            a['bufferView']=buffer(b[start:start+view['byteLength']])
            mapping[i]=len(g['accessors'])
            g['accessors'].append(a)
        return mapping[i]
    skin=g['skins'][0]
    skin['inverseBindMatrices']=retain(skin['inverseBindMatrices'])
    for action in g['animations']:
        for s in action['samplers']:
            for name in ('input','output'):s[name]=retain(s[name])
    palette={g['nodes'][j]['name']:i for i,j in enumerate(skin['joints'])}
    position=[];normals=[];tex=[];weights=[];joints=[];tri=[]
    ids={}
    def axis(v):return (v.x,v.z,-v.y)
    uv=mesh.uv_layers.active.data
    for t in mesh.polygons:
        assert len(t.vertices)==3
        for vi,li in zip(t.vertices,t.loop_indices):
            txy=uv[li].uv
            key=(vi,txy.x,txy.y)
            if key not in ids:
                ids[key]=len(ids)
                v=mesh.vertices[vi]
                position.append(axis(v.co));normals.append(axis(v.normal.normalized()))
                tex.append((txy.x,1-txy.y))
                w=[(e.weight,palette[obj.vertex_groups[e.group].name]) for e in v.groups if e.weight>0]
                assert 0<len(w)<=4
                w=sorted(w,reverse=True)+[(0,0)]*(4-len(w))
                weights.append([i for i,j in w]);joints.append([j for i,j in w])
            tri.append(ids[key])
    att={'POSITION':acc(position,'VEC3',limit=True),'NORMAL':acc(normals,'VEC3'),'TEXCOORD_0':acc(tex,'VEC2'),'JOINTS_0':acc(joints,'VEC4',5121),'WEIGHTS_0':acc(weights,'VEC4')}
    g['meshes']=[dict(name=obj.name,primitives=[dict(attributes=att,indices=acc(tri,'SCALAR',5123,34963),material=0)])]
    g['materials']=[dict(name=mesh.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.0,roughnessFactor=.75))]
    g['textures']=[dict(source=0)]
    g['images']=[dict(name='Galley',mimeType='image/jpeg',bufferView=buffer(Path('tmp/paint.jpg').read_bytes()))]
    g['buffers']=[dict(byteLength=len(out))]
    g['asset']=dict(version='2.0',generator='Blender 5.1 | Galley')
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    out+=bytes(-len(out)%4)
    output.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(out)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+out)
def inspect(data):
    g,b=data
    bone=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    animations={}
    for action in g['animations']:
        keys=[access(data,s['input']) for s in action['samplers']]
        animations[action['name']]=float(max(q.max() for q in keys))
    names=[m['name'] for m in g['meshes']]
    mat=[m['name'] for m in g['materials']]
    prim=g['meshes'][0]['primitives'][0]
    verts=access(data,prim['attributes']['POSITION'])
    height=np.ptp(verts[:,1])
    return bone,animations,names,mat,height
def verify():
    a=read(ref_path);b=read(output)
    old=inspect(a);new=inspect(b)
    print('Read back source and export',old,new)
    assert old[:4]==new[:4] and abs(new[4]-old[4])<1e-6
    assert a[0]['nodes']==b[0]['nodes']
    assert np.array_equal(*[access(d,d[0]['skins'][0]['inverseBindMatrices']) for d in (a,b)])
    for ac,bc in zip(a[0]['animations'],b[0]['animations']):
        assert ac['channels']==bc['channels']
        for aa,bb in zip(ac['samplers'],bc['samplers']):
            for k in ['input','output']:assert np.array_equal(access(a,aa[k]),access(b,bb[k]))
    prim=b[0]['meshes'][0]['primitives'][0]
    att=prim['attributes']
    v=access(b,att['POSITION'])
    assert v[:,1].min()==0
    assert np.allclose(np.linalg.norm(access(b,att['NORMAL']),axis=1),1)
    assert np.allclose(access(b,att['WEIGHTS_0']).sum(1),1)
    pts,remap=np.unique(v,axis=0,return_inverse=True)
    triangles=remap[access(b,prim['indices']).ravel()].reshape(-1,3)
    assert len(triangles)<=5000
    edges=Counter(tuple(sorted((a,b))) for f in triangles for a,b in zip(f,np.roll(f,1)))
    assert all(n==2 for n in edges.values())
    parent=list(range(len(pts)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for i,j in edges:parent[root(i)]=root(j)
    shells=len({root(i) for i in range(len(pts))})
    print('triangles / shells / UV-split verts / min edge mm',len(triangles),shells,len(v),min(np.linalg.norm(pts[i]-pts[j]) for i,j in edges)*1000)
    return old,new,len(triangles),shells

def playback():
    """Sample the exported glTF data directly, including the gaps between keys."""
    from mathutils import Quaternion,Matrix,Vector
    from mathutils.bvhtree import BVHTree
    data=read(output)
    g=data[0]
    prim=g['meshes'][0]['primitives'][0]
    v,n,uv,j,w=[access(data,prim['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
    unique,first,remap=np.unique(v,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(w[first][remap],w) and np.array_equal(j[first][remap],j)
    indices=access(data,prim['indices']).ravel().reshape(-1,3)
    f=remap[indices]
    skin=g['skins'][0]
    inv=access(data,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    weight=np.zeros((len(first),len(inv)))
    for col in range(4):weight[np.arange(len(first)),j[first,col]]+=w[first,col]
    p=np.column_stack([unique,np.ones(len(first))])
    joints=skin['joints']
    nodes=g['nodes']
    parents={node:i for i,n in enumerate(nodes) for node in n.get('children',[])}
    def trs(a,node):
        k=a.get('rotation',[0,0,0,1])
        rot=k if isinstance(k,Quaternion) else Quaternion([k[3],*k[:3]])
        return Matrix.LocRotScale(Vector(a.get('translation',[0]*3)),rot,Vector(a.get('scale',[1]*3)))
    def globals_for(action,time):
        local=[n.copy() for n in nodes]
        for c in action['channels']:
            s=action['samplers'][c['sampler']]
            k=c['target']['path'];idx=c['target']['node']
            ts=access(data,s['input'])[:,0]
            arr=access(data,s['output'])
            t1=max(0,min(len(ts)-1,ts.searchsorted(time,side='right')-1))
            t2=min(t1+1,len(ts)-1)
            b=0 if t1==t2 or s.get('interpolation')=='STEP' else np.clip((time-ts[t1])/(ts[t2]-ts[t1]),0.,1.)
            if k=='rotation':
                q,r=[Quaternion([arr[h,3],*arr[h,:3]]).normalized() for h in (t1,t2)]
                local[idx][k]=q.slerp(r,float(b))
            else:local[idx][k]=(1-b)*arr[t1]+b*arr[t2]
        states={}
        def world(i):
            if i not in states:
                m=trs(local[i],i)
                states[i]=world(parents[i])@m if i in parents else m
            return states[i]
        return np.array([world(i)for i in joints])
    rest=globals_for({'channels':[]},0)@inv
    print('rest error',np.max(np.abs(rest-np.eye(4))))
    tally=0
    errors=[]
    for a in g['animations']:
        frames=max(access(data,s['input']).max() for s in a['samplers'])
        for t in np.linspace(0,frames,1+round(frames*48)):
            delta=globals_for(a,t)@inv
            pts=np.einsum('ij,jkl,il->ik',weight,delta[:,:3],p,optimize=True)
            tree=BVHTree.FromPolygons(pts,f,all_triangles=True)
            hits=[(i,j)for i,j in tree.overlap(tree) if i<j and not set(f[i])&set(f[j])]
            if hits:errors.append((a['name'],float(t),len(hits),hits[0]))
            tally+=1
    print('Playback 48Hz',tally,'intersecting poses',len(errors),errors[:6])
    return tally,errors
def notes(stats,charts,samples):
    before,after,count,shells=stats
    qty,margin,usage=charts
    tally,issues=samples
    def tick(items):return ', '.join('`'+n+'`' for n in items)
    def row(n):return f'| {n} | {before[1][n]:.6f} | {after[1][n]:.6f} |'
    material=before[3][0]
    report=f"""# Galley penguin

{count:,} triangles · {shells} connected shell · {after[4]:.8f} m tall · 1 embedded 1024 × 1024 JPEG

The unlit colour includes feather strokes, warm bounce, occlusion and stitching. The {qty} UV islands cover {usage:.1%} of the map with a minimum gap of {margin:.1f} pixels. The shell is closed after welding UV splits. Each vertex has at most four bone weights.

## Readback of both GLBs

- Mesh {tick(before[2])} and material `{material}` match in both files.
- All ten bones match in name, hierarchy, rest transform and inverse bind matrix. Both use {tick(before[0])}.
- All seven actions have identical targets, key times and sample values. The table uses the last key time in seconds, including the original lead-in.

| Action | cook1.glb | lh-supper-cook1.glb |
| --- | ---: | ---: |
{chr(10).join(row(n) for n in before[1])}

Direct playback at 48 Hz found {len(issues)} poses with intersections between nonadjacent triangles in {tally} checks. The sheet shows chop, scrub, haul, idle, walk and glad from left to right.

## Art review

The upper arms still narrow at the highest reach in `glad`. The apron hem stretches a little on the longest stride. The pocket and trailing bow ends are painted.

Rebuild with `node blender.mjs make.py`. The concept and built-in imagegen prompt are in `concept.png` and `concept.txt` beside the script.
"""
    Path('out/notes.md').write_text(report)
